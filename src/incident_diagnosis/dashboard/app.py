import sqlite3

import streamlit as st

from incident_diagnosis.config import DATABASE_PATH

st.set_page_config(page_title="Incident Response", page_icon="🚨", layout="wide")

st.title("🚨 Incident Response Dashboard")
st.caption("AI-powered multi-agent incident triage, diagnosis, and alerting")


def load_incidents():
    """Read all saved incidents from the database, newest first."""
    conn = sqlite3.connect(DATABASE_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, service, error, severity, diagnosis, alert "
            "FROM incidents ORDER BY id DESC"
        )
        return cursor.fetchall()
    except sqlite3.OperationalError:
        # The 'incidents' table doesn't exist yet — no incidents received so far.
        return []
    finally:
        conn.close()


rows = load_incidents()

if not rows:
    st.info("No incidents yet. Send one to the API (POST /incident) to see it here.")
else:
    st.write(f"Showing {len(rows)} incident(s):")
    for inc_id, service, error, severity, diagnosis, alert in rows:
        with st.expander(f"#{inc_id} · {service} · severity: {severity}"):
            st.markdown(f"**Error:** {error}")
            st.markdown(f"**Diagnosis:** {diagnosis}")
            st.markdown(f"**Alert:** {alert}")