from dotenv import load_dotenv
load_dotenv()

import os
import sqlite3
import chromadb
from fastapi import FastAPI
from pydantic import BaseModel
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
app = FastAPI()

# ---------- RAG: store of past incidents ----------
chroma_client = chromadb.Client()
collection = chroma_client.create_collection(name="past_incidents")
collection.add(
    documents=[
        "Database connection timeout. Cause: connection pool exhausted. Fix: increase pool size.",
        "Login failures for all users. Cause: auth server crashed. Fix: restart auth service.",
        "Payment transactions failing. Cause: gateway outage. Fix: enable retry queue and failover.",
        "Slow page loads. Cause: missing database index. Fix: add index.",
        "App crashes on startup. Cause: bad config deployed. Fix: roll back config.",
    ],
    ids=["inc1", "inc2", "inc3", "inc4", "inc5"],
)

class Incident(BaseModel):
    service: str
    error: str

# ---------- AGENT 1: triage ----------
def triage(error):
    r = client.chat.completions.create(
        model="llama-3.3-70b-versatile", temperature=0,
        messages=[{"role": "user", "content": "Incident: " + error + ". Severity? Answer ONE word lowercase: high, medium, or low."}])
    return r.choices[0].message.content

# ---------- AGENT 2: diagnose (with RAG) ----------
def diagnose(error):
    similar = collection.query(query_texts=[error], n_results=2)["documents"][0]
    context = "\n".join(similar)
    prompt = "New incident: " + error + "\n\nSimilar past incidents:\n" + context + "\n\nBased on these, give the likely root cause and fix in 2 sentences."
    r = client.chat.completions.create(
        model="llama-3.3-70b-versatile", temperature=0,
        messages=[{"role": "user", "content": prompt}])
    return r.choices[0].message.content

# ---------- AGENT 3: notify ----------
def notify(service, severity, diagnosis):
    r = client.chat.completions.create(
        model="llama-3.3-70b-versatile", temperature=0,
        messages=[{"role": "user", "content": "Write a 3-sentence on-call alert for '" + service + "', severity '" + severity + "'. Diagnosis: " + diagnosis}])
    return r.choices[0].message.content

# ---------- DATABASE ----------
def save_incident(service, error, severity, diagnosis, alert):
    conn = sqlite3.connect("incidents.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS incidents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        service TEXT, error TEXT, severity TEXT, diagnosis TEXT, alert TEXT)""")
    # Check if this exact incident already exists
    c.execute("SELECT id FROM incidents WHERE service=? AND error=?", (service, error))
    existing = c.fetchone()
    if existing is None:
        c.execute("INSERT INTO incidents (service, error, severity, diagnosis, alert) VALUES (?, ?, ?, ?, ?)",
                  (service, error, severity, diagnosis, alert))
        conn.commit()
    conn.close()

# ---------- ORCHESTRATION: the webhook ----------
@app.post("/incident")
def receive_incident(incident: Incident):
    severity = triage(incident.error)
    diagnosis = diagnose(incident.error)
    alert = notify(incident.service, severity, diagnosis)
    save_incident(incident.service, incident.error, severity, diagnosis, alert)
    return {"status": "received", "severity": severity, "diagnosis": diagnosis, "alert": alert}