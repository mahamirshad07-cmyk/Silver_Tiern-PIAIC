"""
send_email.py — Send an approved email reply via Gmail API.

Called by the orchestrator when a REPLY_*.md file lands in /Approved.

Usage:
    python helpers/send_email.py <path_to_approved_reply.md>

The approval file must have frontmatter fields:
    to, subject, original_message_id

And a "## Proposed Reply" section whose body is the email text to send.
"""

import sys
import os
import re
import json
import base64
import logging
from pathlib import Path
from datetime import datetime
from email.mime.text import MIMEText

logger = logging.getLogger("SendEmail")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


def parse_approval_file(path: Path) -> dict:
    """Extract frontmatter metadata and reply body from an approval markdown file."""
    text = path.read_text(encoding="utf-8")

    # Parse YAML frontmatter
    meta = {}
    fm_match = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
    if fm_match:
        for line in fm_match.group(1).splitlines():
            if ": " in line:
                key, _, val = line.partition(": ")
                meta[key.strip()] = val.strip()

    # Extract reply body between "## Proposed Reply" and next "---"
    body_match = re.search(
        r"## Proposed Reply\n+.*?\n---\n(.*?)\n---",
        text,
        re.DOTALL,
    )
    body = body_match.group(1).strip() if body_match else ""

    return {
        "to": meta.get("to", ""),
        "subject": meta.get("subject", ""),
        "original_message_id": meta.get("original_message_id", ""),
        "body": body,
    }


def build_gmail_service(credentials_path: str, token_path: str):
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build

    SCOPES = [
        "https://www.googleapis.com/auth/gmail.readonly",
        "https://www.googleapis.com/auth/gmail.send",
    ]

    creds = None
    token = Path(token_path)
    if token.exists():
        creds = Credentials.from_authorized_user_file(str(token), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            token.write_text(creds.to_json(), encoding="utf-8")
        else:
            raise RuntimeError(
                "No valid Gmail token. Run: python watchers/gmail_watcher.py --auth"
            )
    return build("gmail", "v1", credentials=creds)


def send_reply(service, to: str, subject: str, body: str, thread_id: str = None) -> str:
    msg = MIMEText(body)
    msg["to"] = to
    msg["subject"] = subject
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    payload = {"raw": raw}
    if thread_id:
        payload["threadId"] = thread_id
    sent = service.users().messages().send(userId="me", body=payload).execute()
    return sent["id"]


def log_action(vault_path: Path, details: dict):
    log_file = vault_path / "Logs" / f"{datetime.now().strftime('%Y-%m-%d')}.json"
    entry = {"timestamp": datetime.now().isoformat(), "actor": "send_email", **details}
    logs = []
    if log_file.exists():
        try:
            logs = json.loads(log_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    logs.append(entry)
    log_file.write_text(json.dumps(logs, indent=2), encoding="utf-8")


def main():
    if len(sys.argv) < 2:
        print("Usage: python helpers/send_email.py <path_to_reply.md>")
        sys.exit(1)

    from dotenv import load_dotenv
    load_dotenv()

    approval_file = Path(sys.argv[1])
    if not approval_file.exists():
        logger.error(f"File not found: {approval_file}")
        sys.exit(1)

    vault_path = Path(os.getenv("VAULT_PATH", Path(__file__).parent.parent / "AI_Employee_Vault"))
    credentials_path = os.getenv("GMAIL_CREDENTIALS_PATH", "credentials.json")
    token_path = os.getenv("GMAIL_TOKEN_PATH", "token.json")
    dry_run = os.getenv("DRY_RUN", "true").lower() == "true"

    data = parse_approval_file(approval_file)

    if not data["to"] or not data["body"]:
        logger.error(f"Missing 'to' or reply body in {approval_file.name}")
        sys.exit(1)

    if dry_run:
        logger.info(f"[DRY RUN] Would send email to: {data['to']} | Subject: {data['subject']}")
        logger.info(f"[DRY RUN] Body preview: {data['body'][:120]}...")
    else:
        service = build_gmail_service(credentials_path, token_path)
        sent_id = send_reply(
            service,
            to=data["to"],
            subject=data["subject"],
            body=data["body"],
        )
        logger.info(f"Email sent — Gmail message ID: {sent_id}")
        log_action(vault_path, {
            "action_type": "email_sent",
            "to": data["to"],
            "subject": data["subject"],
            "sent_message_id": sent_id,
            "approval_file": approval_file.name,
        })

    # Move approval file to Done
    done_path = vault_path / "Done" / approval_file.name
    approval_file.rename(done_path)
    logger.info(f"Moved {approval_file.name} → /Done")


if __name__ == "__main__":
    main()
