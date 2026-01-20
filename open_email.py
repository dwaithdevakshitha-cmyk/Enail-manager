import os
import time
import shutil
from gmail_send import send_mail   # reuse API sender

EMAILS_DIR = "generated_emails"
SENT_DIR = "sent"

def send_all_emails():
    if not os.path.exists(EMAILS_DIR):
        print("❌ Folder generated_emails not found.")
        return

    if not os.path.exists(SENT_DIR):
        os.makedirs(SENT_DIR)

    count = 0

    for file in os.listdir(EMAILS_DIR):
        if not file.endswith(".txt"):
            continue

        path = os.path.join(EMAILS_DIR, file)

        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        # Extract email & subject
        to_email = lines[0].replace("To:", "").strip()
        subject = "Career Opportunity | Dwaith Intotech"

        for line in lines:
            if line.startswith("Subject:"):
                subject = line.replace("Subject:", "").strip()

        message = "".join(lines[2:])

        print(f"📨 Sending to {to_email}...")

        success = False

        # 🔁 Retry logic (max 3 attempts)
        for attempt in range(3):
            try:
                send_mail(to_email, message, subject=subject)
                shutil.move(path, os.path.join(SENT_DIR, file))
                count += 1
                success = True
                print(f"✅ Sent successfully to {to_email}")
                break
            except Exception as e:
                print(f"⚠️ Attempt {attempt + 1} failed for {to_email}: {e}")
                time.sleep(5)  # wait before retry

        if not success:
            print(f"❌ Giving up on {to_email}")

        # ⏳ Wait before next email (VERY IMPORTANT)
        time.sleep(3)

    print(f"\n🎉 ALL DONE — Newly sent {count} emails!")

if __name__ == "__main__":
    send_all_emails()
