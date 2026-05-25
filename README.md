# Personal AI Employee — Silver Tier

> **Hackathon:** Personal AI Employee Hackathon 0: Building Autonomous FTEs in 2026
> **Tier:** Silver (Connected Intelligence)
> **Author:** Roy Yosef

A local-first autonomous AI Employee built with Claude Code and Obsidian. It monitors your inbox and Gmail, triages incoming files by priority, drafts email replies for approval, creates LinkedIn posts, generates daily and weekly reports — all without manual intervention.

---

## What's New in Silver Tier

| Feature | Description |
|---|---|
| Gmail Watcher | Reads unread/important emails → creates action files in /Needs_Action |
| Email Draft + Approval | `/draft-email-reply` reasons via Plan.md, drafts replies, routes through /Pending_Approval |
| Gmail Send | Orchestrator calls `helpers/send_email.py` when a reply is approved |
| LinkedIn Drafting | `/post-linkedin` generates a post from recent wins → /LinkedIn_Drafts |
| Calendar Awareness | `/calendar-check` syncs today's schedule, feeds focus blocks to other skills |
| Weekly Review | `/weekly-review` generates KPI progress, wins, and next week's plan |
| Plan.md Reasoning Loop | Every action is preceded by an explicit Plan.md before execution |
| Richer Scheduling | Orchestrator now schedules weekly review (Fri 17:00) and LinkedIn drafts (Wed 10:00) |

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    EXTERNAL INPUTS                      │
│   Files /Inbox  │  Gmail (unread)  │  Google Calendar   │
└────┬────────────────────┬──────────────────┬────────────┘
     │                    │                  │
     ▼                    ▼                  ▼
┌─────────────────────────────────────────────────────────┐
│                  PERCEPTION LAYER                       │
│   filesystem_watcher.py     gmail_watcher.py            │
│   Detects files → /Needs_Action                         │
│   Detects emails → /Needs_Action                        │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│              OBSIDIAN VAULT (Local-First)                │
│  /Inbox  /Needs_Action  /Done  /Plans  /Logs            │
│  /Pending_Approval  /Approved  /Rejected                │
│  /LinkedIn_Drafts  /Reports  /Briefings  /Email_Drafts  │
│  Dashboard.md  Company_Handbook.md  Business_Goals.md   │
│  Today_Schedule.md                                      │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│                REASONING LAYER                          │
│   Claude Code + Agent Skills (Plan.md loop)             │
│   /process-inbox   /draft-email-reply                   │
│   /post-linkedin   /calendar-check                      │
│   /daily-briefing  /weekly-review                       │
│   /triage-needs-action                                  │
└────────────────────────┬────────────────────────────────┘
                         │ (after human approval)
                         ▼
┌─────────────────────────────────────────────────────────┐
│                 ACTION LAYER                            │
│   helpers/send_email.py — Gmail API send                │
│   LinkedIn post — human copies draft, posts manually    │
└─────────────────────────────────────────────────────────┘
```

---

## Tech Stack

| Component | Technology |
|---|---|
| Reasoning Engine | Claude Code |
| Knowledge Base / GUI | Obsidian (local Markdown) |
| File Watcher | Python 3.13 + watchdog |
| Email Integration | Gmail API (google-api-python-client) |
| Calendar Integration | Google Calendar MCP (claude.ai) |
| Orchestration | Python + schedule |
| Agent Skills | Claude Code `.claude/skills/` |

---

## Project Structure

```
E:\Hackathon\
├── AI_Employee_Vault\
│   ├── Dashboard.md
│   ├── Company_Handbook.md
│   ├── Business_Goals.md
│   ├── Today_Schedule.md          # Written by /calendar-check daily
│   ├── Inbox\
│   ├── Needs_Action\
│   ├── Done\
│   ├── Plans\                     # Plan.md reasoning files
│   ├── Logs\
│   ├── Pending_Approval\          # Email drafts and LinkedIn posts awaiting review
│   ├── Approved\                  # Human-approved → orchestrator acts
│   ├── Rejected\
│   ├── LinkedIn_Drafts\           # /post-linkedin output
│   ├── Reports\                   # /weekly-review output
│   ├── Briefings\                 # /daily-briefing output
│   └── Email_Drafts\             # Work-in-progress drafts
├── watchers\
│   ├── base_watcher.py
│   ├── filesystem_watcher.py      # Bronze tier (always on)
│   └── gmail_watcher.py           # Silver tier (requires credentials.json)
├── helpers\
│   └── send_email.py              # Sends approved email replies via Gmail API
├── .claude\
│   └── skills\
│       ├── process-inbox.md           # Plan.md reasoning loop
│       ├── triage-needs-action.md
│       ├── daily-briefing.md
│       ├── draft-email-reply.md       # NEW: email reply drafting
│       ├── post-linkedin.md           # NEW: LinkedIn post drafting
│       ├── weekly-review.md           # NEW: end-of-week KPI review
│       └── calendar-check.md          # NEW: Google Calendar sync
├── orchestrator.py
├── pyproject.toml
├── requirements.txt
├── setup.ps1
└── .env.example
```

---

## Setup

### Prerequisites
- Python 3.13+
- Claude Code (active subscription)
- Obsidian v1.10.6+
- Google Cloud project with Gmail API + Calendar API enabled (Silver tier)

### Install

```powershell
pip install -r requirements.txt
copy .env.example .env
```

### Configure `.env`

```env
VAULT_PATH=E:\Hackathon\AI_Employee_Vault
DRY_RUN=true

# Silver tier — Gmail integration
GMAIL_CREDENTIALS_PATH=credentials.json
GMAIL_TOKEN_PATH=token.json
```

### Gmail Setup (Silver Tier)

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Enable the **Gmail API** and **Google Calendar API**
3. Create OAuth 2.0 credentials → download as `credentials.json` into the project root
4. Authenticate once:
   ```powershell
   python watchers/gmail_watcher.py --auth
   ```
5. `token.json` is created — keep it local, never commit it.

---

## Usage

### Start Everything (Silver Tier)

```powershell
# Filesystem + Gmail watchers + all schedulers
python orchestrator.py --gmail

# Filesystem only (no Gmail)
python orchestrator.py
```

### Run Claude Code Skills

```powershell
cd E:\Hackathon
claude
```

Inside Claude Code:

```
/process-inbox          # Triage + plan + execute all pending items
/draft-email-reply      # Draft replies for all EMAIL_*.md in /Needs_Action
/post-linkedin          # Draft a LinkedIn post from recent wins
/calendar-check         # Sync today's Google Calendar schedule
/daily-briefing         # Morning CEO briefing (calls /calendar-check first)
/weekly-review          # End-of-week KPI + priorities report
/triage-needs-action    # Fast priority sort
```

### Email Reply Workflow

```
Gmail (unread)
    → gmail_watcher.py → EMAIL_*.md in /Needs_Action
    → /draft-email-reply → REPLY_*.md in /Pending_Approval
    → Human reviews → moves to /Approved
    → Orchestrator detects /Approved → calls helpers/send_email.py → sent
    → File archived to /Done
```

### LinkedIn Post Workflow

```
/post-linkedin → DRAFT_*.md in /LinkedIn_Drafts
    → Human reviews → edits if needed → moves to /Approved
    → Orchestrator logs approval → human copies text and posts manually
    → File archived to /Done
```

---

## Agent Skills

| Skill | When | What it does |
|---|---|---|
| `/process-inbox` | Every 30 min | Plans via Plan.md, executes, updates Dashboard |
| `/triage-needs-action` | Every 15 min | Classifies and sorts by priority |
| `/draft-email-reply` | On demand | Drafts replies for EMAIL_*.md items |
| `/calendar-check` | Daily 08:00 | Syncs Google Calendar → Today_Schedule.md |
| `/daily-briefing` | Daily 08:00 | Morning CEO briefing after calendar sync |
| `/post-linkedin` | Wed 10:00 | Drafts LinkedIn post from recent activity |
| `/weekly-review` | Fri 17:00 | KPI progress, wins, blockers, next week plan |

---

## Human-in-the-Loop

All external actions require human approval:

| Action | Approval Path |
|---|---|
| Email reply | Review `REPLY_*.md` in /Pending_Approval → move to /Approved |
| LinkedIn post | Review `DRAFT_*.md` in /LinkedIn_Drafts → move to /Approved |
| Payments | Always manual — never automated |

---

## Security

- No credentials committed to git (`credentials.json`, `token.json` in `.gitignore`)
- `DRY_RUN=true` by default — no external actions without opt-in
- All external actions require human approval via /Pending_Approval
- Full audit log in `/Logs/YYYY-MM-DD.json`

See [SECURITY.md](SECURITY.md) for full details.

---

## Tier Declaration

**Silver Tier — Connected Intelligence**

| Requirement | Status |
|---|---|
| All Bronze deliverables | ✅ |
| Gmail watcher (reads unread important emails) | ✅ gmail_watcher.py |
| Email reply drafting with Plan.md reasoning loop | ✅ /draft-email-reply |
| Gmail API send on approval | ✅ helpers/send_email.py |
| LinkedIn post drafting | ✅ /post-linkedin |
| Google Calendar awareness | ✅ /calendar-check |
| Weekly business review | ✅ /weekly-review |
| Plan.md reasoning before every action | ✅ updated /process-inbox |
| 7 total Agent Skills | ✅ |
