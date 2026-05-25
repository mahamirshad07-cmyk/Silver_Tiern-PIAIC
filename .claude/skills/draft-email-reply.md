# Skill: Draft Email Reply

Read EMAIL_*.md action files from /Needs_Action, reason about each email, draft a professional reply, and move it to /Pending_Approval for human review before any send.

## Steps

1. **Load rules:**
   - Read `AI_Employee_Vault/Company_Handbook.md` for tone and communication boundaries.
   - Read `AI_Employee_Vault/Business_Goals.md` for business context.

2. **Find email action files:**
   - List all `EMAIL_*.md` files in `AI_Employee_Vault/Needs_Action/`.
   - Skip any with `status: in_progress`, `status: replied`, or `status: approved`.

3. **For each email file — write a Plan.md first:**

   Create `AI_Employee_Vault/Plans/PLAN_reply_<message_id>_<date>.md` with this structure:

   ```markdown
   # Plan: Reply to <subject>

   ## Understanding
   - Who sent it: <sender>
   - What they want: <one sentence>
   - Priority: <priority>
   - Sensitive flag: <yes/no>

   ## Decision
   - Should I reply? <yes/no/escalate>
   - Tone to use: <formal/friendly/neutral>
   - Key points to address: <list>
   - Any action needed beyond replying? <describe>

   ## Steps
   - [ ] Draft reply
   - [ ] Check against Company_Handbook
   - [ ] Write to /Pending_Approval
   - [ ] Update source file status
   ```

4. **Draft the reply** based on the plan:
   - Professional, concise, on-brand per Company_Handbook.md.
   - Address all points the sender raised.
   - If the email is sensitive, keep the reply factual and conservative.

5. **Write the approval file** to `AI_Employee_Vault/Pending_Approval/REPLY_<message_id>_<timestamp>.md`:

   ```markdown
   ---
   type: email_reply
   action: send_email
   original_message_id: <id>
   to: <sender_email>
   subject: Re: <original_subject>
   status: pending_approval
   created: <ISO_timestamp>
   priority: <priority>
   sensitive: <true/false>
   ---

   ## Proposed Reply

   **To:** <sender>
   **Subject:** Re: <original subject>

   ---

   <draft reply body — professional, complete email text>

   ---

   ## Reasoning

   <2-3 sentences explaining why this reply was drafted this way>

   ## Instructions for Human Reviewer
   - **Approve:** leave the file here — orchestrator will send it via Gmail API.
   - **Edit:** modify the reply body above, then save.
   - **Reject:** move this file to /Rejected.
   ```

   Add a prominent `⚠️ SENSITIVE` warning at the top if `sensitive: true`.

6. **Update the source email file** in /Needs_Action:
   - Change `status: pending` → `status: in_progress`.
   - Add `draft_file: REPLY_<message_id>_<timestamp>.md`.

7. **Check off plan steps** in the PLAN_reply file — mark all done.

8. **Update Dashboard.md:**
   - Increment "Emails Drafted" counter.
   - Add a Recent Activity line: `Drafted reply to: <subject>`.

9. **Log** each drafted reply to today's `AI_Employee_Vault/Logs/<date>.json`.

## Rules
- Never send directly — ALL email replies go through /Pending_Approval first.
- If the email is too ambiguous to reply to, create a `CLARIFY_<id>.md` in /Needs_Action with a specific question for the human.
- If no EMAIL_*.md files are present, report "No emails to draft — queue is clear."
