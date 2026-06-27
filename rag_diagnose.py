from dotenv import load_dotenv
load_dotenv()

import os
import chromadb
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# Build the past-incidents store
chroma_client = chromadb.Client()
collection = chroma_client.create_collection(name="past_incidents")
past_incidents = [
    "Database connection timeout. Cause: connection pool exhausted under high traffic. Fix: increase pool size.",
    "Login failures for all users. Cause: authentication server crashed. Fix: restart auth service and add health checks.",
    "Payment transactions failing. Cause: third-party payment gateway outage. Fix: enable retry queue and failover provider.",
    "Slow page loads. Cause: missing database index on frequently queried column. Fix: add index.",
    "App crashes on startup. Cause: bad config deployed in last release. Fix: roll back to previous config.",
]
collection.add(documents=past_incidents, ids=["inc1","inc2","inc3","inc4","inc5"])

# RAG diagnostic agent: retrieve first, then diagnose
def diagnose_with_rag(incident_text):
    # 1. RETRIEVE: find similar past incidents
    results = collection.query(query_texts=[incident_text], n_results=2)
    similar = results["documents"][0]
    context = "\n".join(similar)

    # 2. AUGMENT + GENERATE: give them to the LLM as evidence
    prompt = (
        "A new incident happened: " + incident_text + "\n\n"
        "Here are similar past incidents and how they were resolved:\n" + context + "\n\n"
        "Based on these past incidents, what is the most likely root cause and fix? Answer in 2 short sentences."
    )
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

# Test it
print(diagnose_with_rag("our database keeps timing out, thousands of users affected"))