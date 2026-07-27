# discovery/

Output from the `job-discover` skill. One file per run, plus the agent's memory of what it has already shown you.

## Files

- `YYYY-MM-DD.md` — the daily ranked table and detailed notes
- `_tracker.csv` — one row per surfaced role. The zero-setup pipeline tracker: open it in Excel, Numbers, or Sheets, edit the `status` column, or import it into Notion or Airtable. The agent appends and never rewrites your edits.
- `_seen.json` — dedup memory, plus a record of what was surfaced when (used for the weekly cap)
- `_backlog.json` — roles that scored well but didn't fit the day's cap. They compete again on the next run instead of disappearing.
- `_failures.log` — sources that failed to crawl, so you can clean up `target_companies.md`

## Reading the scores

Every role carries three numbers and a label.

- **Fit** — could you do it, and does your resume show it?
- **Target** — do you want it, independent of whether you'd get it?
- **Overall** — the weighted blend plus your warm-intro boost. This is what decides the ranking.

The gap between Fit and Target is the useful part:

| Label | Meaning | What to do |
|---|---|---|
| **Core** | High fit, high want | Apply. This is the list. |
| **Stretch** | You want it, paper is thin | Use the intro path, or don't bother applying cold. |
| **Safety** | You'd likely get it, want is lower | Decide if you want it before spending a day on it. |

If every role is a Safety, your criteria are too conservative. If every role is a Stretch, either the criteria are unrealistic or your resume is underselling you.

## How to act on a daily file

1. Open the day's file. The ranked table is sorted by Overall.
2. The top three to five are your priority. Everything below is context.
3. For roles marked auto-tailored, open the docs under `Company/{Company}/{Role}/`, read them properly, edit anything that isn't true or doesn't sound like you, then send.
4. For high scores at companies you don't know, spend five minutes on their site before deciding.
5. Act on the intro paths the same day. A warm intro is worth more than a tailored resume.

## Volume

The agent ranks everything it finds but surfaces only your `daily_max` and `weekly_max` from `profile/target_criteria.md`. Anything held back goes to `_backlog.json` and competes again on the next run, and every daily file states how many were held and why.

If you're seeing too many roles to act on, lower those numbers. Most people set them high, then stop reading the file entirely — five roles you work through beats fifty you skim.

## Resetting

To make the agent re-surface everything it has already shown you:

```bash
echo '{"seen": [], "surfaced": []}' > discovery/_seen.json
echo '{"backlog": []}' > discovery/_backlog.json
```
