from google import genai
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

api_key = os.getenv("GENAI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

# Initialize Gemini client
client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"


# Function 1: Generate AI Response
def generate_response(enquiry):

    system_instruction = """
    You are EnquiryAI, an intelligent business enquiry assistant.

    Your responsibilities:

    1. Understand customer enquiries.
    2. Identify customer requirements.
    3. Communicate professionally.
    4. Provide clear and helpful responses.
    5. Never invent customer information.
    """

    response = client.interactions.create(
        model=MODEL,
        input=enquiry,
        system_instruction=system_instruction,
        generation_config={
            "temperature": 0.3,
            "max_output_tokens": 300
        }
    )

    return response.output_text


# Function 2: Detect Customer Intent
def detect_intent(enquiry):

    prompt = f"""
    Analyze the following customer enquiry.

    Identify the customer's intent.

    Choose exactly one category from:

    - Service Request
    - Pricing Enquiry
    - Meeting Request
    - General Enquiry
    - Partnership
    - Support Request

    Customer Enquiry:
    {enquiry}

    Return only the category name.
    """

    response = client.interactions.create(
        model=MODEL,
        input=prompt,
        generation_config={
            "temperature": 0.1,
            "max_output_tokens": 50
        }
    )

    return response.output_text.strip()


# Main Program
print("=" * 50)
print("       ENQUIRYAI - BUSINESS ASSISTANT")
print("=" * 50)

enquiry = input("\nEnter Customer Enquiry: ")

# Detect intent
intent = detect_intent(enquiry)

# Generate response
result = generate_response(enquiry)

# Display results
print("\n" + "=" * 50)
print("           CUSTOMER ANALYSIS")
print("=" * 50)

print("\nCustomer Intent:")
print(intent)

print("\nAI Response:")
print(result)

print("\n" + "=" * 50)