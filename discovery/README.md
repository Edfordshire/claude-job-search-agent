# discovery/

Output from the `job-discover` skill. One file per run, plus the agent's memory of what it has already shown you.

## Files

- `YYYY-MM-DD.md` — the daily ranked table and detailed notes
- `_seen.json` — dedup memory; job URLs already surfaced, so nothing appears twice
- `_failures.log` — sources that failed to crawl, so you can clean up `target_companies.md`

## How to act on a daily file

1. Open the day's file. The ranked table is sorted by score.
2. The top three to five are your priority. Everything below is context.
3. For roles marked auto-tailored, open the docs under `Company/{Company}/{Role}/`, read them properly, edit anything that isn't true or doesn't sound like you, then send.
4. For high scores at companies you don't know, spend five minutes on their site before deciding.
5. Act on the intro paths the same day. A warm intro is worth more than a tailored resume.

## Resetting

To make the agent re-surface everything it has already shown you, reset the dedup memory:

```bash
echo '{"seen": []}' > discovery/_seen.json
```
