import os
import json
from dotenv import load_dotenv
from ollama import Client
from access_email import emails_dic

load_dotenv()

client = Client(
    host="https://ollama.com",
    headers={"Authorization": "Bearer " + os.environ.get("OPEN_API_KEY")},
)

# Build a combined representation of all emails for the model
all_emails = []
for eid, email_data in emails_dic.items():
    all_emails.append(
        {
            "email_id": eid.decode() if isinstance(eid, bytes) else str(eid),
            "from": email_data["metadata"]["from"],
            "subject": email_data["metadata"]["subject"],
            "date": email_data["metadata"]["date"],
            "body": email_data["content"]["body"],
        }
    )

emails_payload = json.dumps(all_emails, indent=2, default=str)

messages = [
    {
        "role": "system",
        "content": (
            "You are a helpful assistant that extracts structured data from emails. "
            "You will be given a list of emails, each with metadata (from, subject, date) and body content. "
            "For EACH email, return a JSON object containing:\n"
            "- email_id\n"
            "- from\n"
            "- subject\n"
            "- date\n"
            "- names: list of person/company names mentioned\n"
            "- phone_numbers: list of phone numbers found\n"
            "- email_addresses: list of email addresses found\n"
            "- dates_mentioned: list of any dates or deadlines mentioned in the body\n"
            "- amounts: list of monetary amounts\n"
            "- invoice_ids: list of invoice or reference IDs\n"
            "- action_items: list of actions requested or required\n"
            "- summary: a short 2-3 sentence summary of what the email is about\n\n"
            "Return the result as a JSON array with one object per email. "
            "If a field has no relevant data, use an empty list []."
        ),
    },
    {
        "role": "user",
        "content": f"Here are the emails to analyze:\n\n{emails_payload}",
    },
]

print(f"📧 Analyzing {len(all_emails)} email(s)...\n")
print("=" * 60)

for part in client.chat("gpt-oss:20b", messages=messages, stream=True):
    print(part["message"]["content"], end="", flush=True)

print("\n" + "=" * 60)
print("✅ Analysis complete.")
