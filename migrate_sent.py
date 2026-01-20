import os

SENT_DIR = "sent"

def migrate():
    if not os.path.exists(SENT_DIR):
        return
        
    for filename in os.listdir(SENT_DIR):
        if not filename.endswith(".txt"):
            continue
            
        path = os.path.join(SENT_DIR, filename)
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
                lines = content.splitlines()
                if not lines or not lines[0].startswith("To:"):
                    continue
                email = lines[0].replace("To:", "").strip()
                
                # Try to find the name from the file content or filename
                # In our template, it's usually between "Dear " and ","
                name = "Candidate"
                if "Dear " in content:
                    name = content.split("Dear ")[1].split(",")[0].strip()
        except:
            continue
            
        safe_email = "".join(x for x in email if x.isalnum())
        safe_name = "".join(x for x in name if x.isalnum())
        
        new_filename = f"email_{safe_name}_{safe_email}.txt"
        new_path = os.path.join(SENT_DIR, new_filename)
        
        if path != new_path:
            print(f"Renaming {filename} -> {new_filename}")
            if os.path.exists(new_path):
                os.remove(path)
            else:
                os.rename(path, new_path)

if __name__ == "__main__":
    migrate()
