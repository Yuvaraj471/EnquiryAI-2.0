import base64
from email.message import EmailMessage

from googleapiclient.errors import HttpError

from backend.gmail_auth import get_gmail_service

from database.db import save_email_log


def send_email(
    to_email,
    subject,
    body,
    enquiry_id=None
):

    if not to_email or "@" not in to_email:
        raise ValueError("Invalid recipient email address")

    if not subject or not subject.strip():
        raise ValueError("Email subject cannot be empty")

    if not body or not body.strip():
        raise ValueError("Email body cannot be empty")

    message_id = None

    try:

        # Create email message
        message = EmailMessage()

        message["To"] = to_email
        message["Subject"] = subject

        message.set_content(body)

        # Encode email
        encoded_message = base64.urlsafe_b64encode(
            message.as_bytes()
        ).decode()

        email_body = {
            "raw": encoded_message
        }

        # Connect to Gmail
        service = get_gmail_service()

        # Send email
        sent_message = service.users().messages().send(
            userId="me",
            body=email_body
        ).execute()

        message_id = sent_message["id"]

        # Save successful email history
        save_email_log(
            enquiry_id=enquiry_id,
            recipient=to_email,
            subject=subject,
            body=body,
            message_id=message_id,
            status="Sent"
        )

        return {
            "success": True,
            "message": "Email sent successfully!",
            "message_id": message_id,
            "thread_id": sent_message.get("threadId")
        }

    except Exception as error:

        # Record failed attempt
        try:

            save_email_log(
                enquiry_id=enquiry_id,
                recipient=to_email,
                subject=subject,
                body=body,
                message_id=message_id,
                status="Failed"
            )

        except Exception as db_error:

            print("Email log error:", db_error)

        return {
            "success": False,
            "message": str(error)
        }