# profile/

Everything the agent knows about you lives here.

**The fast way: run `/job-setup` in Claude Code.** It interviews you, builds both Word masters, and writes every file below. About fifteen minutes, and you never open a template by hand.

The rest of this page is for filling them in yourself, or for understanding what `/job-setup` produced. Each template carries `<!-- template: unfilled -->` on its first line; the skills refuse to run until that marker is gone.

| File | What it is | Required? |
|---|---|---|
| `resume_master.md` | Your resume in markdown. The ground-truth list of facts the agent may use. | **Yes** |
| `resume_master.docx` | The same resume as a formatted Word file. This is what actually gets edited and sent. | **Yes** |
| `coverletter_master.docx` | A one-page cover letter with placeholder paragraphs. The agent rewrites the body and keeps your formatting. | **Yes** |
| `voice_and_context.md` | Your story, motivation, and writing voice. What stops the letters sounding generic. | **Yes** |
| `RESUME_FORMAT.md` | Reference, not a template. How to build a master that stands out to a human and still parses in an ATS. | Reading |
| `target_criteria.md` | Role archetypes, seniority, geography, deal-breakers, scoring rubric, auto-tailor threshold. | **Yes** |
| `target_companies.md` | The companies to crawl. The curated list is the point. | **Yes** |
| `warm_network.md` | Named contacts, super-connectors, and alumni affiliations, used for intro paths and score boosts. | **Yes** |
| `notion.md` | Optional Notion sync config. Leave `database_id:` blank to disable. | No |

## Building the two .docx masters

The tailoring skill edits Word paragraphs in place, so the masters carry your formatting and the agent only swaps text.

**Read `RESUME_FORMAT.md` first.** Short version: typography and one accent colour make you distinctive to a human reader and cost the parser nothing. Multi-column layouts, tables, text boxes, and Word header regions are what silently break ATS parsing — and they also hide content from this toolkit, for the same reason.

**resume_master.docx** — either use your own, or generate a styled one from your markdown:

```bash
python3 .claude/skills/job-tailor/tools/build_master.py resume \
  profile/resume_master.md profile/resume_master.docx \
  --font "Georgia" --accent "#1F3864"
```

That produces a single-column document with a coloured name, ruled section headers, and right-aligned dates on tab stops — distinctive, and every line still a body paragraph. It defaults to fonts that ship with macOS and Windows, so nothing needs downloading and Word never substitutes. Open it in Word afterwards and adjust spacing to taste.

If you use your own file instead, make sure the content matches `resume_master.md` line for line and that it fits two pages as-is.

**coverletter_master.docx** — `setup.sh` copies a ready-made one into `profile/` for you. Open it, replace the signature block with your name, credential line, and email, and set the fonts and margins you want. Its paragraph structure is:

```
(blank)
(blank)
FirstNAME LastNAME, TITLE
companyNAME
ADDRESS LINE 1
ADDRESS LINE 2
(tab)
Dear firstNAME,
This is the hook paragraph.
This is the proof paragraph.
This is the lesson paragraph.
This is the fit and close paragraph.
Your Name
Your credential line
your.email@example.com
```

Check the paragraph indices any time you edit a master:

```bash
python3 .claude/skills/job-tailor/tools/docx_tailor.py inspect profile/resume_master.docx
```

If you edit a master later, the skill's `expect` drift check will catch the shifted indices and refuse to write rather than corrupting a document. That's the intended behavior — let it re-inspect.

## Privacy

This folder is gitignored except for the templates. Your filled-in resume, contacts, and Notion ID stay on your machine. Read `.gitignore` before you commit anything here, especially `warm_network.md` — it names real people.
