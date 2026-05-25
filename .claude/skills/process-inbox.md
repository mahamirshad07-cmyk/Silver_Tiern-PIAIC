# Skill: Process Inbox

Process all pending items in /Needs_Action. For each item, reason explicitly via a Plan.md before acting, then execute the plan step by step.

## Steps

1. **Load rules and context:**
   - Read `AI_Employee_Vault/Company_Handbook.md` — permission boundaries, tone, priority rules.
   - Read `AI_Employee_Vault/Business_Goals.md` — active projects and KPIs.
   - Read `AI_Employee_Vault/Today_Schedule.md` if it exists — respect busy blocks.

2. **List all pending items:**
   - Find every `.md` file in `AI_Employee_Vault/Needs_Action/` with `status: pending`.
   - Sort by priority: P1 first, then P2, P3, P4. Within same priority, oldest first.

3. **For each pending item — Plan before acting:**

   **3a. Write a Plan.md** to `AI_Employee_Vault/Plans/PLAN_<item_name>_<date>.md`:

   ```markdown
   # Plan: <item name>

   ## Understanding
   - Type: <email / file / task / alert>
   - From: <source>
   - Priority: <P1/P2/P3/P4>
   - Sensitive: <yes/no>
   - Core ask: <one sentence — what does this need?>

   ## Decision
   - Requires human approval? <yes/no — why>
   - Can I act autonomously? <yes/no — why>
   - External action needed? <describe or none>

   ## Execution Steps
   - [ ] <step 1>
   - [ ] <step 2>
   - [ ] <step 3>
   ```

   **3b. Execute each step**, checking off as you go.

   **3c. Based on the decision:**
   - `requires_approval: true` → copy to `/Pending_Approval/` with a note on what needs approval. Do NOT take external action.
   - Simple informational item → summarize, mark done, move to `/Done/`.
   - Email item → run `/draft-email-reply` logic (draft a reply, move to `/Pending_Approval/`).
   - Multi-step work → complete the Plan.md steps, update status, move to `/Done/` when plan is finished.

   **3d. Update the item's frontmatter:**
   - Change `status: pending` → `status: processed`.
   - Add `plan_file: PLAN_<item_name>_<date>.md`.

4. **Move completed items to /Done** — once processed and all plan steps checked off.

5. **Update Dashboard.md:**
   - Increment "Tasks Processed" counter.
   - Update "Pending in /Needs_Action" count.
   - Add a Recent Activity line per item: `[HH:MM] Processed <item> — <one-line outcome>`.

6. **Log the session** — append to `/Logs/<today>.json`:
   ```json
   {
     "timestamp": "<ISO>",
     "action_type": "process_inbox",
     "items_processed": X,
     "items_moved_to_approval": X,
     "items_moved_to_done": X
   }
   ```

## Rules
- Always write the Plan.md before acting — no unplanned actions.
- Never send emails, make payments, or post to social media directly — those require MCP + /Pending_Approval (Silver tier flow).
- Never delete files.
- If an item is ambiguous, leave it in /Needs_Action and add a "Clarification Needed" entry to Dashboard.md with a specific question.
- Respect priority order: P1 always before P2.
- If Today_Schedule.md shows a meeting in the next 15 minutes, finish the current item and pause — note in Dashboard.md.
