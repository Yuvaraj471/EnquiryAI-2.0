
import sqlite3

conn = sqlite3.connect("database/enquiryai.db")
cursor = conn.cursor()

cursor.execute("""
    DELETE FROM automation_failures
    WHERE id = ?
    AND stage = ?
""", (1, "Test Failure"))

conn.commit()

cursor.execute("""
    SELECT COUNT(*)
    FROM automation_failures
""")

remaining = cursor.fetchone()[0]

print("Remaining records:", remaining)

conn.close()
