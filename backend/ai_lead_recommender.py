import json
import re

from backend.response_generator import client


MODEL_NAME = "gemini-3.5-flash-lite"


def generate_ai_lead_recommendation(
    enquiry,
    intent,
    customer_data,
    lead_result,
    attention_result
):
    """
    Generate AI-powered lead recommendations using Gemini.
    """

    prompt = f"""
You are an experienced business sales intelligence assistant.

Analyze the customer enquiry and provide actionable
recommendations to help a sales team manage leads.

CUSTOMER ENQUIRY:
{enquiry}

PREDICTED INTENT:
{intent}

CUSTOMER INFORMATION:
{json.dumps(customer_data, indent=2)}

LEAD INFORMATION:
{json.dumps(lead_result, indent=2)}

ATTENTION INFORMATION:
{json.dumps(attention_result, indent=2)}

YOUR TASK:

Analyze the lead and return the following information:

1. contact_priority:
   Choose one: Immediate, High, Medium, Low.

2. reasoning:
   Explain why this lead should receive this priority.

3. recommended_action:
   Suggest the next practical action for the sales team.

4. suggested_message:
   Write a short, professional message for contacting
   the customer.

5. opportunity_signals:
   List the positive indicators found in the enquiry.

6. missing_information:
   Identify important information that is missing.

IMPORTANT RULES:

- Base your analysis only on the supplied information.
- Never invent customer details, budget or requirements.
- Do not assume that a lead will convert.
- Do not invent conversion probabilities or percentages.
- Consider existing lead priority and attention level.
- Treat missing information as uncertainty, not as a
  negative judgement about the customer.
- Never expose internal lead scores to customers.
- Keep recommendations practical and concise.
- Return valid JSON only.

EXPECTED JSON FORMAT:

{{
    "contact_priority": "High",
    "reasoning": "Explanation here",
    "recommended_action": "Action here",
    "suggested_message": "Customer message here",
    "opportunity_signals": [
        "Signal 1",
        "Signal 2"
    ],
    "missing_information": [
        "Missing information 1"
    ]
}}
"""

    try:

        response = client.interactions.create(
            model=MODEL_NAME,
            input=prompt,
            generation_config={
                "temperature": 0.3,
                "max_output_tokens": 700
            }
        )

        result = response.output_text.strip()

        # Remove JSON markdown formatting if present
        result = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            result,
            flags=re.IGNORECASE
        ).strip()

        recommendation = json.loads(result)

        required_fields = [
            "contact_priority",
            "reasoning",
            "recommended_action",
            "suggested_message",
            "opportunity_signals",
            "missing_information"
        ]

        for field in required_fields:
            if field not in recommendation:
                raise ValueError(
                    f"Missing field in Gemini response: {field}"
                )

        valid_priorities = [
            "Immediate",
            "High",
            "Medium",
            "Low"
        ]

        if recommendation["contact_priority"] not in valid_priorities:
            raise ValueError("Invalid contact priority returned.")

        return {
            "success": True,
            "recommendation": recommendation
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error),
            "recommendation": None
        }


# --------------------------------------------------
# TESTING
# --------------------------------------------------

if __name__ == "__main__":

    enquiry = """
    Hello, I'm Rahul from ABC Technologies.

    We need an AI chatbot for our e-commerce website.
    Our budget is around 50000 rupees.
    We want to complete it within one month.

    Contact me at rahul@gmail.com.
    """

    intent = "Service Request"

    customer_data = {
        "customer_name": "Rahul",
        "email": "rahul@gmail.com",
        "company": "ABC Technologies",
        "required_service": "AI chatbot for e-commerce website",
        "budget": "50000 rupees",
        "timeline": "one month",
        "requirements": "AI chatbot development"
    }

    lead_result = {
        "lead_score": 90,
        "priority": "Hot Lead"
    }

    attention_result = {
        "attention_level": "High",
        "needs_attention": True,
        "reasons": [
            "Hot lead does not have a scheduled follow-up.",
            "New enquiry has no scheduled follow-up."
        ],
        "recommended_action": (
            "Schedule a follow-up with this hot lead."
        )
    }

    result = generate_ai_lead_recommendation(
        enquiry,
        intent,
        customer_data,
        lead_result,
        attention_result
    )

    print("\nENQUIRYAI 2.0 - AI LEAD RECOMMENDATION")
    print("=" * 50)

    if result["success"]:

        recommendation = result["recommendation"]

        for key, value in recommendation.items():

            print(f"\n{key.replace('_', ' ').title()}:")

            if isinstance(value, list):
                for item in value:
                    print("-", item)
            else:
                print(value)

    else:
        print("Recommendation failed:")
        print(result["error"])