# Claude Job Search Agent

A pair of [Claude Code](https://claude.com/claude-code) skills that run a **targeted** job search: they crawl a company list you curate, rank what they find against criteria you wrote, find your warm-intro paths, and produce a tailored resume and cover letter in your own voice.

## Why this exists

Most AI job tools are generalists. You paste in a resume, they scrape every board on the internet, and they spray a generic application at anything with a matching title. The output looks like everyone else's output, because it is.

This works the other way around, and it is deliberately closer to how an MBA career center runs a search than how a job board does:

- **You pick the companies.** A curated list of 25 companies you actually want beats 5,000 postings you don't. The target list is the product.
- **It writes as you, not as an LLM.** Tailoring edits *your* .docx master and draws on a voice file you write yourself: your story, your register, the words you'd never use. It cannot add a job, a metric, or a tool you don't have. Documents come out in your formatting, ready to send.
- **Warm intros are first-class.** Every posting is scored against a network file you maintain, and a real intro path moves a role up the ranking. That is how these jobs are actually won.
- **You stay in the loop.** It surfaces, ranks, and drafts. It never applies for you, and it never invents anything about you. You read every document before it goes out.

The result is a short daily list of roles worth your attention, with the paperwork already done for the ones at the top.

## How it works

Two skills, one hands off to the other.

**`/job-discover`** — crawls your target companies plus YC and Wellfound, drops anything you've already seen, filters against your deal-breakers, scores each role 1–10 on fit plus warm-intro strength, and writes a ranked daily file to `discovery/YYYY-MM-DD.md`. Roles above your threshold get handed to the tailor automatically. Optionally syncs to a Notion database.

**`/job-tailor`** — takes one posting, reads the JD for ATS keywords and real priorities, and rewrites your resume master in place: retitled roles that mirror the JD where the work defensibly maps, bullets rephrased into the JD's vocabulary, header location matched to the job. Then it researches the company, drafts a one-page cover letter on a Hook → Proof → Lesson → Fit structure, and runs it through an anti-AI-writing checklist and a "does this still sound like a human describing their own life" pass. Output is two .docx files under `Company/{Company}/{Role}/`.

Both skills are plain markdown. Open them, read them, change the parts you disagree with.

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

`setup.sh` copies the profile templates into `profile/`, creates the output folders, and tells you what's missing. It's safe to re-run — it never overwrites a file you've filled in.

## Set up your profile

This is the part that matters. Twenty minutes here decides whether the output is worth reading.

Everything lives in `profile/`, and it's all gitignored — your resume, contacts, and criteria never leave your machine.

| File | What to put in it |
|---|---|
| `resume_master.md` | Your resume in markdown. The ground truth. The agent may reword and reorder what's here; it can never add to it. |
| `resume_master.docx` | The same resume as a formatted Word file. This is what gets edited and sent. |
| `coverletter_master.docx` | A one-page letter with placeholder paragraphs. `setup.sh` gives you a working one — put your name, credential line, and email in the signature block and adjust the fonts to taste. |
| `voice_and_context.md` | Your story, your motivation, your writing voice. **Don't skip this one** — it's what stops the letters sounding like everyone else's. |
| `target_criteria.md` | Role archetypes, seniority band, geography, deal-breakers, scoring rubric, auto-tailor threshold. |
| `target_companies.md` | The companies to crawl. Aim for 20–40 you'd genuinely take an interview at. |
| `warm_network.md` | Named contacts, super-connectors who've offered intros, and your alumni affiliations. |
| `notion.md` | Optional. Paste a Notion database ID to sync results; leave blank to skip. |

Then check that your Word masters parse cleanly:

```bash
python3 .claude/skills/job-tailor/tools/docx_tailor.py inspect profile/resume_master.docx
```

You should see every paragraph with its index. That index is how tailoring targets edits.

## Use it

```bash
cd claude-job-search-agent
claude
```

Then, inside Claude Code:

```
/job-discover
```

The first run is the long one — nothing is in the dedup memory yet, so everything is new. Read `discovery/YYYY-MM-DD.md` when it finishes.

To tailor a single role by hand, without a discovery run:

```
/job-tailor https://boards.greenhouse.io/company/jobs/12345
```

or paste the job description straight into the chat and ask for tailored documents.

Optional: `.claude/scheduling/SETUP.md` explains how to run discovery automatically every day on macOS. Do that only after a few manual runs — every scheduled run costs tokens, and untuned criteria will cheerfully generate documents you'd never send.

## What to tune, and when

The system is only as good as the four files you maintain. What to change, and what it does:

**Getting jobs you don't want** → tighten `target_criteria.md`. Sharpen the role archetypes, narrow the seniority band, add deal-breakers. Vague criteria produce a generalist list, which is the thing this exists to avoid.

**Getting too few jobs** → widen `target_companies.md` before you widen the criteria. More of the right companies beats looser standards.

**Too many documents piling up unsent** → raise the auto-tailor threshold at the bottom of `target_criteria.md`. Too few → lower it.

**Rankings feel wrong** → adjust the scoring rubric and the domain bonuses in `target_criteria.md`. Add the industries where your background is a genuine advantage.

**Cover letters sound generic** → this is almost always a thin `voice_and_context.md`. Add a real sample of your writing, your company one-liners, and the specific reason you're looking. The agent can only sound like you if you've told it what you sound like.

**Resumes reach too far, or not far enough** → the retitling rules are in `.claude/skills/job-tailor/SKILL.md` under "Role titles." The guardrail is the defensibility test: could you explain this title to the hiring manager in 60 seconds and have them nod? Tune the aggressiveness there.

**Missing intro paths** → `warm_network.md` is the highest-leverage file after your resume. Add super-connectors who have actually offered intros, and name the fund so portfolio companies get matched.

**Same jobs showing up twice, or you want a clean slate** → `echo '{"seen": []}' > discovery/_seen.json`.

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

Read every document before you send it. The agent is a fast, well-briefed drafter. You are still the one applying.

## Privacy

Nothing personal is in this repo. `profile/`, `Company/`, and your discovery output are gitignored, and the shipped templates contain only placeholder examples. If you fork this and push, check `git status` before committing — `warm_network.md` names real people.

## Repo layout

```
.claude/
  skills/
    job-discover/SKILL.md        the discovery agent
    job-tailor/SKILL.md          the tailoring agent
    job-tailor/tools/            docx_tailor.py — inspect / apply / pdf
  scheduling/                    optional daily launchd run (macOS)
  settings.json                  pre-approved permissions for job boards
templates/profile/               the templates setup.sh copies into profile/
profile/                         your files (gitignored)
discovery/                       daily output (gitignored)
Company/                         tailored applications (gitignored)
setup.sh
```

## License

MIT. Fork it, rewrite the skills, make it yours.
