import os
import time
import base64
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.auth.transport.requests import Request

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
TOKEN_FILE = 'token.json'
SEEN_FILE = 'seen_replies.txt'   # to avoid duplicate notifications

def get_gmail_service():
    creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    return build('gmail', 'v1', credentials=creds)

def decode_body(payload):
    if 'parts' in payload:
        for part in payload['parts']:
            if part['mimeType'] == 'text/plain':
                data = part['body'].get('data')
                if data:
                    return base64.urlsafe_b64decode(data).decode(errors='ignore')
    else:
        data = payload['body'].get('data')
        if data:
            return base64.urlsafe_b64decode(data).decode(errors='ignore')
    return ""

def load_seen():
    if not os.path.exists(SEEN_FILE):
        return set()
    with open(SEEN_FILE, 'r') as f:
        return set(line.strip() for line in f.readlines())

def save_seen(msg_id):
    with open(SEEN_FILE, 'a') as f:
        f.write(msg_id + "\n")

def check_replies():
    service = get_gmail_service()
    seen = load_seen()

    results = service.users().messages().list(
        userId='me',
        q='in:inbox'
    ).execute()

    messages = results.get('messages', [])
    if not messages:
        return

    for msg in messages:
        msg_id = msg['id']
        if msg_id in seen:
            continue

        data = service.users().messages().get(
            userId='me',
            id=msg_id,
            format='full'
        ).execute()

        headers = data['payload']['headers']
        sender = subject = ""

        for h in headers:
            if h['name'] == 'From':
                sender = h['value']
            if h['name'] == 'Subject':
                subject = h['value']

        body = decode_body(data['payload'])

        print("\n🔔 NEW REPLY RECEIVED")
        print("📧 From:", sender)
        print("📌 Subject:", subject)
        print("💬 Message:\n", body[:500])

        save_seen(msg_id)

def run_notifier():
    print("📡 Reply notifier started... (Ctrl+C to stop)")
    while True:
        check_replies()
        time.sleep(60)   # check every 1 minute

if __name__ == "__main__":
    run_notifier()
