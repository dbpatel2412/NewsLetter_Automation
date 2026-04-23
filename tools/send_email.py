import sys
import os
import base64
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

SENDER_EMAIL = os.getenv("GMAIL_SENDER_EMAIL")
TOKEN_FILE = "token.json"
INPUT_FILE = ".tmp/newsletter.html"
SCOPES = ["https://www.googleapis.com/auth/gmail.send"]


def send_newsletter(recipient: str, subject: str, html_body: str) -> str:
    if not os.path.exists(TOKEN_FILE):
        raise FileNotFoundError(
            f"{TOKEN_FILE} not found. Run 'python tools/setup_gmail.py' first."
        )

    creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    service = build("gmail", "v1", credentials=creds)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = SENDER_EMAIL
    msg["To"] = recipient
    msg.attach(MIMEText(html_body, "html"))

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode("utf-8")
    result = service.users().messages().send(userId="me", body={"raw": raw}).execute()
    return result["id"]


def main():
    if len(sys.argv) < 3:
        print("Usage: python tools/send_email.py <recipient_email> <subject>")
        sys.exit(1)

    recipient = sys.argv[1]
    subject = " ".join(sys.argv[2:])

    if not os.path.exists(INPUT_FILE):
        print(f"Error: {INPUT_FILE} not found. Run format_newsletter.py first.")
        sys.exit(1)

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        html_body = f.read()

    print(f"Sending newsletter to: {recipient}")
    print(f"Subject: {subject}")

    message_id = send_newsletter(recipient, subject, html_body)
    print(f"Email sent successfully. Message ID: {message_id}")


if __name__ == "__main__":
    main()
