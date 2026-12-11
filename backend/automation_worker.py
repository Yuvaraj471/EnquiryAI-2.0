
import json
import time

from database.db import (
    get_all_follow_ups,
    record_automation_failure
)

from backend.followup_intelligence import analyze_followup
from backend.followup_message_generator import generate_followup_message
from backend.automation_draft_manager import save_automation_draft


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

MAX_GENERATION_ATTEMPTS = 3
RETRY_DELAYS = [2, 4]


# --------------------------------------------------
# FAILURE TRACKING
# --------------------------------------------------

def record_failure_safely(
    customer,
    stage,
    error,
    retry_count=0
):
    try:
        failure_id = record_automation_failure(
            enquiry_id=customer.get("id"),
            customer_name=customer.get("customer_name"),
            stage=stage,
            error_type=type(error).__name__,
            error_message=str(error),
            retry_count=retry_count
        )

        print("Failure recorded. ID:", failure_id)

    except Exception as database_error:
        print(
            "Could not record automation failure:",
            database_error
        )


# --------------------------------------------------
# CUSTOMER DATA EXTRACTION
# --------------------------------------------------

def merge_customer_data(customer):

    customer_data = customer.get("customer_data")

    if not customer_data:
        return customer

    try:

        if isinstance(customer_data, str):
            customer_data = json.loads(customer_data)

        if isinstance(customer_data, dict):

            for key, value in customer_data.items():

                if customer.get(key) in (None, ""):
                    customer[key] = value

    except (json.JSONDecodeError, TypeError):

        print("Warning: Could not read customer data.")

    return customer


# --------------------------------------------------
# AI MESSAGE GENERATION WITH AUTOMATIC RETRIES
# --------------------------------------------------

def generate_message_with_retry(customer, intelligence):

    last_error = None

    for attempt in range(
        1,
        MAX_GENERATION_ATTEMPTS + 1
    ):

        try:

            print(
                f"Gemini generation attempt "
                f"{attempt}/{MAX_GENERATION_ATTEMPTS}"
            )

            message = generate_followup_message(
                customer,
                intelligence
            )

            if not isinstance(message, str) or not message.strip():

                raise ValueError(
                    "Gemini returned an empty message."
                )

            print("Message generated successfully.")

            return message.strip()

        except Exception as error:

            last_error = error

            print(
                f"Generation attempt {attempt} failed:",
                error
            )

            if attempt < MAX_GENERATION_ATTEMPTS:

                delay = RETRY_DELAYS[attempt - 1]

                print(
                    f"Retrying in {delay} seconds..."
                )

                time.sleep(delay)

    raise RuntimeError(
        f"Message generation failed after "
        f"{MAX_GENERATION_ATTEMPTS} attempts. "
        f"Last error: {last_error}"
    ) from last_error


# --------------------------------------------------
# MAIN AUTOMATION WORKER
# --------------------------------------------------

def prepare_due_followups():

    print("\nENQUIRYAI AUTOMATION WORKER")
    print("=" * 45)

    customers = get_all_follow_ups()

    if not customers:

        print("No scheduled follow-ups found.")

        return []

    prepared_emails = []

    failed_tasks = 0
    skipped_tasks = 0

    # --------------------------------------------------
    # PROCESS EACH CUSTOMER
    # --------------------------------------------------

    for customer in customers:

        customer = dict(customer)

        # Restore additional customer information
        customer = merge_customer_data(customer)

        print("\n" + "-" * 45)

        print(
            "Customer:",
            customer.get("customer_name")
        )

        # --------------------------------------------------
        # CHECK FOLLOW-UP STATUS
        # --------------------------------------------------

        if customer.get("follow_up_status") != "Pending":

            print(
                "Action: Skipped - follow-up is not pending."
            )

            skipped_tasks += 1

            continue

        # --------------------------------------------------
        # CHECK CUSTOMER EMAIL
        # --------------------------------------------------

        email = customer.get("email")

        if not email or "@" not in email:

            print(
                "Action: Skipped - customer email unavailable."
            )

            skipped_tasks += 1

            continue

        try:

            # --------------------------------------------------
            # STEP 1: ANALYZE FOLLOW-UP
            # --------------------------------------------------

            intelligence = analyze_followup(customer)

            urgency = intelligence["urgency"]

            print("Urgency:", urgency)

            if urgency not in ["Overdue", "Due Today"]:

                print("Action: Not due yet.")

                skipped_tasks += 1

                continue

            # --------------------------------------------------
            # STEP 2: GENERATE MESSAGE WITH RETRIES
            # --------------------------------------------------

            print(
                "Generating AI follow-up message..."
            )

            try:

                message = generate_message_with_retry(
                    customer,
                    intelligence
                )

            except Exception as error:

                record_failure_safely(
                    customer=customer,
                    stage="AI Message Generation",
                    error=error,
                    retry_count=MAX_GENERATION_ATTEMPTS
                )

                failed_tasks += 1

                print(
                    "Action: Failed - message generation unsuccessful."
                )

                continue

            # --------------------------------------------------
            # STEP 3: PREPARE EMAIL DRAFT
            # --------------------------------------------------

            prepared_email = {

                "enquiry_id": customer.get("id"),

                "customer_name": customer.get(
                    "customer_name"
                ),

                "recipient": email,

                "subject": (
                    "Follow-up regarding your enquiry"
                ),

                "body": message,

                "urgency": urgency

            }

            # --------------------------------------------------
            # STEP 4: SAVE DRAFT TO DATABASE
            # --------------------------------------------------

            result = save_automation_draft(
                prepared_email
            )

            if result["success"]:

                prepared_email["draft_id"] = (
                    result["draft_id"]
                )

                prepared_emails.append(
                    prepared_email
                )

                print(
                    "Email draft saved successfully!"
                )

                print(
                    "Draft ID:",
                    result["draft_id"]
                )

            else:

                error_message = result.get(
                    "message",
                    "Unknown draft saving error."
                )

                # Expected duplicate or missing-date skips
                expected_skip = (

                    "already exists" in error_message.lower()

                    or "duplicate" in error_message.lower()

                    or "no follow-up date" in error_message.lower()

                )

                if expected_skip:

                    print(
                        "Draft skipped:",
                        error_message
                    )

                    skipped_tasks += 1

                else:

                    record_failure_safely(
                        customer=customer,
                        stage="Draft Saving",
                        error=RuntimeError(error_message)
                    )

                    failed_tasks += 1

                    print(
                        "Draft saving failed."
                    )

        except Exception as error:

            # --------------------------------------------------
            # CUSTOMER-LEVEL ERROR HANDLING
            # --------------------------------------------------

            record_failure_safely(
                customer=customer,
                stage="Follow-up Processing",
                error=error
            )

            failed_tasks += 1

            print(
                "Customer processing failed:",
                error
            )

    # --------------------------------------------------
    # STEP 5: AUTOMATION SUMMARY
    # --------------------------------------------------

    print("\n" + "=" * 45)

    print("AUTOMATION SUMMARY")

    print("=" * 45)

    print(
        "Total follow-ups checked:",
        len(customers)
    )

    print(
        "New drafts saved:",
        len(prepared_emails)
    )

    print(
        "Skipped tasks:",
        skipped_tasks
    )

    print(
        "Failed tasks:",
        failed_tasks
    )

    return prepared_emails


# --------------------------------------------------
# DIRECT EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    drafts = prepare_due_followups()

    for index, draft in enumerate(
        drafts,
        start=1
    ):

        print(
            f"\nEMAIL DRAFT {index}"
        )

        print("-" * 45)

        print(
            "Draft ID:",
            draft["draft_id"]
        )

        print(
            "Customer:",
            draft["customer_name"]
        )

        print(
            "Recipient:",
            draft["recipient"]
        )

        print(
            "Subject:",
            draft["subject"]
        )

        print(
            "Urgency:",
            draft["urgency"]
        )

        print("\nMessage:")

        print(draft["body"])
