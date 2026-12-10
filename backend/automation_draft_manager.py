import sqlite3
from database.db import get_connection


def initialize_drafts_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS automation_drafts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            enquiry_id INTEGER NOT NULL,
            customer_name TEXT,
            recipient TEXT NOT NULL,
            subject TEXT NOT NULL,
            body TEXT NOT NULL,
            urgency TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            follow_up_date TEXT,
            FOREIGN KEY (enquiry_id) REFERENCES enquiries(id)
        )
    """)

    # Migrate existing databases
    cursor.execute("PRAGMA table_info(automation_drafts)")
    columns = [column[1] for column in cursor.fetchall()]

    if "follow_up_date" not in columns:
        cursor.execute("""
            ALTER TABLE automation_drafts
            ADD COLUMN follow_up_date TEXT
        """)

    # Backfill dates for existing drafts
    cursor.execute("""
        UPDATE automation_drafts
        SET follow_up_date = (
            SELECT follow_up_date
            FROM enquiries
            WHERE enquiries.id = automation_drafts.enquiry_id
        )
        WHERE follow_up_date IS NULL
    """)

    # Prevent duplicate drafts for the same follow-up
    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        unique_enquiry_followup
        ON automation_drafts(enquiry_id, follow_up_date)
        WHERE follow_up_date IS NOT NULL
    """)

    conn.commit()
    conn.close()

    print("Automation drafts table initialized successfully!")


def save_automation_draft(draft):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Start a transaction to prevent simultaneous duplicate inserts
        cursor.execute("BEGIN IMMEDIATE")

        enquiry_id = draft["enquiry_id"]

        # Get the scheduled follow-up date from the database
        cursor.execute("""
            SELECT follow_up_date
            FROM enquiries
            WHERE id = ?
        """, (enquiry_id,))

        enquiry = cursor.fetchone()

        if not enquiry:
            conn.rollback()
            return {
                "success": False,
                "message": "Enquiry not found."
            }

        follow_up_date = enquiry[0]

        if not follow_up_date:
            conn.rollback()
            return {
                "success": False,
                "message": "No follow-up date scheduled for this enquiry."
            }

        # Check whether a draft already exists for this follow-up
        cursor.execute("""
            SELECT id, status
            FROM automation_drafts
            WHERE enquiry_id = ?
            AND follow_up_date = ?
        """, (enquiry_id, follow_up_date))

        existing_draft = cursor.fetchone()

        if existing_draft:
            conn.rollback()

            return {
                "success": False,
                "message": (
                    f"A draft already exists for this follow-up. "
                    f"Draft ID: {existing_draft[0]}, "
                    f"Status: {existing_draft[1]}"
                )
            }

        # Save new draft
        cursor.execute("""
            INSERT INTO automation_drafts (
                enquiry_id,
                customer_name,
                recipient,
                subject,
                body,
                urgency,
                follow_up_date
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            enquiry_id,
            draft["customer_name"],
            draft["recipient"],
            draft["subject"],
            draft["body"],
            draft["urgency"],
            follow_up_date
        ))

        draft_id = cursor.lastrowid

        conn.commit()

        return {
            "success": True,
            "draft_id": draft_id,
            "message": "Automation draft saved successfully!"
        }

    except sqlite3.IntegrityError:
        conn.rollback()

        return {
            "success": False,
            "message": "Duplicate follow-up draft detected."
        }

    except Exception as error:
        conn.rollback()

        return {
            "success": False,
            "message": str(error)
        }

    finally:
        conn.close()


def get_all_automation_drafts():

    conn = get_connection()
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM automation_drafts
        ORDER BY created_at DESC
    """)

    drafts = cursor.fetchall()

    conn.close()

    return drafts


def update_draft_status(draft_id, new_status):

    allowed_statuses = [
        "Pending",
        "Approved",
        "Rejected",
        "Sent"
    ]

    if new_status not in allowed_statuses:
        return False

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE automation_drafts
        SET status = ?
        WHERE id = ?
    """, (new_status, draft_id))

    updated = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return updated


if __name__ == "__main__":
    initialize_drafts_table()