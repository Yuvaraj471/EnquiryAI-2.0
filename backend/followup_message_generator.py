
import os
import json

from dotenv import load_dotenv
from google import genai

load_dotenv()


def get_api_key():
    # First check environment variables
    api_key = os.getenv("GENAI_API_KEY")

    if api_key:
        return api_key

    # Then check Streamlit Cloud secrets
    try:
        import streamlit as st
        api_key = st.secrets.get("GENAI_API_KEY")

        if api_key:
            return api_key

    except Exception:
        pass

    return None


def generate_followup_message(customer, intelligence):

    api_key = get_api_key()

    if not api_key:
        raise ValueError(
            "GENAI_API_KEY is missing. Configure it in Streamlit Cloud Secrets."
        )

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are a professional business communication assistant.

Generate a personalized customer follow-up email.

CUSTOMER INFORMATION:
{json.dumps(customer, indent=2, default=str)}

FOLLOW-UP INTELLIGENCE:
{json.dumps(intelligence, indent=2, default=str)}

INSTRUCTIONS:
1. Address the customer by name if available.
2. Refer specifically to their original enquiry.
3. Mention the requested service if available.
4. Use the follow-up notes when relevant.
5. Keep the message friendly and professional.
6. Keep the email concise and natural.
7. Never invent customer information.
8. Never invent prices, deadlines or business promises.
9. Never mention internal testing or automation processes.
10. Never expose internal lead scores or classifications.
11. Never include a subject line in the email body.
12. Never use placeholders such as [Your Name] or [Your Company].
13. Do not invent a sender identity or company name.
14. End with a simple professional closing.

Return ONLY the email body.
"""

    response = client.interactions.create(
        model="gemini-3.5-flash-lite",
        input=prompt,
        generation_config={
            "temperature": 0.3,
            "max_output_tokens": 300
        }
    )

    return response.output_text.strip()
