
import json

from database.db import get_all_follow_ups

from backend.followup_intelligence import analyze_followup
from backend.followup_message_generator import generate_followup_message

from backend.automation_draft_manager import (
    save_automation_draft
)


def prepare_due_followups():

    print("\nENQUIRYAI AUTOMATION WORKER")
    print("=" * 40)

    customers = get_all_follow_ups()

    if not customers:
        print("No scheduled follow-ups found.")
        return []

    prepared_emails = []

    for customer in customers:

        customer = dict(customer)

        customer_data = customer.get("customer_data")

        if customer_data:
            try:
                if isinstance(customer_data, str):
                    customer_data = json.loads(customer_data)

                if isinstance(customer_data, dict):
                    for key, value in customer_data.items():
                        if customer.get(key) in (None, ""):
                            customer[key] = value

            except (json.JSONDecodeError, TypeError):
                print("Warning: Could not read customer data.")

        if customer.get("follow_up_status") != "Pending":
            continue

        intelligence = analyze_followup(customer)

        urgency = intelligence["urgency"]

        print(f"\nCustomer: {customer.get('customer_name')}")
        print(f"Urgency: {urgency}")

        if urgency not in ["Overdue", "Due Today"]:
            print("Action: Not due yet.")
            continue

        email = customer.get("email")

        if not email or "@" not in email:
            print("Action: Skipped - customer email unavailable.")
            continue

        print("Generating AI follow-up message...")

        try:

            message = generate_followup_message(
                customer,
                intelligence
            )

            prepared_email = {
                "enquiry_id": customer.get("id"),
                "customer_name": customer.get("customer_name"),
                "recipient": email,
                "subject": "Follow-up regarding your enquiry",
                "body": message,
                "urgency": urgency
            }

            result = save_automation_draft(prepared_email)

            if result["success"]:

                prepared_email["draft_id"] = result["draft_id"]

                prepared_emails.append(prepared_email)

                print("Email draft generated and saved successfully!")
                print("Draft ID:", result["draft_id"])

            else:
                print("Draft not saved:", result["message"])

        except Exception as error:
            print("Automation error:", error)

    print("\n" + "=" * 40)
    print("AUTOMATION SUMMARY")
    print("=" * 40)

    print("Total follow-ups checked:", len(customers))
    print("New drafts saved:", len(prepared_emails))

    return prepared_emails


if __name__ == "__main__":

    drafts = prepare_due_followups()

    for index, draft in enumerate(drafts, start=1):

        print(f"\nEMAIL DRAFT {index}")
        print("-" * 40)

        print("Draft ID:", draft["draft_id"])
        print("Customer:", draft["customer_name"])
        print("Recipient:", draft["recipient"])
        print("Subject:", draft["subject"])
        print("Urgency:", draft["urgency"])

        print("\nMessage:")
        print(draft["body"])
