from dotenv import load_dotenv
load_dotenv()

import os
import sqlite3
from fastapi import FastAPI
from pydantic import BaseModel
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
app = FastAPI()

class Incident(BaseModel):
    service: str
    error: str

# ---- AGENT 1: triage (severity) ----
def triage(incident_text):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0,
        messages=[{"role": "user", "content": "An incident happened. " + incident_text + ". How severe is this? Answer with only ONE word, lowercase: high, medium, or low. No punctuation."}]
    )
    return response.choices[0].message.content

# ---- AGENT 2: diagnose (cause + fix) ----
def diagnose(incident_text):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0,
        messages=[{"role": "user", "content": "An incident happened: " + incident_text + ". In 2 short sentences, explain the most likely root cause and one suggested fix."}]
    )
    return response.choices[0].message.content

# ---- AGENT 3: notify (alert message) ----
def notify(service, severity, diagnosis):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0,
        messages=[{"role": "user", "content": "Write a short on-call alert (3 sentences max) for service '" + service + "', severity '" + severity + "'. Diagnosis: " + diagnosis + ". Be clear and direct."}]
    )
    return response.choices[0].message.content

# ---- DATABASE: now stores diagnosis and alert too ----
def save_incident(service, error, severity, diagnosis, alert):
    conn = sqlite3.connect("incidents.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            service TEXT, error TEXT, severity TEXT,
            diagnosis TEXT, alert TEXT
        )
    """)
    cursor.execute(
        "INSERT INTO incidents (service, error, severity, diagnosis, alert) VALUES (?, ?, ?, ?, ?)",
        (service, error, severity, diagnosis, alert)
    )
    conn.commit()
    conn.close()

# ---- THE WEBHOOK: runs all three agents ----
@app.post("/incident")
def receive_incident(incident: Incident):
    severity = triage(incident.error)
    diagnosis = diagnose(incident.error)
    alert = notify(incident.service, severity, diagnosis)
    save_incident(incident.service, incident.error, severity, diagnosis, alert)
    return {
        "status": "received",
        "service": incident.service,
        "severity": severity,
        "diagnosis": diagnosis,
        "alert": alert
    }