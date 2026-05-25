# Skill: Post LinkedIn Draft

Review recent business activity and generate a polished LinkedIn post draft. Save it for human review — never post automatically.

## Steps

1. **Gather context:**
   - Read `AI_Employee_Vault/Business_Goals.md` — current KPIs, projects, milestones.
   - Read `AI_Employee_Vault/Dashboard.md` — recent activity summary.
   - List the 10 most recent files in `AI_Employee_Vault/Done/` — skim for notable completions.
   - List existing drafts in `AI_Employee_Vault/LinkedIn_Drafts/` — avoid duplicating topics from the past 7 days.

2. **Identify the best topic to post about** (rank by relevance):
   - Milestone hit (KPI achieved, project launched, deal closed)
   - Insight or lesson from recent work worth sharing publicly
   - Process improvement or productivity win
   - Industry observation tied to our work

   If nothing compelling happened this week, write a thought-leadership post based on Business_Goals.md.

3. **Write a Plan first** — `AI_Employee_Vault/Plans/PLAN_linkedin_<date>.md`:

   ```markdown
   # Plan: LinkedIn Post <date>

   ## Topic
   <what the post is about in one line>

   ## Why this topic
   <evidence from Done/ or Business_Goals.md>

   ## Angle
   <how to frame it — story, insight, data point, question>

   ## Steps
   - [ ] Draft post
   - [ ] Check tone vs Company_Handbook.md
   - [ ] Save to LinkedIn_Drafts/
   - [ ] Update Dashboard
   ```

4. **Draft the LinkedIn post:**
   - Length: 150–300 words.
   - Tone: professional, authentic, first-person (CEO/founder voice).
   - Structure: Hook line → 3–4 body paragraphs → Closing reflection or CTA.
   - Avoid: buzzwords, emoji spam, corporate jargon.
   - End with 3–5 relevant hashtags on the last line.

5. **Save the draft** to `AI_Employee_Vault/LinkedIn_Drafts/DRAFT_<YYYY-MM-DD>_<topic_slug>.md`:

   ```markdown
   ---
   type: linkedin_draft
   action: post_linkedin
   status: pending_approval
   created: <ISO_timestamp>
   topic: <topic_slug>
   ---

   ## Draft Post

   <complete post text — ready to copy-paste into LinkedIn>

   ---

   ## Why I wrote this

   <1–2 sentences: what triggered this — the win or insight behind it>

   ## Instructions
   - Approve to post: copy the text above and post to LinkedIn manually, then move this file to /Approved.
   - Edit: modify above and save — move to /Approved when ready.
   - Reject: move to /Rejected.
   ```

6. **Check off plan steps** in the PLAN_linkedin file.

7. **Update Dashboard.md:**
   - Add a Recent Activity line: `LinkedIn draft ready: <topic>`.

8. **Log** to today's `AI_Employee_Vault/Logs/<date>.json`.

## Rules
- Maximum one draft per day — skip if a draft was created today already.
- Never post autonomously — this skill only drafts.
- Voice must match Company_Handbook.md tone guidelines.
- If Business_Goals.md mentions anything confidential, do NOT include it in the public post.
