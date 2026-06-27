import os
import sqlite3
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# ---- THE AGENT (from test_api.py) ----
def triage(incident_text):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0,
        messages=[
            {"role": "user", "content": "An incident happened. " + incident_text + ". How severe is this? Answer with only ONE word, lowercase: high, medium, or low. No punctuation."}
        ]
    )
    return response.choices[0].message.content

# ---- THE DATABASE (from database.py) ----
def save_incident(service, error, severity):
    conn = sqlite3.connect("incidents.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            service TEXT, error TEXT, severity TEXT
        )
    """)
    cursor.execute(
        "INSERT INTO incidents (service, error, severity) VALUES (?, ?, ?)",
        (service, error, severity)
    )
    conn.commit()
    conn.close()

# ---- THE PIPELINE: connect them ----
# ---- THE PIPELINE: handle MANY incidents ----
incidents = [
    {"service": "payment-api", "error": "password leaked for 5 users"},
    {"service": "homepage", "error": "button color slightly off"},
    {"service": "checkout-api", "error": "database connection timeout, 2000 users affected"},
]

for incident in incidents:
    service = incident["service"]
    error = incident["error"]
    severity = triage(error)
    save_incident(service, error, severity)
    print("Saved:", service, "->", severity)

def diagnose(incident_text):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0,
        messages=[
            {"role": "user", "content": "An incident happened: " + incident_text + ". In 2 short sentences, explain the most likely root cause and one suggested fix."}
        ]
    )
    return response.choices[0].message.content

def notify(service, severity, diagnosis):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0,
        messages=[
            {"role": "user", "content": "Write a short on-call alert message (3 sentences max) for service '" + service + "', severity '" + severity + "'. Diagnosis: " + diagnosis + ". Be clear and direct."}
        ]
    )
    return response.choices[0].message.content
print("\n--- Diagnosis ---")
print(diagnose("database connection timeout, 2000 users affected"))    


# Test all three agents together on one incident
test_error = "database connection timeout, 2000 users affected"
sev = triage(test_error)
diag = diagnose(test_error)
msg = notify("checkout-api", sev, diag)

print("\n--- Full Pipeline ---")
print("Severity:", sev)
print("Diagnosis:", diag)
print("\nAlert message:")
print(msg)