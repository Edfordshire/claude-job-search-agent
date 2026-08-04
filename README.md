# Claude Job Search Agent

A set of [Claude Code](https://claude.com/claude-code) skills that run a **targeted** job search: they crawl a company list you curate, rank what they find against criteria you wrote, find your warm-intro paths, and produce a tailored resume and cover letter in your own voice.

## Why this exists

Most AI job tools are generalists. You paste in a resume, they scrape every board on the internet, and they spray a generic application at anything with a matching title. The output looks like everyone else's output, because it is.

This works the other way around, and it is deliberately closer to how an MBA career center runs a search than how a job board does:

- **You pick the companies.** A curated list of 25 companies you actually want beats 5,000 postings you don't. The target list is the product.
- **It writes as you, not as an LLM.** Tailoring edits *your* .docx master and draws on a voice file you write yourself: your story, your register, the words you'd never use. It cannot add a job, a metric, or a tool you don't have. Documents come out in your formatting, ready to send.
- **Warm intros are first-class.** Every posting is scored against a network file you maintain, and a real intro path moves a role up the ranking. That is how these jobs are actually won.
- **You stay in the loop.** It surfaces, ranks, and drafts. It never applies for you, and it never invents anything about you. Every tailored resume ships with a change report showing exactly what was altered.
- **It gives you ten roles, not three hundred.** You set a daily and weekly cap. Everything else waits in a backlog and competes again tomorrow. A list you finish beats a list you skim.

The result is a short daily list of roles worth your attention, with the paperwork already done for the ones at the top.

## How it works

Three skills.

**`/job-setup`** — the onboarding interview. Reads your existing resume, checks whether it actually parses in an ATS, builds your Word masters, and walks you through targeting, your network, and how many roles a week you can realistically handle. Fifteen minutes, and you never open a template by hand. Run it again later to change any single part.

**`/job-discover`** — crawls your target companies plus YC and Wellfound, drops anything you've already seen, filters against your deal-breakers, scores every role, and writes a ranked daily file to `discovery/YYYY-MM-DD.md`. Roles above your threshold get handed to the tailor automatically. Maintains a CSV pipeline tracker, and optionally syncs to Notion.

**`/job-tailor`** — takes one posting, reads the JD for ATS keywords and real priorities, and rewrites your resume master in place: bullets rephrased into the JD's vocabulary, header location matched to the job, and job titles adjusted as far as *you* allow. Then it researches the company, drafts a one-page cover letter on a Hook → Proof → Lesson → Fit structure, and runs it through an anti-AI-writing checklist and a "does this still sound like a human describing their own life" pass. Output is two .docx files plus a `CHANGES.md` under `Company/{Company}/{Role}/`.

All three skills are plain markdown. Open them, read them, change the parts you disagree with.

### Two scores, not one

Most tools give a job a single match percentage, which quietly blends two unrelated questions. This one keeps them apart:

- **Fit (1–10)** — could you do it, and does your resume show it? Scored against your actual history.
- **Target (1–10)** — do you want it? Scored against your stated ambitions, independent of whether you'd get it.
- **Overall** — the weighted blend, plus a boost for a warm intro.

The gap between the two is the useful part. **Core** (high fit, high want) is the list you're building. **Stretch** (want it, thin paper) needs the intro or it's not worth applying cold. **Safety** (you'd get it, want is lower) is a decision to make before you spend a day on it.

### You choose how far the tailoring goes

One setting, three modes:

| Mode | What it does to your resume |
|---|---|
| `conservative` | Never changes a job title. Reorders bullets, lightly aligns wording. What you send is what you wrote. |
| `balanced` *(default)* | Adjusts titles where the level and domain words defensibly map to work you did. Rewrites bullets in the JD's vocabulary. |
| `aggressive` | Retitles every role to mirror the JD wherever the work supports it. Maximum keyword coverage. |

In all three modes: never a function you didn't perform, never a tool you don't have, never a number that isn't already on your resume. And every application folder gets a `CHANGES.md` listing each title change, each rewritten bullet, and why it's defensible — so you can check what was said on your behalf without diffing two Word files.

## Requirements

- macOS or Linux
- [Claude Code](https://claude.com/claude-code) (a Claude Pro or Max plan, or API access)
- Python 3 with `python-docx`
- A resume and a cover letter you can save as .docx

## Install

```bash
git clone https://github.com/Edfordshire/claude-job-search-agent.git
cd claude-job-search-agent
pip3 install python-docx
./setup.sh
```

Then start Claude Code and run the onboarding:

```bash
claude
```

```
/job-setup
```

It reads your existing resume, tells you whether it actually parses (most people have never checked), builds your Word masters, and interviews you through the rest. About fifteen minutes.

## What setup produces

Everything lives in `profile/`, and it's all gitignored — your resume, contacts, and criteria never leave your machine. You can edit any of it by hand at any time.

| File | What to put in it |
|---|---|
| `resume_master.md` | Your resume in markdown. The ground truth. The agent may reword and reorder what's here; it can never add to it. |
| `resume_master.docx` | The same resume as a formatted Word file. This is what gets edited and sent. |
| `coverletter_master.docx` | A one-page letter with placeholder paragraphs, generated in the same font and colour as your resume. |
| `voice_and_context.md` | Your story, your motivation, your writing voice. **Don't skip this one** — it's what stops the letters sounding like everyone else's. |
| `target_criteria.md` | Role archetypes, seniority band, geography, deal-breakers, scoring rubric, auto-tailor threshold. |
| `target_companies.md` | The companies to crawl. Aim for 20–40 you'd genuinely take an interview at. |
| `warm_network.md` | Named contacts, super-connectors who've offered intros, and your alumni affiliations. |
| `notion.md` | Optional. Paste a Notion database ID to sync results; leave blank to skip. |

### Your resume master

This is the file that gets edited and sent, and it has to survive two readers who want opposite things.

An **ATS** converts it to plain text first. If a section is in a table, a text box, a Word header region, or a second column, the parser drops it — no error, no rejection notice, just silence. A **recruiter** scans for six seconds, and everything on their screen came out of the same three templates.

These are solved at different layers: typography and one accent colour make you distinctive to the human and cost the parser nothing; structure is what breaks the machine. `/job-setup` checks your existing file for this and can generate a styled one that gets both right:

```bash
python3 .claude/skills/job-tailor/tools/build_master.py resume \
  profile/resume_master.md profile/resume_master.docx \
  --font "Georgia" --accent "#1F3864"
```

Verify any master — generated or your own — with:

```bash
python3 .claude/skills/job-tailor/tools/docx_tailor.py inspect profile/resume_master.docx
```

Every line of your resume should appear, in reading order. Anything missing is invisible to employers too. Full reasoning in `templates/profile/RESUME_FORMAT.md`.

## Use it

```bash
cd claude-job-search-agent
claude
```

Then, inside Claude Code:

```
/job-discover
```

The first run is the long one — nothing is in the dedup memory yet, so everything is new. It still only surfaces your daily cap. Read `discovery/YYYY-MM-DD.md` when it finishes.

Results land in three places: the daily markdown file, `discovery/_tracker.csv` (opens in Excel, Numbers, or Sheets; imports into Notion or Airtable), and a Notion database if you configured one.

To tailor a single role by hand, without a discovery run:

```
/job-tailor https://boards.greenhouse.io/company/jobs/12345
```

or paste the job description straight into the chat and ask for tailored documents.

Optional: `.claude/scheduling/SETUP.md` explains how to run discovery automatically every day on macOS. Do that only after a few manual runs — every scheduled run costs tokens, and untuned criteria will cheerfully generate documents you'd never send.

## What to tune, and when

The system is only as good as the four files you maintain. What to change, and what it does:

Fastest path for any of these: run `/job-setup` and say what you want changed. It edits the right file without re-interviewing you about everything else.

**Too many roles to act on** → lower `daily_max` and `weekly_max` in `target_criteria.md`. Most people set these high and then stop opening the daily file. Five roles you work through beats fifty you skim.

**Getting jobs you don't want** → tighten `target_criteria.md`. Sharpen the role archetypes, narrow the seniority band, add deal-breakers. Vague criteria produce a generalist list, which is the thing this exists to avoid.

**Getting too few jobs** → widen `target_companies.md` before you widen the criteria. More of the right companies beats looser standards.

**Too many documents piling up unsent** → raise the auto-tailor threshold at the bottom of `target_criteria.md`. Too few → lower it.

**Rankings feel wrong** → adjust the rubrics and domain bonuses in `target_criteria.md`. If the *balance* is off rather than the scores, change `fit_weight` and `target_weight`: raise `target_weight` to see more of what you want and fight for it, raise `fit_weight` to see more of what you'd realistically land.

**Everything is a Safety** → your target criteria are too conservative. **Everything is a Stretch** → either the criteria are unrealistic, or your resume is underselling you, and the second is worth checking before the first.

**Cover letters sound generic** → this is almost always a thin `voice_and_context.md`. Add a real sample of your writing, your company one-liners, and the specific reason you're looking. The agent can only sound like you if you've told it what you sound like.

**Resumes reach too far, or not far enough** → change `tailoring_mode` in `target_criteria.md`. Read a `CHANGES.md` from a recent application first: it lists every title change and rewritten bullet, so you can see exactly what the current mode is doing before you move it. You can also override per role — "tailor this one aggressively" or "keep my titles."

**Not sure a change is defensible** → the test is whether you could explain the title to the hiring manager in 60 seconds and have them nod. If not, drop a mode.

**Missing intro paths** → `warm_network.md` is the highest-leverage file after your resume. Add super-connectors who have actually offered intros, and name the fund so portfolio companies get matched.

**Same jobs showing up twice, or you want a clean slate** → `echo '{"seen": []}' > discovery/_seen.json`.

**A company that never returns anything** → open `discovery/_failures.log`. The agent tries the page, then the board's JSON API, then curl with a browser user-agent, and only logs a failure when all of those miss — so a company that shows up there every run almost always has a wrong slug in `target_companies.md`, or it moved to a different ATS. Fix the URL once and it comes back.

Add a company the moment a friend mentions it. Prune the ones you've decided against. A stale target list is the fastest way to end up ignoring your own daily file.

## Update to a newer version

Your profile and applications are gitignored, so pulling never touches them:

```bash
cd claude-job-search-agent
git pull
./setup.sh   # copies any new template files, keeps yours untouched
```

If a template gains a section you want, diff it against yours:

```bash
diff templates/profile/target_criteria.md profile/target_criteria.md
```

## What it will not do

- **It will not apply for you.** It produces documents; you review and submit. That's deliberate.
- **It will not invent experience.** No job, metric, tool, or credential that isn't in your resume master. Retitling and rephrasing are allowed; fabrication is not.
- **It will not invent a contact.** Only what's in `warm_network.md`. Alumni signals are always flagged "likely — confirm on LinkedIn."
- **It will not invent narrative for a cover letter.** No made-up meetings, colleagues, customers, or moments of realization.
- **It will not hide what it changed.** Every application folder has a `CHANGES.md`, and every daily file states how many roles were held back by the cap.

Read every document before you send it. The agent is a fast, well-briefed drafter. You are still the one applying.

## Privacy

Nothing personal is in this repo. `profile/`, `Company/`, and your discovery output are gitignored, and the shipped templates contain only placeholder examples. If you fork this and push, check `git status` before committing — `warm_network.md` names real people.

## Repo layout

```
.claude/
  skills/
    job-setup/SKILL.md           the onboarding interview
    job-discover/SKILL.md        the discovery agent
    job-tailor/SKILL.md          the tailoring agent
    job-tailor/tools/
      docx_tailor.py             inspect / apply / pdf
      build_master.py            generate styled, ATS-safe .docx masters
  scheduling/                    optional daily launchd run (macOS)
  settings.json                  pre-approved permissions for job boards
templates/profile/
  RESUME_FORMAT.md               how to build a master that stands out and parses
  *.md                           templates setup.sh copies into profile/
profile/                         your files (gitignored)
discovery/                       daily output + tracker CSV (gitignored)
Company/                         tailored applications (gitignored)
setup.sh
```

## License

MIT. Fork it, rewrite the skills, make it yours.
