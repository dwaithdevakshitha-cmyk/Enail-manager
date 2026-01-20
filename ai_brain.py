import subprocess
import pandas as pd
import os
import time
import json
import urllib.request
from gmail_send import send_mail

# -----------------------------------------
# Configuration
# -----------------------------------------
INPUT_FILE = "candidates.csv"
OUTPUT_DIR = "generated_emails"
SENT_DIR = "sent"
# Mistral is slow, Llama3.2:1b or Qwen2.5:1.5b are much faster for email drafting
MODEL_NAME = "mistral" 

# Path to Ollama executable (handling cases where PATH isn't updated)
OLLAMA_EXE = os.path.expandvars(r"%LOCALAPPDATA%\Programs\Ollama\ollama.exe")
if not os.path.exists(OLLAMA_EXE):
    OLLAMA_EXE = "ollama"

# -----------------------------------------
# Load candidates from CSV
# -----------------------------------------
def load_candidates():
    if not os.path.exists(INPUT_FILE):
        print(f"Error: {INPUT_FILE} not found!")
        return []
    
    try:
        df = pd.read_csv(INPUT_FILE)
        # Clean data (remove empty rows)
        df = df.dropna(subset=['name', 'email'])
        return df.to_dict('records')
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return []

# -----------------------------------------
# Generate personalized recruitment email
# -----------------------------------------

def generate_email_text(candidate_name):
    print(f"  --> Formatting email for {candidate_name}...")
    
    subject = "Pleasure Talking to you Dwaith Infotech - Profile"
    
    body = f"""Dear {candidate_name},

Greetings for the Day !

Dwaith Infotech Pvt Ltd is a leading manpower solutions provider, established in 2008 by a group of industry veterans with an average experience of 20+ years to cater to manpower requirements across verticals. We specialize in catering to diverse workforce requirements across multiple industry verticals, including Engineering, Services, IT, and Specialty sectors..

As a trusted training and placement partner, we have successfully trained over 45,000 students through our franchise network under various Government and Private Affiliated programs. Our extensive affiliations span across multiple states in India.

At Dwaith, we take pride in understanding our clients' unique business needs and connecting them with the most suitable candidates. With our deep industry exposure and commitment to excellence, we strive to be a reliable partner in talent acquisition and skill development.

We would be happy to discuss your workforce requirements and how we can assist you in achieving your business goals.

Please find the attached PPT desk for Dwaith profile and do the needful.



Regards,

Dharmendra M,
Dwaith Infotech,
#304,Riviera Complex,
Dwarakapuri Colony,
Hyderabad-500082,
Mobile: 8886788789"""

    return subject, body

# -----------------------------------------
# Main Execution Logic
# -----------------------------------------
def main():
    print(f"--- Starting Email Generation using Ollama ({MODEL_NAME}) ---")
    
    # 1. Create directories if they don't exist
    for directory in [OUTPUT_DIR, SENT_DIR]:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"Created folder: {directory}")

    # 2. Load candidates
    candidates = load_candidates()
    if not candidates:
        print("No candidates found to process.")
        return

    print(f"Loaded {len(candidates)} candidates.")

    # 3. Process each candidate
    for person in candidates:
        name = person['name']
        email = person['email']
        
        # Define the filename (include full email to prevent collisions)
        # Using name + sanitized email to keep it unique
        safe_email = "".join(x for x in email if x.isalnum())
        safe_name = "".join(x for x in name if x.isalnum())
        filename = os.path.join(OUTPUT_DIR, f"email_{safe_name}_{safe_email}.txt")

        # Skip if file already exists in either folder
        sent_filename = os.path.join(SENT_DIR, f"email_{safe_name}_{safe_email}.txt")
        if os.path.exists(filename) or os.path.exists(sent_filename):
            print(f"  [SKIPPED] Email for {name} already exists or was already sent.")
            continue
            
        # 107 Generate the email content
        subject, email_body = generate_email_text(name)
        
        # 4. Save to file
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"To: {email}\n")
            f.write(f"Subject: {subject}\n")
            f.write("-" * 30 + "\n\n")
            f.write(email_body)
            
        print(f"  [OK] Saved to {filename}")

        # 5. Send the email immediately with retries
        print(f"  --> Sending email to {email}...")
        max_retries = 3
        sent_success = False
        
        for attempt in range(max_retries):
            try:
                if send_mail(email, email_body, subject=subject):
                    # Move to sent folder on success
                    os.rename(filename, sent_filename)
                    print(f"  [SENT] Successfully sent and moved to {SENT_DIR}")
                    sent_success = True
                    break
            except Exception as e:
                wait_time = (attempt + 1) * 5
                print(f"  [RETRY {attempt+1}/{max_retries}] Failed to send to {email}: {e}")
                if attempt < max_retries - 1:
                    print(f"      Waiting {wait_time}s before next attempt...")
                    time.sleep(wait_time)
        
        if not sent_success:
            print(f"  [ERROR] Failed to send email to {email} after {max_retries} attempts. File remains in {OUTPUT_DIR}.")

    print("\n--- All set! Check the 'generated_emails' folder. ---")

if __name__ == "__main__":
    main()
