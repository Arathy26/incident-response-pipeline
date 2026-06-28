from dotenv import load_dotenv
load_dotenv()

import os
import sqlite3
from fastapi import FastAPI
from pydantic import BaseModel
from groq import Groq
from incident_diagnosis.config import DATABASE_PATH
from incident_diagnosis.rag.diagnose import diagnose_with_rag

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
app = FastAPI()


class Incident(BaseModel):
    service: str
    error: str


# ---------- AGENT 1: triage ----------
def triage(error):
    r = client.chat.completions.create(
        model="llama-3.3-70b-versatile", temperature=0,
        messages=[{"role": "user", "content": "Incident: " + error + ". Severity? Answer ONE word lowercase: high, medium, or low."}])
    return r.choices[0].message.content


# ---------- AGENT 2: diagnose (RAG, retrieval-grounded) ----------
# The diagnostic agent now lives in incident_diagnosis.rag.diagnose and is
# imported above as diagnose_with_rag. It retrieves similar past incidents
# from the persistent vector store, then asks the LLM to reason over them.


# ---------- AGENT 3: notify ----------
def notify(service, severity, diagnosis):
    r = client.chat.completions.create(
        model="llama-3.3-70b-versatile", temperature=0,
        messages=[{"role": "user", "content": "Write a 3-sentence on-call alert for '" + service + "', severity '" + severity + "'. Diagnosis: " + diagnosis}])
    return r.choices[0].message.content


# ---------- DATABASE ----------
def save_incident(service, error, severity, diagnosis, alert):
    conn = sqlite3.connect(DATABASE_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS incidents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        service TEXT, error TEXT, severity TEXT, diagnosis TEXT, alert TEXT)""")
    # Don't save the same incident twice.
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
    diagnosis = diagnose_with_rag(incident.error)
    alert = notify(incident.service, severity, diagnosis)
    save_incident(incident.service, incident.error, severity, diagnosis, alert)
    return {"status": "received", "severity": severity, "diagnosis": diagnosis, "alert": alert}