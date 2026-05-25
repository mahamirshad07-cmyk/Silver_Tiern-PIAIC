# Skill: Calendar Check

Fetch today's Google Calendar events, calculate available focus blocks, and write a schedule file that other skills can reference when planning the day.

## Steps

1. **Check calendar availability:**
   - Use Google Calendar MCP tools if available and authenticated.
   - If not available, write a placeholder file and note the gap — do not fail.

2. **Fetch today's events:**
   - Query for all events on today's date.
   - Extract for each event: title, start time, end time, attendees.

3. **Calculate focus blocks:**
   - List all gaps between events that are 30 minutes or longer.
   - Mark blocks 90 minutes or longer as "Deep Work" opportunities.
   - Flag any back-to-back meetings with no gap.

4. **Write the schedule file** to `AI_Employee_Vault/Today_Schedule.md` (overwrite each run):

   If calendar is available:
   ```markdown
   # Today's Schedule — <DATE>

   ## Calendar Events
   | Time | Event | Duration | Attendees |
   |---|---|---|---|
   | HH:MM–HH:MM | <title> | Xh Xm | <names> |

   ## Focus Blocks
   | Window | Duration | Type |
   |---|---|---|
   | HH:MM–HH:MM | Xh Xm | Deep Work / Buffer |

   ## Alerts
   - <back-to-back meetings, conflicts, or overlong days>

   ## Scheduling Guidance
   Best time for P1 tasks: <window>
   Avoid interruptions during: <deep work block>

   ---
   *Synced from Google Calendar — <ISO timestamp>*
   ```

   If calendar is unavailable:
   ```markdown
   # Today's Schedule — <DATE>

   Calendar sync unavailable — Google Calendar MCP not authenticated.
   To enable: complete Google Calendar OAuth setup and re-run /calendar-check.

   All time blocks assumed available for AI Employee tasks.
   ```

5. **Update Dashboard.md:**
   - Add line: `Calendar: X events today, next: <next event title> at HH:MM`
   - Or: `Calendar: not synced`

6. **Log** to today's `AI_Employee_Vault/Logs/<date>.json`.

## Notes
- This skill is called automatically as part of `/daily-briefing`.
- `Today_Schedule.md` is overwritten each run — always reflects the current day.
- Other skills should read `Today_Schedule.md` before scheduling long tasks.
