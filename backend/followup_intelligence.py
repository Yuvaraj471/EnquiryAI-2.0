from datetime import date, datetime


def analyze_followup(customer):

    followup_date = customer.get("follow_up_date")
    followup_status = customer.get("follow_up_status")
    priority = customer.get("priority")

    result = {
        "urgency": "Normal",
        "recommended_action": "Monitor customer activity.",
        "reason": ""
    }

    # Completed follow-up

    if followup_status == "Completed":

        result["urgency"] = "Completed"
        result["recommended_action"] = (
            "Review customer response and decide the next sales action."
        )
        result["reason"] = "Follow-up already completed."

        return result

    # Missing follow-up date

    if not followup_date:

        result["urgency"] = "Not Scheduled"
        result["recommended_action"] = (
            "Schedule a follow-up with this customer."
        )
        result["reason"] = "No follow-up date available."

        return result

    # Calculate remaining days

    scheduled_date = datetime.strptime(
        followup_date,
        "%Y-%m-%d"
    ).date()

    today = date.today()

    remaining_days = (scheduled_date - today).days

    # Overdue

    if remaining_days < 0:

        result["urgency"] = "Overdue"

        result["recommended_action"] = (
            "Contact the customer immediately and reschedule if necessary."
        )

        result["reason"] = (
            f"Follow-up is overdue by {abs(remaining_days)} days."
        )

    # Due today

    elif remaining_days == 0:

        result["urgency"] = "Due Today"

        result["recommended_action"] = (
            "Contact the customer today."
        )

        result["reason"] = "Follow-up is scheduled for today."

    # Due within three days

    elif remaining_days <= 3:

        result["urgency"] = "Upcoming"

        result["recommended_action"] = (
            "Prepare the customer discussion and contact them soon."
        )

        result["reason"] = (
            f"Follow-up is due in {remaining_days} days."
        )

    else:

        result["urgency"] = "Normal"

        result["recommended_action"] = (
            "Wait until the scheduled follow-up date."
        )

        result["reason"] = (
            f"Follow-up is due in {remaining_days} days."
        )

    # Increase attention for hot leads

    if priority == "Hot Lead" and followup_status == "Pending":

        if result["urgency"] in ["Overdue", "Due Today", "Upcoming"]:

            result["recommended_action"] += (
                " Prioritize this customer because they are a hot lead."
            )

    return result


def analyze_all_followups(customers):

    analyzed_customers = []

    for customer in customers:

        customer = dict(customer)

        analysis = analyze_followup(customer)

        customer.update(analysis)

        analyzed_customers.append(customer)

    return analyzed_customers


if __name__ == "__main__":

    sample_customer = {
        "customer_name": "Rahul",
        "priority": "Hot Lead",
        "follow_up_date": "2026-12-12",
        "follow_up_status": "Pending"
    }

    result = analyze_followup(sample_customer)

    print("\nENQUIRYAI FOLLOW-UP INTELLIGENCE")
    print("--------------------------------")

    for key, value in result.items():

        print(f"{key}: {value}")