"""
Orchestrator — coordinates all watchers and the Claude Code processing loop.

Responsibilities:
- Launch and supervise watcher processes (filesystem + optional Gmail)
- Watch /Approved folder and trigger Claude actions
- Schedule periodic tasks (daily briefing, triage, weekly review)
- Handle email send approvals via helpers/send_email.py
- Handle LinkedIn post approvals

Usage:
    python orchestrator.py
    python orchestrator.py --gmail     # also launch Gmail watcher

    # Dry run (no external actions, just logs):
    DRY_RUN=true python orchestrator.py

Requires:
    pip install watchdog python-dotenv schedule
"""

import os
import sys
import json
import time
import logging
import subprocess
import threading
from pathlib import Path
from datetime import datetime

import schedule
from dotenv import load_dotenv
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

load_dotenv()

VAULT_PATH = Path(os.getenv("VAULT_PATH", Path(__file__).parent / "AI_Employee_Vault"))
DRY_RUN = os.getenv("DRY_RUN", "true").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(VAULT_PATH / "Logs" / "orchestrator.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("Orchestrator")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def log_action(action_type: str, details: dict):
    log_file = VAULT_PATH / "Logs" / f"{datetime.now().strftime('%Y-%m-%d')}.json"
    entry = {
        "timestamp": datetime.now().isoformat(),
        "action_type": action_type,
        "actor": "orchestrator",
        "dry_run": DRY_RUN,
        **details,
    }
    logs = []
    if log_file.exists():
        try:
            logs = json.loads(log_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    logs.append(entry)
    log_file.write_text(json.dumps(logs, indent=2), encoding="utf-8")


def run_claude_skill(skill_name: str):
    """Invoke a Claude Code agent skill via CLI."""
    if DRY_RUN:
        logger.info(f"[DRY RUN] Would invoke skill: /{skill_name}")
        return
    logger.info(f"Invoking Claude skill: /{skill_name}")
    result = subprocess.run(
        ["claude", f"/{skill_name}"],
        cwd=str(VAULT_PATH.parent),
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        logger.error(f"Skill {skill_name} failed: {result.stderr}")
    else:
        logger.info(f"Skill {skill_name} completed.")
    log_action("skill_invoked", {"skill": skill_name, "exit_code": result.returncode})


def run_helper(script: str, *args: str):
    """Run a Python helper script with optional arguments."""
    helper_script = Path(__file__).parent / "helpers" / script
    if not helper_script.exists():
        logger.error(f"Helper not found: {helper_script}")
        return
    if DRY_RUN:
        logger.info(f"[DRY RUN] Would run: python helpers/{script} {' '.join(args)}")
        return
    result = subprocess.run(
        [sys.executable, str(helper_script), *args],
        cwd=str(Path(__file__).parent),
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        logger.error(f"Helper {script} failed: {result.stderr}")
    else:
        logger.info(f"Helper {script} completed: {result.stdout.strip()}")


# ---------------------------------------------------------------------------
# Approved folder watcher
# ---------------------------------------------------------------------------

class ApprovedFolderHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return
        path = Path(event.src_path)
        if path.suffix == ".md":
            logger.info(f"Approval detected: {path.name}")
            self._handle_approval(path)

    def _handle_approval(self, approval_file: Path):
        try:
            content = approval_file.read_text(encoding="utf-8")
        except Exception as e:
            logger.error(f"Could not read {approval_file.name}: {e}")
            return

        action = self._extract_frontmatter_field(content, "action")

        if action == "send_email":
            logger.info(f"Email approval — sending via Gmail API: {approval_file.name}")
            run_helper("send_email.py", str(approval_file))

        elif action == "post_linkedin":
            logger.info(
                f"LinkedIn post approved: {approval_file.name} — "
                "post manually and then this file will be archived."
            )
            # LinkedIn has no headless API available — human posts manually.
            # We just log and move the file to Done.
            done_path = VAULT_PATH / "Done" / approval_file.name
            if not DRY_RUN:
                approval_file.rename(done_path)
                logger.info(f"Moved {approval_file.name} → /Done")
            else:
                logger.info(f"[DRY RUN] Would move {approval_file.name} → /Done")
            log_action("linkedin_approved", {"file": approval_file.name})

        elif action == "payment":
            logger.warning(
                f"Payment action in {approval_file.name} — requires human execution, never auto-processed."
            )

        else:
            logger.info(f"Generic approval for {approval_file.name} — moving to /Done.")
            done_path = VAULT_PATH / "Done" / approval_file.name
            if not DRY_RUN:
                approval_file.rename(done_path)
            log_action("approval_processed", {"file": approval_file.name, "action": action})

    @staticmethod
    def _extract_frontmatter_field(content: str, field: str) -> str:
        import re
        match = re.search(rf"^{field}:\s*(.+)$", content, re.MULTILINE)
        return match.group(1).strip() if match else ""


# ---------------------------------------------------------------------------
# Scheduled tasks
# ---------------------------------------------------------------------------

def scheduled_triage():
    logger.info("Running scheduled triage...")
    run_claude_skill("triage-needs-action")


def scheduled_process_inbox():
    logger.info("Running scheduled inbox processing...")
    run_claude_skill("process-inbox")


def scheduled_daily_briefing():
    logger.info("Running daily briefing generation...")
    run_claude_skill("calendar-check")
    run_claude_skill("daily-briefing")


def scheduled_weekly_review():
    logger.info("Running weekly review generation...")
    run_claude_skill("weekly-review")


def scheduled_linkedin_draft():
    logger.info("Running LinkedIn draft generation...")
    run_claude_skill("post-linkedin")


# ---------------------------------------------------------------------------
# Watcher process launchers
# ---------------------------------------------------------------------------

def launch_filesystem_watcher():
    logger.info("Launching filesystem watcher...")
    watcher_script = Path(__file__).parent / "watchers" / "filesystem_watcher.py"
    if not watcher_script.exists():
        logger.error("filesystem_watcher.py not found.")
        return None

    env = os.environ.copy()
    env["VAULT_PATH"] = str(VAULT_PATH)

    proc = subprocess.Popen(
        [sys.executable, str(watcher_script)],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )

    def stream_output():
        for line in proc.stdout:
            logger.info(f"[FileWatcher] {line.rstrip()}")

    threading.Thread(target=stream_output, daemon=True).start()
    logger.info(f"Filesystem watcher started (PID {proc.pid})")
    return proc


def launch_gmail_watcher():
    logger.info("Launching Gmail watcher...")
    watcher_script = Path(__file__).parent / "watchers" / "gmail_watcher.py"
    if not watcher_script.exists():
        logger.error("gmail_watcher.py not found.")
        return None

    credentials = os.getenv("GMAIL_CREDENTIALS_PATH", "credentials.json")
    token = os.getenv("GMAIL_TOKEN_PATH", "token.json")

    if not Path(credentials).exists():
        logger.warning(
            f"Gmail credentials not found at {credentials}. "
            "Gmail watcher not started. See README for setup instructions."
        )
        return None

    if not Path(token).exists():
        logger.warning(
            f"Gmail token not found at {token}. "
            "Run: python watchers/gmail_watcher.py --auth"
        )
        return None

    env = os.environ.copy()
    env["VAULT_PATH"] = str(VAULT_PATH)

    proc = subprocess.Popen(
        [sys.executable, str(watcher_script)],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )

    def stream_output():
        for line in proc.stdout:
            logger.info(f"[GmailWatcher] {line.rstrip()}")

    threading.Thread(target=stream_output, daemon=True).start()
    logger.info(f"Gmail watcher started (PID {proc.pid})")
    return proc


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    import argparse
    parser = argparse.ArgumentParser(description="AI Employee Orchestrator")
    parser.add_argument("--gmail", action="store_true", help="Also launch the Gmail watcher")
    args = parser.parse_args()

    logger.info("=" * 60)
    logger.info("AI Employee Orchestrator starting — Silver Tier")
    logger.info(f"Vault: {VAULT_PATH}")
    logger.info(f"Dry Run: {DRY_RUN}")
    logger.info("=" * 60)

    if DRY_RUN:
        logger.warning("DRY_RUN=true — no external actions will be taken.")

    # Ensure all required directories exist
    for folder in ["Logs", "Approved", "LinkedIn_Drafts", "Reports", "Briefings", "Email_Drafts"]:
        (VAULT_PATH / folder).mkdir(parents=True, exist_ok=True)

    # Launch filesystem watcher
    fs_proc = launch_filesystem_watcher()

    # Optionally launch Gmail watcher
    gmail_proc = None
    if args.gmail:
        gmail_proc = launch_gmail_watcher()

    # Watch /Approved folder for human approvals
    approved_dir = VAULT_PATH / "Approved"
    observer = Observer()
    observer.schedule(ApprovedFolderHandler(), str(approved_dir), recursive=False)
    observer.start()
    logger.info(f"Watching /Approved: {approved_dir}")

    # Schedule recurring tasks
    schedule.every(15).minutes.do(scheduled_triage)
    schedule.every(30).minutes.do(scheduled_process_inbox)
    schedule.every().day.at("08:00").do(scheduled_daily_briefing)
    schedule.every().friday.at("17:00").do(scheduled_weekly_review)
    schedule.every().wednesday.at("10:00").do(scheduled_linkedin_draft)

    logger.info(
        "Scheduler active: triage every 15m | process every 30m | "
        "briefing 08:00 daily | weekly review Fri 17:00 | LinkedIn draft Wed 10:00"
    )

    # Run initial triage immediately on startup
    scheduled_triage()

    try:
        while True:
            schedule.run_pending()
            time.sleep(30)
    except KeyboardInterrupt:
        logger.info("Shutting down orchestrator...")
        observer.stop()
        if fs_proc:
            fs_proc.terminate()
        if gmail_proc:
            gmail_proc.terminate()
    observer.join()


if __name__ == "__main__":
    main()
