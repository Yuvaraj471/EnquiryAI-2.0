import sqlite3
import json
from datetime import datetime, date

DB_PATH = "database/enquiryai.db"


# --------------------------------
# DATABASE CONNECTION
# --------------------------------

def get_connection():

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    return connection


# --------------------------------
# INITIALIZE DATABASE
# --------------------------------

def initialize_db():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS enquiries (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            customer_name TEXT,
            email TEXT,
            company TEXT,

            enquiry TEXT,
            intent TEXT,
            confidence REAL,

            required_service TEXT,
            budget TEXT,
            timeline TEXT,

            customer_data TEXT,

            lead_score INTEGER,
            priority TEXT,

            ai_response TEXT,

            status TEXT DEFAULT 'New',

            created_at TEXT
        )
    """)

    cursor.execute("PRAGMA table_info(enquiries)")

    columns = [
        column["name"]
        for column in cursor.fetchall()
    ]

    if "status" not in columns:

        cursor.execute("""
            ALTER TABLE enquiries
            ADD COLUMN status TEXT DEFAULT 'New'
        """)

    if "follow_up_date" not in columns:

        cursor.execute("""
            ALTER TABLE enquiries
            ADD COLUMN follow_up_date TEXT
        """)

    if "follow_up_note" not in columns:

        cursor.execute("""
            ALTER TABLE enquiries
            ADD COLUMN follow_up_note TEXT
        """)

    if "follow_up_status" not in columns:

        cursor.execute("""
            ALTER TABLE enquiries
            ADD COLUMN follow_up_status TEXT DEFAULT 'Pending'
        """)

    connection.commit()
    connection.close()

    print("Database initialized successfully!")


# --------------------------------
# SAVE ENQUIRY
# --------------------------------

def save_enquiry(
    enquiry,
    intent,
    confidence,
    customer_data,
    lead_result,
    ai_response
):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO enquiries (

            customer_name,
            email,
            company,

            enquiry,
            intent,
            confidence,

            required_service,
            budget,
            timeline,

            customer_data,

            lead_score,
            priority,

            ai_response,
            created_at

        )

        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

    """, (

        customer_data.get("customer_name"),
        customer_data.get("email"),
        customer_data.get("company"),

        enquiry,
        intent,
        confidence,

        customer_data.get("required_service"),
        customer_data.get("budget"),
        customer_data.get("timeline"),

        json.dumps(customer_data),

        lead_result.get("lead_score"),
        lead_result.get("priority"),

        ai_response,

        datetime.now().isoformat(timespec="seconds")

    ))

    connection.commit()

    enquiry_id = cursor.lastrowid

    connection.close()

    return enquiry_id


# --------------------------------
# GET ALL ENQUIRIES
# --------------------------------

def get_all_enquiries():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM enquiries
        ORDER BY id DESC
    """)

    records = cursor.fetchall()

    connection.close()

    return records


# --------------------------------
# UPDATE LEAD STATUS
# --------------------------------

def update_lead_status(enquiry_id, new_status):

    allowed_statuses = [
        "New",
        "Contacted",
        "In Discussion",
        "Converted",
        "Lost"
    ]

    if new_status not in allowed_statuses:

        raise ValueError("Invalid lead status")

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE enquiries
        SET status = ?
        WHERE id = ?
    """, (new_status, enquiry_id))

    updated = cursor.rowcount

    connection.commit()
    connection.close()

    return updated > 0


# --------------------------------
# SCHEDULE FOLLOW-UP
# --------------------------------

def schedule_follow_up(
    enquiry_id,
    follow_up_date,
    follow_up_note
):

    try:

        datetime.strptime(follow_up_date, "%Y-%m-%d")

    except ValueError:

        raise ValueError(
            "Date must be in YYYY-MM-DD format"
        )

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE enquiries

        SET
            follow_up_date = ?,
            follow_up_note = ?,
            follow_up_status = 'Pending'

        WHERE id = ?

    """, (
        follow_up_date,
        follow_up_note,
        enquiry_id
    ))

    updated = cursor.rowcount

    connection.commit()
    connection.close()

    return updated > 0


# --------------------------------
# UPDATE FOLLOW-UP STATUS
# --------------------------------

def update_follow_up_status(
    enquiry_id,
    new_status
):

    allowed_statuses = [
        "Pending",
        "Completed"
    ]

    if new_status not in allowed_statuses:

        raise ValueError(
            "Invalid follow-up status"
        )

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE enquiries

        SET follow_up_status = ?

        WHERE id = ?

    """, (
        new_status,
        enquiry_id
    ))

    updated = cursor.rowcount

    connection.commit()
    connection.close()

    return updated > 0


# --------------------------------
# GET ALL FOLLOW-UPS
# --------------------------------

def get_all_follow_ups():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            customer_name,
            email,
            company,
            follow_up_date,
            follow_up_note,
            follow_up_status,
            status,
            priority

        FROM enquiries

        WHERE follow_up_date IS NOT NULL

        ORDER BY follow_up_date ASC
    """)

    records = cursor.fetchall()

    connection.close()

    return records


# --------------------------------
# GET OVERDUE FOLLOW-UPS
# --------------------------------

def get_overdue_follow_ups():

    today = date.today().isoformat()

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM enquiries

        WHERE follow_up_date < ?
        AND follow_up_status = 'Pending'

        ORDER BY follow_up_date ASC

    """, (today,))

    records = cursor.fetchall()

    connection.close()

    return records


# ================================================
# EMAIL HISTORY MANAGEMENT
# ================================================

# --------------------------------
# INITIALIZE EMAIL LOGS
# --------------------------------

def initialize_email_logs():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS email_logs (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            enquiry_id INTEGER,

            recipient TEXT NOT NULL,

            subject TEXT NOT NULL,

            body TEXT NOT NULL,

            message_id TEXT,

            status TEXT NOT NULL,

            sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (enquiry_id)
            REFERENCES enquiries(id)
        )
    """)

    connection.commit()
    connection.close()

    print("Email history table initialized successfully!")


# --------------------------------
# SAVE EMAIL LOG
# --------------------------------

def save_email_log(
    enquiry_id,
    recipient,
    subject,
    body,
    message_id=None,
    status="Sent"
):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO email_logs (

            enquiry_id,
            recipient,
            subject,
            body,
            message_id,
            status

        )

        VALUES (?, ?, ?, ?, ?, ?)

    """, (
        enquiry_id,
        recipient,
        subject,
        body,
        message_id,
        status
    ))

    connection.commit()

    email_id = cursor.lastrowid

    connection.close()

    return email_id


# --------------------------------
# GET ALL EMAIL LOGS
# --------------------------------

def get_all_email_logs():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            email_logs.*,
            enquiries.customer_name

        FROM email_logs

        LEFT JOIN enquiries
        ON email_logs.enquiry_id = enquiries.id

        ORDER BY email_logs.sent_at DESC
    """)

    records = cursor.fetchall()

    connection.close()

    return records


# --------------------------------
# GET EMAILS BY ENQUIRY ID
# --------------------------------

def get_emails_by_enquiry(enquiry_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM email_logs

        WHERE enquiry_id = ?

        ORDER BY sent_at DESC
    """, (enquiry_id,))

    records = cursor.fetchall()

    connection.close()

    return records

def initialize_automation_failures():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS automation_failures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            enquiry_id INTEGER,
            customer_name TEXT,
            stage TEXT NOT NULL,
            error_type TEXT,
            error_message TEXT,
            retry_count INTEGER DEFAULT 0,
            status TEXT DEFAULT 'Failed',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (enquiry_id) REFERENCES enquiries(id)
        )
    """)

    conn.commit()
    conn.close()

    print("Automation failure tracking initialized successfully!")


def record_automation_failure(
    enquiry_id,
    customer_name,
    stage,
    error_type,
    error_message,
    retry_count=0
):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO automation_failures (
                enquiry_id,
                customer_name,
                stage,
                error_type,
                error_message,
                retry_count,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, 'Failed')
        """, (
            enquiry_id,
            customer_name,
            stage,
            error_type,
            str(error_message),
            retry_count
        ))

        conn.commit()

        return cursor.lastrowid

    finally:
        conn.close()


def update_automation_failure_status(failure_id, new_status):
    allowed_statuses = [
        "Pending",
        "Retrying",
        "Recovered",
        "Failed"
    ]

    if new_status not in allowed_statuses:
        raise ValueError("Invalid automation failure status")

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE automation_failures
            SET status = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (new_status, failure_id))

        conn.commit()

        return cursor.rowcount > 0

    finally:
        conn.close()


def get_all_automation_failures():
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT *
            FROM automation_failures
            ORDER BY created_at DESC
        """)

        return cursor.fetchall()

    finally:
        conn.close()


def get_failed_automation_tasks():
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT *
            FROM automation_failures
            WHERE status = 'Failed'
            ORDER BY created_at DESC
        """)

        return cursor.fetchall()

    finally:
        conn.close()


# --------------------------------
# INITIALIZE ALL TABLES
# --------------------------------

def initialize_all_tables():
    initialize_db()
    initialize_email_logs()
    initialize_automation_failures()


# --------------------------------
# TEST DATABASE
# --------------------------------

if __name__ == "__main__":

    initialize_all_tables()

    print("\nENQUIRYAI 2.0 - DATABASE")
    print("------------------------")

    print("Database connection successful!")

    print("\nENQUIRY COLUMNS")

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(enquiries)")

    for column in cursor.fetchall():

        print(column["name"])

    print("\nEMAIL HISTORY COLUMNS")

    cursor.execute("PRAGMA table_info(email_logs)")

    for column in cursor.fetchall():

        print(column["name"])

    connection.close()

    if __name__ == "__main__":
        initialize_all_tables()

    conn = get_connection()
    cursor = conn.cursor()

    print("\nAUTOMATION FAILURE TABLE")

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name = 'automation_failures'
    """)

    print("Table:", cursor.fetchall())

    cursor.execute("""
        SELECT *
        FROM automation_failures
    """)

    print("Failure Records:", cursor.fetchall())

    conn.close()