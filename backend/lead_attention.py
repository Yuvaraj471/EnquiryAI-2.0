from datetime import datetime, date

from database.db import get_all_enquiries


ATTENTION_RANK = {
    "Low": 0,
    "Medium": 1,
    "High": 2,
    "Critical": 3,
}


def analyze_lead_attention(customer):
    """
    Evaluate one enquiry and return its attention level, reasons,
    recommended action, and database customer ID.
    """

    reasons = []
    recommended_action = "Continue monitoring this lead."
    attention_level = "Low"

    today = date.today()

    priority = str(customer.get("priority") or "").strip().lower()
    status = str(customer.get("status") or "").strip().lower()
    email = customer.get("email")
    follow_up_date = customer.get("follow_up_date")
    follow_up_status = str(
        customer.get("follow_up_status") or ""
    ).strip().lower()

    def raise_attention(level, action):
        nonlocal attention_level, recommended_action

        if ATTENTION_RANK[level] > ATTENTION_RANK[attention_level]:
            attention_level = level
            recommended_action = action

    # 1. Check overdue and due-today follow-ups.
    if follow_up_date and follow_up_status != "completed":
        try:
            due_date = datetime.strptime(
                str(follow_up_date)[:10],
                "%Y-%m-%d"
            ).date()

            if due_date < today:
                raise_attention(
                    "Critical",
                    "Contact this customer immediately."
                )
                reasons.append("Follow-up is overdue.")

            elif due_date == today:
                raise_attention(
                    "High",
                    "Complete the scheduled follow-up today."
                )
                reasons.append("Follow-up is due today.")

        except (ValueError, TypeError):
            reasons.append(
                "Follow-up date could not be interpreted."
            )

    # 2. Hot lead without a scheduled follow-up.
    if priority == "hot lead" and not follow_up_date:
        raise_attention(
            "High",
            "Schedule a follow-up with this hot lead."
        )
        reasons.append(
            "Hot lead does not have a scheduled follow-up."
        )

    # 3. Warm lead without a scheduled follow-up.
    elif priority == "warm lead" and not follow_up_date:
        raise_attention(
            "Medium",
            "Plan a follow-up to maintain customer interest."
        )
        reasons.append(
            "Warm lead does not have a scheduled follow-up."
        )

    # 4. Missing customer email.
    if not email:
        raise_attention(
            "Medium",
            "Obtain the customer's email address."
        )
        reasons.append("Customer email address is missing.")

    # 5. New lead without a scheduled follow-up.
    if status == "new" and not follow_up_date:
        raise_attention(
            "Medium",
            "Schedule an initial follow-up for this new enquiry."
        )
        reasons.append(
            "New enquiry has no scheduled follow-up."
        )

    if not reasons:
        reasons.append("No immediate attention required.")

    return {
        "customer_id": customer.get("id"),
        "customer_name": customer.get("customer_name") or "Unknown",
        "attention_level": attention_level,
        "needs_attention": attention_level in {
            "Critical", "High", "Medium"
        },
        "reasons": reasons,
        "recommended_action": recommended_action,
    }


def analyze_all_leads(customers):
    results = [
        analyze_lead_attention(customer)
        for customer in customers
    ]

    results.sort(
        key=lambda item: ATTENTION_RANK.get(
            item.get("attention_level"), 0
        )
    )

    return results


def get_leads_requiring_attention():
    """
    Read enquiries from SQLite and return only leads that need attention.
    """

    database_records = get_all_enquiries()
    customers = [dict(record) for record in database_records]

    results = analyze_all_leads(customers)

    return [
        lead for lead in results
        if lead["needs_attention"]
    ]
