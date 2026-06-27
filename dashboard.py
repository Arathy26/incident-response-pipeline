import streamlit as st
import sqlite3

st.set_page_config(page_title="Incident Response", page_icon="🚨", layout="wide")

st.title("🚨 Incident Response Dashboard")
st.caption("AI-powered multi-agent incident triage, diagnosis, and alerting")

conn = sqlite3.connect("incidents.db")
cursor = conn.cursor()
cursor.execute("SELECT id, service, error, severity, diagnosis, alert FROM incidents ORDER BY id DESC")
rows = cursor.fetchall()
conn.close()

high = len([r for r in rows if r[3] == "high"])
medium = len([r for r in rows if r[3] == "medium"])
low = len([r for r in rows if r[3] == "low"])

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total", len(rows))
col2.metric("🔴 High", high)
col3.metric("🟠 Medium", medium)
col4.metric("🟢 Low", low)

st.divider()

choice = st.selectbox("Filter by severity:", ["all", "high", "medium", "low"])

icons = {"high": "🔴", "medium": "🟠", "low": "🟢"}
colors = {"high": "red", "medium": "orange", "low": "green"}

for row in rows:
    incident_id, service, error, severity, diagnosis, alert = row
    if choice != "all" and severity != choice:
        continue
    icon = icons.get(severity, "⚪")
    color = colors.get(severity, "gray")
    with st.container(border=True):
        st.markdown("## " + icon + " " + service + "  :" + color + "[" + severity.upper() + "]")
        st.markdown("**⚠️ Error**")
        st.write(error)
        st.markdown("**🔍 Diagnosis**")
        st.write(diagnosis)
        st.markdown("**📣 On-call Alert**")
        st.info(alert)