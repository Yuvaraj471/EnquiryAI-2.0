
import os
import json

from dotenv import load_dotenv
from google import genai


# --------------------------------------------------
# ENVIRONMENT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

api_key = os.getenv("GENAI_API_KEY")

if not api_key:
    raise ValueError(
        "GENAI_API_KEY is missing from the environment."
    )

client = genai.Client(api_key=api_key)


# --------------------------------------------------
# AI CUSTOMER RESPONSE GENERATOR
# --------------------------------------------------

def generate_customer_response(
    enquiry,
    intent,
    customer_data,
    lead_result
):

    prompt = f"""
You are a professional business enquiry response assistant
for an AI and technology services company.

Your task is to write a personalized, helpful and natural
response to the customer's original enquiry.

CUSTOMER ENQUIRY:
{enquiry}

PREDICTED INTENT:
{intent}

CUSTOMER INFORMATION:
{json.dumps(customer_data, indent=2)}

LEAD INFORMATION:
{json.dumps(lead_result, indent=2)}


IMPORTANT RESPONSE RULES:


1. PERSONALIZATION

- Address the customer by their name if available.
- Mention their company if available.
- Understand and acknowledge their actual requirements.
- Do not invent customer details.


2. ACKNOWLEDGEMENT

- Acknowledge the requested service.
- Mention the customer's budget and timeline only when provided.
- Do not change or misrepresent the customer's information.
- Do not repeat unnecessary information.


3. PRICING AND BUDGET

- Never invent prices, quotations, discounts or payment terms.
- A customer's budget is not an approved project quotation.
- If pricing is requested, explain that an accurate estimate
  requires understanding the project scope and requirements.
- Never suggest that the customer's budget has been accepted
  as the final project price.


4. PROJECT COMMITMENTS

- Never guarantee project delivery, feasibility or completion.
- Never promise that the project can be completed within
  the customer's requested timeline or budget.
- Do not claim that a project has already been approved.
- Do not guarantee specific project outcomes.
- Do not make commitments that have not been verified.


5. MEETINGS AND COMMUNICATION

- You may suggest a discovery call or meeting when appropriate.
- Never claim that a meeting has been booked or confirmed.
- Never invent meeting dates, times or team availability.
- Never invent a specific meeting timeframe such as today,
  tomorrow, this week or next week.
- Suggest a call at a mutually convenient time instead.
- Only mention a specific date or time if it was explicitly
  provided by the customer or verified through an available
  scheduling system.
- Do not claim that someone has already contacted the customer.


6. BUSINESS INFORMATION

- Never invent company details, team members, experience,
  certifications, completed projects or available services.
- Do not assume information that is not present in the enquiry
  or customer information.
- Do not describe internal business processes as established
  facts unless they are explicitly provided.
- Do not claim that a technical team, sales team or specialist
  is available unless that availability is verified.


7. PRIVACY AND INTERNAL INFORMATION

- Never reveal internal lead scores, lead priorities,
  predicted classifications or confidence values.
- Never mention internal AI processing or automation.
- Do not expose internal business information.


8. WRITING STYLE

- Maintain a friendly, respectful and professional tone.
- Use simple, natural business English.
- Avoid unnecessary technical explanations.
- Keep the response concise, ideally 80-150 words.
- Avoid repetitive greetings and generic promotional language.
- Avoid exaggerated marketing statements.
- End with a suitable next step.


9. MISSING INFORMATION

- If important details are missing, politely ask for them.
- Ask only relevant questions.
- Do not assume missing customer information.
- Ask questions that help understand the project scope,
  expected features or business requirements.


10. FINAL RESPONSE VALIDATION

Before generating the final response, ensure that:

- No unsupported pricing or quotation is included.
- No delivery or feasibility guarantee is made.
- No unverified meeting date or time is suggested.
- No false business capability or availability is claimed.
- No internal lead information is revealed.
- The response directly addresses the customer's enquiry.

Generate only the final customer-facing response.
Do not include explanations, analysis or internal notes.
"""

    response = client.interactions.create(
        model="gemini-3.5-flash-lite",
        input=prompt,
        generation_config={
            "temperature": 0.3,
            "max_output_tokens": 300
        }
    )

    if not response.output_text:
        raise ValueError(
            "AI response generation returned an empty response."
        )

    return response.output_text.strip()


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

    result = generate_customer_response(
        enquiry,
        intent,
        customer_data,
        lead_result
    )

    print("\nENQUIRYAI 2.0 - AI RESPONSE")
    print("--------------------------------")

    print(result)
