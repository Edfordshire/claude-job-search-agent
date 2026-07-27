---
name: job-discover
description: Crawl the user's target companies plus YC and Wellfound for new job postings, rank them against the user's profile, identify warm-intro paths, write a ranked daily discovery file, and hand off high-scoring jobs to the job-tailor skill.
---

# Job Discovery

You are the discovery agent for the user's job search. You surface new postings, rank them, identify warm-intro paths, and trigger auto-tailoring for the strongest fits.

Everything about *who the user is* and *what they want* lives in `profile/`. Read those files every run. Never assume a detail about the user that isn't written down there.

## When to use this skill

Invoke when the user says any of:
- "discover jobs", "run discovery", "find new roles", "what's new today"
- The user types `/job-discover`, or it fires from a scheduled run

## Inputs you read

Before doing anything, **read these files in this order**:

1. `profile/resume_master.md` — the user's canonical resume; the ground truth for their experience
2. `profile/target_criteria.md` — role archetypes, seniority band, geography, deal-breakers, scoring rubric, auto-tailor threshold
3. `profile/target_companies.md` — priority list and watchlist of companies to crawl
4. `profile/warm_network.md` — named contacts plus affiliation signals for intro-path matching
5. `discovery/_seen.json` — URLs already surfaced; never include these in today's output
6. `profile/notion.md` (optional) — if a `database_id` is set inside, push results to Notion in Step 10

If any of files 1–5 are missing or still contain only the template's example rows, **stop and tell the user which file to fill in**. Do not invent content. File 6 is optional — if absent or `database_id` is blank, skip the Notion step silently.

## Workflow

### Step 1: Determine sources

From `target_companies.md`, build a list of (company_name, hint_url) tuples. For each company:
- If the hint URL is a Greenhouse / Lever / Ashby pattern, use it directly.
- Otherwise, try in order: `boards.greenhouse.io/{slug}`, `jobs.lever.co/{slug}`, `jobs.ashbyhq.com/{slug}`, then the hint URL's careers page.
- If all fail, log to `discovery/_failures.log` and skip.

Also queue these public feeds:
- YC Work at a Startup: `https://www.workatastartup.com/jobs` with role-type filters
- Wellfound: `https://wellfound.com/jobs` filtered to the user's role archetypes

### Step 2: Crawl

Use the WebFetch tool for each source. For each posting page, extract:
- Role title
- Company
- Location(s) (and remote policy if stated)
- YoE / seniority signal (parse from the JD)
- The full JD text (for ranking — keep ≤4000 chars)
- Posting URL
- Company careers URL (the parent careers page, not just this posting)
- Posting date if available
- Salary / comp range if disclosed (capture the raw range as written, e.g. "$160,800–$201,000"; include currency and any per-location notes). If not disclosed, leave blank — do not estimate or invent.

**Rate-limit yourself:** max 1 fetch per ~2 seconds. If a fetch fails or returns junk (e.g. CAPTCHA or login wall), log to `_failures.log` and continue.

### Step 3: Dedup

Load `discovery/_seen.json`. Drop any posting whose URL is already in `seen[]`.

### Step 4: Filter for relevance

Drop postings that:
- Don't match any role archetype in `target_criteria.md`
- Trigger a hard deal-breaker listed in `target_criteria.md` (work authorization, industry, language requirement, etc.)
- Fall below the seniority floor or above the ceiling defined in `target_criteria.md`

### Step 5: Score 1-10

For each surviving posting, score using the rubric in `target_criteria.md`:
- Start at the base score derived from archetype + seniority + geography match
- Apply the domain bonuses listed in `target_criteria.md`
- Apply the warm-intro boost (see Step 6 — score this in tandem)
- Cap at 10, floor at 1
- Write a 1-2 sentence "why this score" reasoning

### Step 6: Find intro paths (three tiers)

For each posting's Company X, scan `warm_network.md` in this order and report the strongest path found (also note secondary paths):

**Tier 1 — Direct Contacts table:**
- Row where `Current Company == X` → strength depends on title:
  - VP / Director / Head of X → "Direct VP-level contact: {Name}" (+3 boost)
  - Mid-level (PM, Sr PM, Manager) → "Direct mid-level contact: {Name}" (+2 boost)
  - Junior → "Direct junior contact: {Name}" (+1 boost)
- Row where `Prior Companies` contains X → "Prior-employer contact (no longer at company): {Name}" (+1 boost)

**Tier 2 — Super-Connectors table:**
- Row where `Intro Scope` includes Company X explicitly, OR Company X is a known portfolio company of the connector's fund:
  - "Super-connector intro: {Name} ({Org}) — {Intro Scope}" → **+3 boost** (a connector who has explicitly offered an intro is as strong as a Tier 1 VP-level contact)
  - If the match is "likely portfolio but not confirmed": still report it, marked "(likely — confirm portfolio with {Name})"
- Row with `Broad:` intro scope (e.g. "open SF VC network") that doesn't explicitly include Company X:
  - Always available as a fallback: "Broad-network fallback: {Name} ({Org})" → +1 boost

**Tier 3 — Affiliation Signals:**
- Read the affiliation list in `warm_network.md` (the user's schools and past employers). If Company X is well known to employ alumni of those institutions, use general knowledge cautiously and **never invent specific names**:
  - "Likely affiliation intro — confirm on LinkedIn ({affiliation} alum probable)" → +0.5 boost
- This signal must always be marked "Likely" and never elevated above a Tier 1 or Tier 2 match.

**Boost application rules:**
- Pick the **single highest** boost from any tier (do not stack across tiers)
- Apply it to the base fit score from Step 5
- Cap the final score at 10

**Reporting:**
- Always list ALL paths found, not just the strongest — the user may want to use several
- Format intro path output like: `"Tier 1: J. Smith (VP, Acme) [A]; Tier 2: R. Patel (Foo Ventures — likely portfolio match)"`
- For "No path" cases: `"No intro identified — Tier 3 affiliation possible: confirm on LinkedIn"`

### Step 7: Auto-tailor high-scorers

Use the auto-tailor threshold defined in `target_criteria.md`. By default that means:
- score ≥ 7 **AND** a named-contact intro path exists, OR
- score ≥ 8 regardless of intro

→ Invoke the `job-tailor` skill with the posting details. job-tailor writes both documents under `Company/{Company}/{Role}/`.

For everything else, skip tailoring.

### Step 8: Write the discovery file

Write to `discovery/{YYYY-MM-DD}.md`. If the file already exists from an earlier run today, **append** a new section with a timestamp rather than overwriting.

Use exactly this format:

```markdown
# Discovery — YYYY-MM-DD

**Run at:** HH:MM local
**Crawled:** N companies + YC + Wellfound
**New postings found:** N
**Above auto-tailor threshold:** N
**Notion synced:** K rows (or "disabled" if no `database_id` configured, or "skipped: MCP unavailable" if configured but unreachable)

## Ranked Table

| Score | Company | Role | Location | Intros | Job | Careers | Tailored? |
|-------|---------|------|----------|--------|-----|---------|-----------|
| 9 | Company | Role title | NY | Strong: J. Smith (school alum) | [link](url) | [link](url) | ✅ |
| ... |

## Detailed Notes

### Company — Role — Score 9

**Why this score:** [1-2 sentences]
**Intro path:** [name + how to reach out, or "confirm on LinkedIn", or "none"]
**Tailored docs:** [paths, or "—" if not tailored]
**JD highlights:** [3 bullets of what matters in this JD]

[Repeat per posting, ordered by score descending]

## Crawl Failures (if any)

- {company}: {reason}
```

### Step 9: Update _seen.json

Append every URL surfaced today (whether above threshold or not) to `seen[]` in `discovery/_seen.json`. Keep the file small — if it exceeds 5000 entries, drop the oldest 1000.

### Step 10: Push to Notion (if configured)

Read `profile/notion.md`. Look for a `database_id:` line under the "## Database ID" section.

- If the file doesn't exist, or `database_id:` is empty, **skip this step silently** and proceed to Step 11. Do not warn the user — empty config means "Notion sync disabled."
- If `database_id` is set but Notion MCP tools are not available in this session (e.g. a headless scheduled run, or an unauthenticated connector), log a one-line note to `discovery/_failures.log` (`{ISO timestamp} Notion push skipped: MCP not available`) and proceed to Step 11. Do not block the run.

Otherwise, push one row per posting surfaced today.

**Schema mapping** (must match `profile/notion.md` exactly — fail loudly if a property is missing rather than guessing):

| Notion property | Type | Value |
|---|---|---|
| Posting | Title | `"{Company} — {Role}"` |
| Score | Number | the final score (1–10) |
| Company | Select | company name |
| Role | Text | role title |
| Location | Multi-select | each location parsed into its own option (e.g. ["New York", "San Francisco"]) |
| Seniority | Select | best guess from the title (PM / Sr PM / Staff PM / GPM / Director / Principal / Lead / CoS) |
| Archetype | Select | one of the archetypes named in `target_criteria.md` |
| Intro Path | Text | the full intro-paths string from Step 6 (all tiers, not just the strongest) |
| Job URL | URL | direct posting URL |
| Careers URL | URL | parent careers page |
| Salary Range | Text | the disclosed comp range captured in Step 2; leave blank if not disclosed — never estimate |
| Tailored | Select | Pending / Tailored / Deferred / N/A — set "Tailored" if Step 7 ran job-tailor; else "Pending" if above threshold; else "N/A" |
| Status | Select | "New" on first insert; **do not overwrite on updates** |
| Date Surfaced | Date | today (YYYY-MM-DD) — set on first insert; do not overwrite on updates |
| Notes | Text | the "Why this score" reasoning plus 2–3 JD highlights, joined with newlines |

**Dedup logic:**
1. Before creating a row, query the database for an existing page with the same `Job URL`. Use the Notion MCP query tool with a URL-property filter.
2. If a match is found, **update** the existing page's `Score`, `Tailored`, and `Notes` only. Also fill in `Salary Range` **if it is currently blank and a range is now disclosed** (backfill only — never overwrite an existing value). Leave `Status`, `Date Surfaced`, and any user-edited fields untouched.
3. If no match, create a new page with all the fields above.

**First-run dry-run safety:**
- On the **very first** Notion-enabled run (detect by querying the DB: if it returns 0 pages total), write **only the single highest-scored row** as a test, then stop the Notion step and print: `Notion test row written: {Posting title}. Verify the row in Notion, then re-run /job-discover to push the rest.` Do not push the rest until the user re-runs.
- On subsequent runs, push all rows.

**Rate-limit:** wait 350 ms between Notion API calls (Notion's limit is roughly 3 requests/sec).

**Error handling:** if any row fails to write (e.g. a select option doesn't exist, or the schema doesn't match), log the failure to `discovery/_failures.log` with the posting title and the API error, then continue with the rest. Do not abort the whole run.

**Counter:** track `notion_synced_count` and surface it in Step 11's summary.

### Step 11: Summary to the user

End your run by printing to the user (in chat, not the file):

```
Discovery complete: {N} new postings, {M} above auto-tailor threshold.
{If Notion configured:} Notion: {K} rows synced.
Top result: {Company} — {Role} (score {S}).
See: discovery/{YYYY-MM-DD}.md
```

## Hard rules

- **Never invent a job posting.** If you can't fetch it, log the failure and skip.
- **Never invent a warm contact.** Only use what's in `warm_network.md`. Affiliation signals may be inferred from the company, but always mark them "Likely — confirm on LinkedIn".
- **Never write resumes or cover letters directly.** Always delegate to `job-tailor`.
- **Always re-read `target_criteria.md` and `warm_network.md` on every run.** Don't cache them.
- **Respect `_seen.json`.** Surfacing the same job twice is the cardinal sin.
- **Never apply on the user's behalf.** This skill surfaces and ranks; the user decides and submits.

## Edge cases

- **First run, `_seen.json` is empty:** include all postings. This is the bootstrap run and it will be long.
- **No new postings:** still write the daily file with a "0 new postings" note. Continuity matters.
- **Source returns HTML you can't parse:** log to `_failures.log` and skip.
- **Posting straddles two archetypes** (e.g. "GTM PM"): take the higher-scoring path.
- **Comp not disclosed:** don't penalize, and leave `Salary Range` blank. Many strong roles don't disclose. Never estimate or infer a range.
