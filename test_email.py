from backend.email_service import send_email

result = send_email(
    to_email="YOUR_PERSONAL_GMAIL@gmail.com",
    subject="EnquiryAI 2.0 - Email History Test",
    body="Testing Gmail integration with SQLite.",
    enquiry_id=2
)

print(result)