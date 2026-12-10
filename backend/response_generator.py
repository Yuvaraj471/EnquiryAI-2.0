import os
import json

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GENAI_API_KEY")
)


def generate_customer_response(
    enquiry,
    intent,
    customer_data,
    lead_result
):

    prompt = f"""
    You are an intelligent business enquiry assistant.

    Generate a professional and personalized response
    to the customer's enquiry.

    CUSTOMER ENQUIRY:
    {enquiry}

    PREDICTED INTENT:
    {intent}

    CUSTOMER INFORMATION:
    {json.dumps(customer_data, indent=2)}

    LEAD INFORMATION:
    {json.dumps(lead_result, indent=2)}

    INSTRUCTIONS:

    1. Address the customer by name if available.
    2. Understand their actual requirements.
    3. Acknowledge their budget and timeline if provided.
    4. Maintain a friendly and professional tone.
    5. Suggest an appropriate next step.
    6. Do not invent prices, services or company details.
    7. Never reveal internal lead scores or classifications.
    8. Do not mention internal AI processing.
    9. Keep the response concise and natural.

    Generate only the customer-facing response.
    """

    response = client.interactions.create(
        model="gemini-3.5-flash-lite",
        input=prompt,
        generation_config={
            "temperature": 0.4,
            "max_output_tokens": 300
        }
    )

    return response.output_text.strip()


# Testing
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