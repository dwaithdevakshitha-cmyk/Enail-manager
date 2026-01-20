import os
import base64
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from googleapiclient.errors import HttpError

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# CONFIG
# -----------------------------
SCOPES = ['https://www.googleapis.com/auth/gmail.send']
TOKEN_FILE = 'token_akshitha.json'
CREDENTIALS_FILE =r"C:\Users\HP\projects_app\email manager\crendentials.json"

# 👇 IMAGE YOU SAVED
ATTACHMENT_FILE = 'Dwaith.pptx'

# -----------------------------
# GMAIL SERVICE
# -----------------------------
def get_gmail_service():
    creds = None

    if os.path.exists(TOKEN_FILE):
        print(f"🔁 Using existing token: {TOKEN_FILE}")
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        print("🆕 No valid token found — opening Google login...")
        flow = InstalledAppFlow.from_client_secrets_file(
            CREDENTIALS_FILE, SCOPES
        )
        creds = flow.run_local_server(port=0)

        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())

        print(f"✅ Token created: {TOKEN_FILE}")

    return build("gmail", "v1", credentials=creds)


# -----------------------------
# SEND EMAIL WITH IMAGE
# -----------------------------
def send_mail(to_email, body, subject="Career Opportunity | Dwaith Intotech"):
    try:
        service = get_gmail_service()

        # 1️⃣ Create email container
        message = MIMEMultipart()
        message['To'] = to_email
        message['From'] = 'me'
        message['Subject'] = subject

        # 2️⃣ Add email body
        message.attach(MIMEText(body, 'plain'))

        # 3️⃣ Attach file
        if os.path.exists(ATTACHMENT_FILE):
            with open(ATTACHMENT_FILE, "rb") as f:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(f.read())

            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f'attachment; filename="{os.path.basename(ATTACHMENT_FILE)}"'
            )
            message.attach(part)
        else:
            print(f"⚠️ Attachment file not found: {ATTACHMENT_FILE}")

        # 4️⃣ Encode and send
        raw_message = base64.urlsafe_b64encode(
            message.as_bytes()
        ).decode()

        service.users().messages().send(
            userId="me",
            body={"raw": raw_message}
        ).execute()

        print(f"📎 Email sent to {to_email} with attachment")
        return True

    except HttpError as error:
        print(f"❌ Gmail API error: {error}")
        raise error
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        raise e

# -----------------------------
# TEST (optional)
# -----------------------------
if __name__ == '__main__':
    send_mail(
        "dwaith.devakshitha@gmail.com",
        "This is a test email with image attachment.\n\nRegards,\nDwaith Intotech"
    )
