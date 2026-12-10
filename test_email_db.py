from database.db import (
    initialize_email_logs,
    get_all_email_logs
)

initialize_email_logs()

records = get_all_email_logs()

print("EMAIL HISTORY DATABASE")
print("Total records:", len(records))

print("Email history table initialized successfully!")