import os
import json

from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

# Initialize Gemini
client = genai.Client(
    api_key=os.getenv("GENAI_API_KEY")
)


def extract_customer_information(enquiry):

    prompt = f"""
    You are a customer information extraction assistant.

    Extract the following information from the customer enquiry.

    Return ONLY valid JSON with these fields:

    {{
        "customer_name": "",
        "email": "",
        "company": "",
        "required_service": "",
        "budget": "",
        "timeline": "",
        "requirements": ""
    }}

    Rules:
    1. Do not invent information.
    2. If information is unavailable, return null.
    3. Keep the requirements concise.
    4. Return valid JSON only.

    Customer Enquiry:
    {enquiry}
    """

    response = client.interactions.create(
        model="gemini-3.5-flash-lite",
        input=prompt,
        generation_config={
            "temperature": 0.1,
            "max_output_tokens": 300
        }
    )

    result = response.output_text.strip()

    # Remove Markdown formatting if present
    if result.startswith("```"):
        result = result.split("\n", 1)[1]
        result = result.rsplit("```", 1)[0].strip()

    try:
        customer_data = json.loads(result)
        return customer_data

    except json.JSONDecodeError:
        print("Invalid JSON response received from Gemini.")
        return None


# Test the extractor
if __name__ == "__main__":

    enquiry = """
    Hello, I'm Rahul from ABC Technologies.
    We need an AI chatbot for our e-commerce website.
    Our budget is around 50000 rupees.
    We want to complete it within one month.
    Contact me at rahul@gmail.com.
    """

    information = extract_customer_information(enquiry)

    print("\nENQUIRYAI 2.0 - CUSTOMER INFORMATION")
    print("------------------------------------")

    if information:
        print(json.dumps(information, indent=4))