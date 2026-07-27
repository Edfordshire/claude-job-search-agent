<!-- template: unfilled -->
# Notion Sync — Config

> Optional. The zero-setup alternative is `discovery/_tracker.csv`, which the discovery skill maintains automatically and which imports into Notion, Airtable, or Sheets whenever you want.
>
> The `/job-discover` skill reads this file at the end of each run. If a `database_id` is set below, it pushes one row per posting into your Notion database. If the field is empty (or this file doesn't exist), the Notion step is skipped silently.

## Database ID

```
database_id:
```

> **Paste the 32-char hex ID from your Notion database URL between the quotes above.**
> The URL looks like: `https://www.notion.so/{workspace}/{DATABASE_ID}?v=...` — copy the chunk after the last `/` and before the `?`. Dashes are optional; the API accepts either form.

## Required schema (must match exactly)

| Property name | Type | Notes |
|---|---|---|
| Posting | Title | Auto-populated as "Company — Role" |
| Score | Number | Overall, 1–10 |
| Fit | Number | Fit sub-score, 1–10 |
| Target | Number | Target sub-score, 1–10 |
| Label | Select | Core / Stretch / Safety |
| Company | Select | |
| Role | Text (rich_text) | |
| Location | Multi-select | New York, San Francisco, Remote-US, London, etc. |
| Seniority | Select | PM / Sr PM / Staff PM / GPM / Director / Principal / Lead / CoS |
| Archetype | Select | AI PM / Strategy / GTM |
| Intro Path | Text (rich_text) | Tier + named contact + how to reach |
| Job URL | URL | Direct job posting |
| Careers URL | URL | Parent careers page |
| Salary Range | Text (rich_text) | Disclosed comp range as written (e.g. "$160,800–$201,000"); blank if not disclosed |
| Tailored | Select | Pending / Tailored / Deferred / N/A |
| Status | Select | New / Reviewing / Applying / Applied / Phone Screen / Onsite / Offer / Rejected / Skipped |
| Date Surfaced | Date | The day the agent first surfaced it |
| Notes | Text (rich_text) | Score reasoning + 2–3 JD highlights |

If you rename a property in Notion, **rename it here too** OR the skill will fail to write that field. If you add new properties (e.g., your own Priority field), the skill will leave them blank — that's fine.

## Behavior notes

- **Dedup:** the skill checks for an existing row with the same `Job URL` before creating a new one. If found, it updates `Score`, `Tailored`, `Date Surfaced`, and `Notes` only — your manually-edited `Status` is preserved.
- **Headless / scheduled runs:** Notion MCP tools generally require an authenticated interactive session. A scheduled run may skip the Notion push if MCP isn't reachable. Interactive `/job-discover` runs always push.
- **First-run dry-run:** the first time you run `/job-discover` after configuring this file, the skill will write **one test row** and stop, so you can verify the schema mapping works. Re-run to push the rest.

## Setup checklist

- [ ] Created the Notion database with the schema above
- [ ] Pasted the 32-char database ID into the `database_id:` line
- [ ] Authenticated Notion connector in claude.ai (Settings → Connectors → Notion)
- [ ] Granted the connector access to the page/workspace containing the database
- [ ] Re-launched Claude Code from the project folder
- [ ] Ran `/job-discover` once to verify the test row appears in Notion
