# Incident-Response-Pipeline

An AI-powered incident response system. When a service fails, an incident is
received over an HTTP webhook and processed by a chain of LLM agents that
classify its severity, diagnose the likely root cause using retrieval over past
incidents (RAG), and draft an on-call alert. Results are persisted to SQLite and
surfaced on a live dashboard.

This is the open-source equivalent of the "AIOps" workflow behind tools like
PagerDuty's AI features and Datadog's Bits AI.

## Architecture

```
                 POST /incident (FastAPI webhook)
                              |
                              v
   ┌─────────────────── orchestrator ───────────────────┐
   │  triage agent   →  diagnose agent (RAG)  →  notify  │
   │  (severity)        (root cause + fix)      (alert)  │
   └─────────────────────────┬──────────────────────────┘
                             v
                     SQLite (incidents)
                             ^
                             │  reads
                     Streamlit dashboard
```

- **Triage agent** — classifies severity (high / medium / low) from the error text.
- **Diagnose agent (RAG)** — embeds the incident, retrieves the most similar past
  incidents from a persistent Chroma vector store, and grounds the LLM's
  root-cause analysis in those real cases instead of guessing.
- **Notify agent** — drafts a concise on-call alert from the service, severity,
  and diagnosis.
- **Orchestration** — the `/incident` handler runs the agents sequentially,
  feeding each one's output into the next, then persists everything.
- **Storage** — SQLite, with a guard against saving exact-duplicate incidents.
- **Dashboard** — Streamlit, reading incidents live from the same database.

## Tech stack

LLM inference via Groq (Llama 3.3 70B) · FastAPI · Chroma (persistent vector
store) · SQLite · Streamlit · Pydantic · packaged with a `src/` layout and
`pyproject.toml`.

## Project layout

```
src/incident_diagnosis/
├── api/main.py          # FastAPI webhook + agent orchestration
├── rag/setup.py         # persistent vector store + seed incidents
├── rag/diagnose.py      # RAG diagnostic agent (retrieve → augment → generate)
├── db/database.py       # SQLite helpers
├── dashboard/app.py     # Streamlit dashboard
└── config.py            # central settings (paths, env)
data/                    # SQLite db + Chroma store (gitignored)
```

## Running it

Requires Python 3.10+ and a [Groq API key](https://console.groq.com).

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows PowerShell
# source .venv/bin/activate       # macOS / Linux

# 2. Install the package and its dependencies
pip install -e .

# 3. Add your key to a .env file (see .env.example)
#    GROQ_API_KEY=your-key-here

# 4. Run the API
uvicorn incident_diagnosis.api.main:app --reload

# 5. In a second terminal, run the dashboard
streamlit run src/incident_diagnosis/dashboard/app.py
```

Then open `http://127.0.0.1:8000/docs`, send an incident through `POST /incident`,
and watch it appear on the dashboard at `http://localhost:8501`.

Example request body:

```json
{
  "service": "checkout-api",
  "error": "database keeps timing out for thousands of users"
}
```

### Running with Docker

```bash
docker compose up --build
```

This builds one image and runs two containers — the API (port 8000) and the
dashboard (port 8501) — sharing the same database volume.

## Notes

- The vector store is persistent: resolved incidents can be added over time, so
  the diagnostic agent's context grows and future diagnoses improve.
- LLM calls use `temperature=0` for more consistent classification.
- Secrets are loaded from `.env` and never committed.

## Author

Built by Arathy Rajeev* — [github.com/your-username/Incident-Response-Pipeline](#)
