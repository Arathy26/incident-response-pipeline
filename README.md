# Incident Response Pipeline

An AI-powered system that automatically handles software incidents using multiple coordinated agents. When a service fails, the system classifies severity, diagnoses the root cause using past incident history (RAG), drafts an on-call alert, and stores everything — all triggered automatically through a webhook.

## What it does

When an incident arrives (via webhook), three AI agents run in sequence:
1. **Triage agent** — classifies severity as high, medium, or low
2. **Diagnostic agent** — finds the likely root cause and fix, using RAG to retrieve similar past incidents from a vector database
3. **Notification agent** — drafts a clear on-call alert message

All results are saved to a SQLite database and shown live on a dashboard.

## Tech stack

- **LLM:** Groq (Llama 3.3) for all agent reasoning
- **RAG:** ChromaDB vector store with embeddings for semantic retrieval of past incidents
- **API / Webhook:** FastAPI — receives incidents automatically
- **Database:** SQLite — stores incidents, severity, diagnosis, and alerts
- **Dashboard:** Streamlit — live view with severity counts, color coding, and filtering

## How to run

1. Install dependencies: pip install groq chromadb fastapi uvicorn streamlit python-dotenv
2. Create a `.env` file with: GROQ_API_KEY=your_key_here
3. Start the server: uvicorn main:app --reload
4. Send a test incident at http://127.0.0.1:8000/docs
5. View the dashboard: streamlit run dashboard.py

## Architecture

Incident → Webhook (FastAPI) → Triage → Diagnose (RAG) → Notify → Database (SQLite) → Dashboard (Streamlit)

This mirrors real AIOps tools like PagerDuty and Datadog's AI features.
