import os
import email
import imaplib
from email.header import decode_header

from dotenv import load_dotenv

load_dotenv()

EMAIL = os.getenv("EMAIL")
APP_PASSWORD = os.getenv("APP_PASSWORD")

imap = imaplib.IMAP4_SSL("imap.gmail.com")
imap.login(EMAIL, APP_PASSWORD)


imap.select("inbox")
status, messages = imap.search(None, "ALL")
email_ids = messages[0].split()

print("Total emails:", len(email_ids))
print("=" * 60)

emails_dic={} # Dictionary to store email details

for eid in email_ids:
    res, msg_data = imap.fetch(eid, "(RFC822)")
    raw_email = msg_data[0][1]
    msg = email.message_from_bytes(raw_email) #email dat is in bytes, so we need to convert it to email message object
    # Decode subject
    subject, encoding = decode_header(msg["Subject"])[0]
    if isinstance(subject, bytes):
        subject = subject.decode(encoding or "utf-8")    
    # Extract body
    body = ""

    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                body = part.get_payload(decode=True).decode(errors="ignore")
                break
    else:
        body = msg.get_payload(decode=True).decode(errors="ignore")
    
    emails_dic[eid] = {
        "metadata": {
            "from": msg.get("From"),
            "subject": subject,
            "date": msg.get("Date")
        },
        "content": {
            "body": body
        }
    }
for eid in emails_dic:
      print(f"{emails_dic[eid]['metadata']}")
      print(f"{emails_dic[eid]['content']}\n")
      
imap.logout()