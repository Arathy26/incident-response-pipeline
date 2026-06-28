import sqlite3

# 1. Connect to a database file (creates it if it doesn't exist)
conn = sqlite3.connect("incidents.db")
cursor = conn.cursor()

# 2. Create a table (like an empty Excel sheet with column names)
cursor.execute("""
CREATE TABLE IF NOT EXISTS incidents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    service TEXT,
    error TEXT,
    severity TEXT
)
""")

# 3. Put one incident into the table
cursor.execute(
    "INSERT INTO incidents (service, error, severity) VALUES (?, ?, ?)",
    ("payment-api", "password leaked for 5 users", "high")
)

# 4. Save the changes
conn.commit()

# 5. Read everything back out and show it
cursor.execute("SELECT * FROM incidents")
rows = cursor.fetchall()
for row in rows:
    print(row)

conn.close()