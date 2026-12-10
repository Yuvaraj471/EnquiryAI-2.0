import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

CREDENTIALS_FILE = PROJECT_ROOT / "credentials.json"
TOKEN_FILE = PROJECT_ROOT / "token.json"

# Permission to send emails only
SCOPES = ["https://www.googleapis.com/auth/gmail.send"]


def get_gmail_service():

    creds = None

    # Load previously saved authentication
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(
            str(TOKEN_FILE), SCOPES
        )

    # Refresh expired authentication
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())

    # Start OAuth login if authentication is unavailable
    if not creds or not creds.valid:

        if not CREDENTIALS_FILE.exists():
            raise FileNotFoundError(
                f"credentials.json not found at: {CREDENTIALS_FILE}"
            )

        flow = InstalledAppFlow.from_client_secrets_file(
            str(CREDENTIALS_FILE), SCOPES
        )

        creds = flow.run_local_server(port=0)

    # Save authentication securely
    TOKEN_FILE.write_text(
        creds.to_json(),
        encoding="utf-8"
    )

    # Build Gmail API service
    service = build(
        "gmail",
        "v1",
        credentials=creds
    )

    return service