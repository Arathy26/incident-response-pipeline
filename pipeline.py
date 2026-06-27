# An incident is just a bundle of facts — stored in a dictionary
incident = {
    "service": "checkout-api",
    "error": "database connection timeout",
    "affected_users": 50,
}

# triage agent: looks at the incident and decides the severity
def triage(incident):
    users = incident["affected_users"]
    if users > 1000:
        return "high"
    elif users > 100:
        return "medium"
    else:
        return "low"

severity = triage(incident)
print("Severity:", severity)