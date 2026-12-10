import re


def extract_budget(budget):

    if not budget:
        return 0

    numbers = re.findall(r"\d+", str(budget))

    if numbers:
        return int(numbers[0])

    return 0


def calculate_lead_score(customer_data):

    score = 0

    budget = extract_budget(customer_data.get("budget"))

    timeline = str(
        customer_data.get("timeline") or ""
    ).lower()

    email = customer_data.get("email")

    service = customer_data.get("required_service")

    # Budget scoring
    if budget >= 50000:
        score += 30

    elif budget >= 20000:
        score += 20

    elif budget > 0:
        score += 10

    # Timeline scoring
    if any(word in timeline for word in [
        "immediately", "asap", "urgent", "week"
    ]):
        score += 30

    elif any(word in timeline for word in [
        "month", "within 3 months"
    ]):
        score += 20

    elif timeline:
        score += 10

    # Contact scoring
    if email:
        score += 20

    # Service requirement scoring
    if service and service.lower() not in [
        "null", "unknown", "not specified"
    ]:
        score += 20

    # Priority classification
    if score >= 75:
        priority = "Hot Lead"

    elif score >= 50:
        priority = "Warm Lead"

    else:
        priority = "Cold Lead"

    return {
        "lead_score": score,
        "priority": priority
    }


# Testing
if __name__ == "__main__":

    customer_data = {
        "customer_name": "Rahul",
        "email": "rahul@gmail.com",
        "company": "ABC Technologies",
        "required_service": "AI chatbot for e-commerce website",
        "budget": "50000 rupees",
        "timeline": "one month",
        "requirements": "AI chatbot development"
    }

    result = calculate_lead_score(customer_data)

    print("\nENQUIRYAI 2.0 - LEAD QUALIFICATION")
    print("----------------------------------")

    print("Customer:", customer_data["customer_name"])
    print("Lead Score:", result["lead_score"], "/ 100")
    print("Priority:", result["priority"])