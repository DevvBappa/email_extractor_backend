import os
import email
import imaplib
from email.header import decode_header

from dotenv import load_dotenv


class EmailClient:
    def __init__(self, imap_server="imap.gmail.com"):
        load_dotenv()
        self.email_address = os.getenv("EMAIL")
        self.app_password = os.getenv("APP_PASSWORD")
        self.imap_server = imap_server
        self.imap = None

    def connect(self):
        self.imap = imaplib.IMAP4_SSL(self.imap_server)
        self.imap.login(self.email_address, self.app_password)

    def disconnect(self):
        if self.imap:
            self.imap.logout()
            self.imap = None

    def _decode_subject(self, raw_subject):
        subject, encoding = decode_header(raw_subject)[0]
        if isinstance(subject, bytes):
            subject = subject.decode(encoding or "utf-8")
        return subject

    def _extract_body(self, msg):
        body = ""
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    body = part.get_payload(decode=True).decode(errors="ignore")
                    break
        else:
            body = msg.get_payload(decode=True).decode(errors="ignore")
        return body

    def fetch_emails(self, mailbox="inbox", criteria="ALL"):
        self.imap.select(mailbox)
        status, messages = self.imap.search(None, criteria)
        email_ids = messages[0].split()

        print("Total emails:", len(email_ids))
        print("=" * 60)

        emails_dic = {}
        for eid in email_ids:
            res, msg_data = self.imap.fetch(eid, "(RFC822)")
            raw_email = msg_data[0][1]
            msg = email.message_from_bytes(raw_email)

            subject = self._decode_subject(msg["Subject"])
            body = self._extract_body(msg)

            emails_dic[eid] = {
                "metadata": {
                    "from": msg.get("From"),
                    "subject": subject,
                    "date": msg.get("Date"),
                },
                "content": {"body": body},
            }

        return emails_dic

    def get_subscriptions(self):

        mail = imaplib.IMAP4_SSL(self.imap_server)
        mail.login(self.email_address, self.app_password)
        mail.select("INBOX")

        _, data = mail.search(None, "HEADER", "List-Unsubscribe", '""')

        senders = set()

        for num in data[0].split():
            _, msg_data = mail.fetch(num, "(RFC822.HEADER)")
            msg = email.message_from_bytes(msg_data[0][1])
            senders.add(msg.get("From"))

        mail.logout()
        return list(senders)


if __name__ == "__main__":
    client = EmailClient()
    client.connect()
    emails = client.fetch_emails()
    subscriptions = client.get_subscriptions()
    print("Fetched subscription:", subscriptions)
    client.disconnect()
