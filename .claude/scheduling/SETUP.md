# Optional: run discovery automatically every day (macOS)

Discovery works fine run by hand. Schedule it once you trust the output.

**Run it manually two or three times first.** Every scheduled run consumes tokens, and a badly-tuned `target_criteria.md` will happily generate documents you'd never send. Check that the daily files are useful and the tailored docs are usable before you automate anything.

## Set it up

```bash
cd /path/to/claude-job-search-agent

# 1. Fill in the placeholders
sed -e "s|__CLAUDE_BIN__|$(which claude)|" \
    -e "s|__PROJECT_DIR__|$(pwd)|" \
    -e "s|__HOME__|$HOME|" \
    .claude/scheduling/com.jobsearch.discovery.plist.template \
    > .claude/scheduling/com.jobsearch.discovery.plist

# 2. Install and load it
cp .claude/scheduling/com.jobsearch.discovery.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.jobsearch.discovery.plist

# 3. Verify
launchctl list | grep jobsearch
```

## Test it right now

```bash
launchctl start com.jobsearch.discovery
tail -f discovery/_launchd.out.log
```

## Change the time

Edit the `Hour` and `Minute` integers in `~/Library/LaunchAgents/com.jobsearch.discovery.plist`, then:

```bash
launchctl unload ~/Library/LaunchAgents/com.jobsearch.discovery.plist
launchctl load   ~/Library/LaunchAgents/com.jobsearch.discovery.plist
```

## Turn it off

```bash
launchctl unload ~/Library/LaunchAgents/com.jobsearch.discovery.plist
rm ~/Library/LaunchAgents/com.jobsearch.discovery.plist
```

## Troubleshooting

- **Didn't run:** check `discovery/_launchd.err.log`.
- **Auth errors:** Claude Code may need a re-auth. Open it interactively once.
- **Mac was asleep:** launchd runs the job when the Mac wakes, unlike cron.
- **Notion rows missing:** the Notion connector usually needs an interactive session. Scheduled runs log a skip line to `discovery/_failures.log` and continue; run `/job-discover` by hand to sync.
- **More than once a day:** replace `StartCalendarInterval` with `StartInterval` and a value in seconds (`21600` = every 6 hours).
