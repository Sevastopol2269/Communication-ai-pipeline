import sys
from pathlib import Path
import base64
import os

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ingest.gmail_auth import get_gmail_service


OUTPUT_PATH = r"C:\NEW_MA_Project\ma_pipeline_ai_\data\raw\mail_content.txt"

ALLOWED_SENDERS = []

SUBJECT_KEYWORD = None  # e.g. "Acquisition" or None


def build_query():
    if not ALLOWED_SENDERS and not SUBJECT_KEYWORD:
        raise ValueError("Configure ALLOWED_SENDERS or SUBJECT_KEYWORD before querying Gmail.")

    query_parts = ["is:unread OR newer_than:1d"]

    if ALLOWED_SENDERS:
        sender_query = " OR ".join([f"from:{s}" for s in ALLOWED_SENDERS])
        query_parts.append(f"({sender_query})")

    if SUBJECT_KEYWORD:
        query_parts.append(f'subject:"{SUBJECT_KEYWORD}"')

    return " ".join(query_parts)


def extract_headers(payload):
    headers = payload.get("headers", [])
    header_map = {}

    for h in headers:
        header_map[h.get("name")] = h.get("value")

    return {
        "From": header_map.get("From", ""),
        "To": header_map.get("To", ""),
        "Subject": header_map.get("Subject", ""),
        "Date": header_map.get("Date", ""),
        "Message-ID": header_map.get("Message-ID", "")
    }


def decode_body(data):
    return base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")


def get_latest_unread_email(service):
    query = build_query()

    response = service.users().messages().list(
        userId="me",
        q=query,
        maxResults=1
    ).execute()

    messages = response.get("messages", [])
    if not messages:
        print("No matching unread emails found")
        return None, None, None

    msg_id = messages[0]["id"]

    msg = service.users().messages().get(
        userId="me",
        id=msg_id,
        format="full"
    ).execute()

    payload = msg.get("payload", {})
    parts = payload.get("parts", [])

    headers = extract_headers(payload)
    body_text = ""

    if parts:
        for part in parts:
            if part.get("mimeType") == "text/plain":
                body = part.get("body", {}).get("data")
                if body:
                    body_text = decode_body(body)
                    break
    else:
        body = payload.get("body", {}).get("data")
        if body:
            body_text = decode_body(body)

    if not body_text:
        print(" Email body not found")
        return headers, None, msg_id

    return headers, body_text, msg_id


def main():
    os.makedirs("data/raw", exist_ok=True)

    service = get_gmail_service()

    headers, body, msg_id = get_latest_unread_email(service)

    if not body:
        return

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write(f"From: {headers['From']}\n")
        f.write(f"To: {headers['To']}\n")
        f.write(f"Subject: {headers['Subject']}\n")
        f.write(f"Date: {headers['Date']}\n")
        f.write(f"Message-ID: {headers['Message-ID']}\n\n")
        f.write("-" * 50 + "\n\n")
        f.write(body)

    print(" Email saved to:", OUTPUT_PATH)
    print(" Gmail message ID:", msg_id)

    service.users().messages().modify(
        userId="me",
        id=msg_id,
        body={"removeLabelIds": ["UNREAD"]}
    ).execute()

    print("Email marked as read")


if __name__ == "__main__":
    main()