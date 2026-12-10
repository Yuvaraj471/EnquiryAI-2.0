from datetime import datetime, date

from database.db import get_all_enquiries


def analyze_lead_attention(customer):

    reasons = []
    recommended_action = "Continue monitoring this lead."
    attention_level = "Low"

    today = date.today()

    priority = str(customer.get("priority") or "").lower()
    status = str(customer.get("status") or "").lower()
    email = customer.get("email")
    follow_up_date = customer.get("follow_up_date")

    follow_up_status = str(
        customer.get("follow_up_status") or ""
    ).lower()

    # 1. Check overdue and upcoming follow-ups
    if follow_up_date and follow_up_status != "completed":

        try:
            due_date = datetime.strptime(
                str(follow_up_date)[:10],
                "%Y-%m-%d"
            ).date()

            if due_date < today:

                attention_level = "Critical"

                reasons.append(
                    "Follow-up is overdue."
                )

                recommended_action = (
                    "Contact this customer immediately."
                )

            elif due_date == today:

                attention_level = "High"

                reasons.append(
                    "Follow-up is due today."
                )

                recommended_action = (
                    "Complete the scheduled follow-up today."
                )

        except (ValueError, TypeError):

            reasons.append(
                "Follow-up date could not be interpreted."
            )

    # 2. Hot lead without scheduled follow-up
    if priority == "hot lead" and not follow_up_date:

        attention_level = "High"

        reasons.append(
            "Hot lead does not have a scheduled follow-up."
        )

        recommended_action = (
            "Schedule a follow-up with this hot lead."
        )

    # 3. Warm lead without scheduled follow-up
    elif priority == "warm lead" and not follow_up_date:

        if attention_level == "Low":
            attention_level = "Medium"

        reasons.append(
            "Warm lead does not have a scheduled follow-up."
        )

        recommended_action = (
            "Plan a follow-up to maintain customer interest."
        )

    # 4. Missing customer email
    if not email:

        if attention_level == "Low":
            attention_level = "Medium"

        reasons.append(
            "Customer email address is missing."
        )

        recommended_action = (
            "Obtain the customer's email address."
        )

    # 5. New lead without scheduled follow-up
    if status == "new" and not follow_up_date:

        if attention_level == "Low":
            attention_level = "Medium"

        reasons.append(
            "New enquiry has no scheduled follow-up."
        )

    # Default result
    if not reasons:

        reasons.append(
            "No immediate attention required."
        )

    return {
        "customer_name": customer.get(
            "customer_name", "Unknown"
        ),
        "attention_level": attention_level,
        "needs_attention": attention_level in [
            "Critical",
            "High",
            "Medium"
        ],
        "reasons": reasons,
        "recommended_action": recommended_action
    }


def analyze_all_leads(customers):

    results = []

    for customer in customers:

        result = analyze_lead_attention(customer)

        results.append(result)

    priority_order = {
        "Critical": 1,
        "High": 2,
        "Medium": 3,
        "Low": 4
    }

    results.sort(
        key=lambda x: priority_order[
            x["attention_level"]
        ]
    )

    return results


# Connect to actual SQLite database
def get_leads_requiring_attention():

    database_records = get_all_enquiries()

    # Convert SQLite rows or dictionaries into dictionaries
    customers = [
        dict(record)
        for record in database_records
    ]

    results = analyze_all_leads(customers)

    attention_leads = [
        lead for lead in results
        if lead["needs_attention"]
    ]

    return attention_leads