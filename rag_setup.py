import chromadb

# Create a local vector database
chroma_client = chromadb.Client()

# Create a collection (like a table, but for searchable text)
collection = chroma_client.create_collection(name="past_incidents")

# Some past incidents with known causes (our "history")
past_incidents = [
    "Database connection timeout. Cause: connection pool exhausted under high traffic. Fix: increase pool size.",
    "Login failures for all users. Cause: authentication server crashed. Fix: restart auth service and add health checks.",
    "Payment transactions failing. Cause: third-party payment gateway outage. Fix: enable retry queue and failover provider.",
    "Slow page loads. Cause: missing database index on frequently queried column. Fix: add index.",
    "App crashes on startup. Cause: bad config deployed in last release. Fix: roll back to previous config.",
]

# Add them to the collection (Chroma turns them into embeddings automatically)
collection.add(
    documents=past_incidents,
    ids=["inc1", "inc2", "inc3", "inc4", "inc5"]
)

# Test: search for incidents similar to a new problem
query = "database is timing out for many users"
results = collection.query(query_texts=[query], n_results=2)

print("New problem:", query)
print("\nMost similar past incidents found:")
for doc in results["documents"][0]:
    print("-", doc)