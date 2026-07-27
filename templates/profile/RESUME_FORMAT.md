# Building a resume master that stands out and still parses

Your `resume_master.docx` is the file the agent edits and the file you actually send. It has to survive two very different readers, and they want opposite things.

**The machine.** An applicant tracking system converts your .docx to plain text before a human ever sees it. If it can't read a section, that section does not exist — no error, no rejection notice, just silence. Most "my application went nowhere" stories are this.

**The human.** A recruiter scans for six seconds. Everything on their screen came out of the same three templates and, lately, out of the same model. A resume that looks and reads like the other four hundred gets treated like the other four hundred.

The good news is that these are solved at different layers. **Typography and color** make you distinctive to the human and cost the machine nothing. **Structure** is what breaks the machine. Keep the structure boring and put all your personality into the type.

A note on what's actually true: there is no reliable bot that detects "AI-written resume" from formatting and filters you out. The real risk is a human recognizing a stock look and stock phrasing. Distinctive formatting handles the look. The anti-AI-writing rules in the tailoring skill handle the language. Both matter; neither is about evading a detector.

---

## Safe — do these

These change how the page feels without touching how it parses.

- **A font that isn't the default, but that you already have.** Two rules pull against each other here. Calibri and Times New Roman are what every other resume uses, so they read as "didn't think about it." But a font you had to download is worse: if the recruiter opens your file without it, Word silently substitutes something else and your layout is no longer yours.

  The resolution is to use a font that ships with both macOS and Windows and isn't the default. **Georgia**, **Garamond**, **Palatino**, and **Cambria** (serif); **Verdana**, **Trebuchet MS**, and **Tahoma** (sans). All preinstalled, none of them the default. Georgia and Trebuchet MS are the safest-looking of the set. `Arial` is the universal fallback if you want to think about it no further. Pick one and use it everywhere.
- **One accent color, used sparingly.** A single dark, saturated color on section headers and your name. Deep navy, oxblood, forest, slate. Body text stays near-black — anything lighter than `#333` prints badly and reads as low-contrast on screen.
- **Section headers that look like section headers.** Bold, letter-spaced small caps, one size up from body, with a thin horizontal rule underneath. This is the single highest-impact change on the page.
- **Your name set properly.** Two or three sizes above body, weighted, with real spacing under it. Most resumes waste the most valuable line on the page.
- **Real whitespace.** Space *before* each section header, not blank paragraphs between everything. Margins between 0.6" and 0.9".
- **A consistent date treatment.** Right-aligned via a tab stop, italic, or a muted gray. Pick one and never vary it.
- **Bold used for exactly one thing.** Job titles, or company names, or metrics. Choosing all three means choosing none.

Applied together, that reads as a designed document while remaining, structurally, a single column of paragraphs.

---

## Unsafe — avoid these

Every item here is a known parser failure, and every one of them also breaks this toolkit's tailoring, for the same underlying reason: the text isn't in the document's paragraph flow.

- **Multi-column layouts.** The classic "skills sidebar on the left." Parsers read across the page, interleaving your sidebar into your job history and producing scrambled text.
- **Tables used for layout.** Even invisible ones. Content inside a table cell is not part of the document's paragraph flow, so `docx_tailor.py inspect` won't list it and the agent can't tailor it.
- **Text boxes.** Same problem, worse. Many parsers ignore them completely.
- **Word header and footer regions.** Your name and contact details belong in the body of the document, on the first lines. Contact details placed in the Word header are among the most common ways to have your phone number silently dropped.
- **Icons, logos, photos, and graphics.** They carry no text, and headshots create legal problems for US recruiters that some firms handle by discarding the resume.
- **Skill bars and rating dots.** They parse as nothing at all, and "Python ●●●●○" tells a reader less than one line about what you built.
- **Invented section names.** "My Journey," "What Drives Me." Parsers look for `EXPERIENCE`, `EDUCATION`, `SKILLS`. Be conventional here and creative in the type.
- **PDFs exported as images**, or scanned resumes. Nothing is extractable.
- **Fancy bullet glyphs.** Some parsers render them as garbage characters mid-sentence. Use a standard round bullet.

---

## A layout that works

One column, top to bottom:

```
NAME                          ← 20–24pt, accent color, letter-spaced
email · phone · linkedin · city    ← 9–10pt, one line, plain text
─────────────────────────────────────────

SUMMARY                       ← 11–12pt small caps, accent, thin rule under
Two lines of positioning, then three or four bullets.

EXPERIENCE
Company — City, Country                        MM/YYYY – MM/YYYY
Title                                          ← bold
· Bullet with a verb, a method, and a number.
· Bullet.

EDUCATION
Institution — City                             MM/YYYY – MM/YYYY
Degree

SKILLS
Technical: the tools you'd defend in an interview
Languages: language (level)
```

Right-align the dates with a **right tab stop**, not with spaces and not with a table. In Word: `Format → Tabs`, set a right tab at the right margin, then press Tab once before the date.

---

## Verify it parses

This is the step people skip. Run it:

```bash
python3 .claude/skills/job-tailor/tools/docx_tailor.py inspect profile/resume_master.docx
```

You'll get one JSON entry per paragraph. Read it against your document and confirm:

1. **Every line of content appears.** Anything missing is in a table, a text box, or a header region, and it is invisible to both this toolkit and the ATS.
2. **The order matches how you read the page.** Scrambled order means a multi-column layout.
3. **Your contact details are there**, as body paragraphs near index 0–4.
4. **Job titles and bullets are separate paragraphs**, not one blob. The agent edits per paragraph, so a role crammed into a single paragraph can only be rewritten wholesale.

If something is missing, fix the layout and re-run. Don't proceed until the JSON is a clean read of your resume — everything downstream depends on it.

A second useful check: open the .docx, select all, copy, and paste into a plain text editor. What you see is roughly what the ATS sees. If it's readable and ordered, you're fine.

---

## Keeping the two masters in sync

`resume_master.md` is the agent's fact list. `resume_master.docx` is what gets sent. They must say the same thing.

When you edit one, edit the other. If you change the .docx, paragraph indices shift — the tailoring skill's `expect` check catches this automatically and refuses to write rather than corrupting a document. That's working as intended. Re-run `inspect` and carry on.

---

## The cover letter master

Same principles, less structure to get wrong. One column, no letterhead graphics, your name and contact details as body paragraphs. `setup.sh` gives you a working one with placeholder paragraphs — replace the signature block with your details and set it in the same font and accent color as your resume so the two read as a pair.

The paragraph slots the agent writes into are the hook, proof, lesson, and fit-and-close paragraphs. Leave those as placeholder text in the master. Never write a real letter into the master itself.
