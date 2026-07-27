#!/usr/bin/env python3
"""Build styled .docx masters for the job search agent.

Two subcommands:
  resume <resume_master.md> <out.docx> [--font NAME] [--accent HEX] [--margin IN]
  cover  <out.docx>                    [--font NAME] [--accent HEX] [--margin IN]
                                       [--name NAME] [--credential LINE] [--email ADDR]

Both produce single-column documents whose every line of text is a body
paragraph. No tables, no text boxes, no header/footer regions, no graphics —
so the output parses cleanly in an ATS and every line is visible to
docx_tailor.py inspect.

Visual distinctiveness comes from typography and one accent color, which cost
the parser nothing. See templates/profile/RESUME_FORMAT.md for the reasoning.

Markdown conventions read by the `resume` subcommand:

    # NAME                    -> the name line
    contact · line            -> contact lines (any plain text before the first ##)
    ## SECTION                -> section header with a rule under it
    ### Company — City        -> entry header (bold, left)
    *MM/YYYY - MM/YYYY*       -> a date line; right-aligned onto the entry above
    **Title**                 -> role title
    > context                 -> muted one-line company description
    - bullet                  -> bullet
    plain text                -> body paragraph

Blockquote instructions and `<!-- -->` comments in the template are skipped.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

BODY_SIZE = Pt(10.5)
NAME_SIZE = Pt(22)
CONTACT_SIZE = Pt(9.5)
SECTION_SIZE = Pt(11.5)
MUTED = RGBColor(0x55, 0x55, 0x55)
BODY_COLOR = RGBColor(0x1A, 0x1A, 0x1A)


def parse_hex(value: str) -> RGBColor:
    v = value.strip().lstrip("#")
    if len(v) != 6 or any(c not in "0123456789abcdefABCDEF" for c in v):
        raise argparse.ArgumentTypeError(f"--accent must be a 6-digit hex colour, got {value!r}")
    return RGBColor(int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


def add_bottom_rule(par, hex_colour: str) -> None:
    """Draw a thin rule under a paragraph (used for section headers)."""
    p_pr = par._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "2")
    bottom.set(qn("w:color"), hex_colour)
    borders.append(bottom)
    p_pr.append(borders)


def style_run(run, *, size=BODY_SIZE, bold=False, italic=False, color=None, font=None,
              caps=False, spacing=None):
    run.font.size = size
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color if color is not None else BODY_COLOR
    if font:
        run.font.name = font
        # East-Asian font mapping, otherwise Word may substitute.
        run._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    if caps:
        run.font.all_caps = True
    if spacing is not None:
        r_pr = run._element.get_or_add_rPr()
        el = OxmlElement("w:spacing")
        el.set(qn("w:val"), str(spacing))
        r_pr.append(el)


def new_document(font: str, margin: float) -> Document:
    doc = Document()
    # Never carry provenance into a generated file.
    core = doc.core_properties
    core.author = ""
    core.last_modified_by = ""
    core.title = ""
    core.subject = ""
    core.comments = ""
    core.category = ""
    core.keywords = ""
    for section in doc.sections:
        section.top_margin = Inches(margin)
        section.bottom_margin = Inches(margin)
        section.left_margin = Inches(margin)
        section.right_margin = Inches(margin)
    normal = doc.styles["Normal"]
    normal.font.name = font
    normal.font.size = BODY_SIZE
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), font)
    p_fmt = normal.paragraph_format
    p_fmt.space_before = Pt(0)
    p_fmt.space_after = Pt(2)
    p_fmt.line_spacing = 1.06
    return doc


def right_tab(par, margin: float) -> None:
    usable = 8.5 - (2 * margin)
    par.paragraph_format.tab_stops.add_tab_stop(Inches(usable), WD_TAB_ALIGNMENT.RIGHT)


# --------------------------------------------------------------------------
# resume
# --------------------------------------------------------------------------

SKIP_PREFIXES = ("<!--", "---")


def read_blocks(md_path: Path) -> list[tuple[str, str]]:
    """Return (kind, text) blocks from the resume markdown."""
    blocks: list[tuple[str, str]] = []
    in_instruction_quote = False

    for raw in md_path.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        stripped = line.strip()

        if not stripped:
            in_instruction_quote = False
            continue
        if stripped.startswith(SKIP_PREFIXES):
            continue

        if stripped == ">":
            # Blank line inside a blockquote: keeps an instruction block alive.
            continue

        if stripped.startswith("> "):
            body = stripped[2:].strip()
            # Template guidance blocks start with ** or are multi-sentence
            # instructions; a company one-liner is short prose.
            if in_instruction_quote or body.startswith("**") or len(body) > 200:
                in_instruction_quote = True
                continue
            blocks.append(("context", body))
            continue
        in_instruction_quote = False

        if stripped.startswith("### "):
            blocks.append(("entry", stripped[4:].strip()))
        elif stripped.startswith("## "):
            blocks.append(("section", stripped[3:].strip()))
        elif stripped.startswith("# "):
            blocks.append(("name", stripped[2:].strip()))
        elif stripped.startswith(("- ", "* ")):
            blocks.append(("bullet", stripped[2:].strip()))
        elif re.fullmatch(r"\*([^*].*?)\*", stripped):
            blocks.append(("date", stripped.strip("*").strip()))
        elif re.fullmatch(r"\*\*(.+?)\*\*", stripped):
            blocks.append(("title", stripped.strip("*").strip()))
        else:
            blocks.append(("text", stripped))

    return blocks


def strip_md(text: str) -> list[tuple[str, bool]]:
    """Split text into (chunk, is_bold) on ** markers."""
    parts = re.split(r"(\*\*.+?\*\*)", text)
    out = []
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            out.append((part[2:-2], True))
        else:
            out.append((part, False))
    return out


def cmd_resume(args: argparse.Namespace) -> int:
    md_path = Path(args.markdown)
    if not md_path.exists():
        print(f"error: {md_path} not found", file=sys.stderr)
        return 1

    accent = parse_hex(args.accent)
    accent_hex = args.accent.strip().lstrip("#").upper()
    doc = new_document(args.font, args.margin)
    blocks = read_blocks(md_path)

    seen_name = False
    seen_section = False
    pending_entry = None  # paragraph awaiting a right-aligned date

    def flush_entry():
        nonlocal pending_entry
        pending_entry = None

    for kind, text in blocks:
        if kind == "name":
            par = doc.add_paragraph()
            par.paragraph_format.space_after = Pt(2)
            style_run(par.add_run(text), size=NAME_SIZE, bold=True, color=accent,
                      font=args.font, spacing=20)
            seen_name = True
            continue

        if not seen_name:
            continue

        if kind == "section":
            flush_entry()
            par = doc.add_paragraph()
            par.paragraph_format.space_before = Pt(12 if seen_section else 10)
            par.paragraph_format.space_after = Pt(5)
            style_run(par.add_run(text), size=SECTION_SIZE, bold=True, color=accent,
                      font=args.font, caps=True, spacing=30)
            add_bottom_rule(par, accent_hex)
            seen_section = True
            continue

        if kind == "entry":
            flush_entry()
            par = doc.add_paragraph()
            par.paragraph_format.space_before = Pt(7)
            right_tab(par, args.margin)
            style_run(par.add_run(text), bold=True, font=args.font)
            pending_entry = par
            continue

        if kind == "date":
            if pending_entry is not None:
                run = pending_entry.add_run("\t" + text)
                style_run(run, size=Pt(9.5), italic=True, color=MUTED, font=args.font)
                flush_entry()
            else:
                par = doc.add_paragraph()
                style_run(par.add_run(text), size=Pt(9.5), italic=True, color=MUTED,
                          font=args.font)
            continue

        if kind == "title":
            flush_entry()
            par = doc.add_paragraph()
            style_run(par.add_run(text), bold=True, font=args.font)
            continue

        if kind == "context":
            flush_entry()
            par = doc.add_paragraph()
            style_run(par.add_run(text), size=Pt(9.5), italic=True, color=MUTED,
                      font=args.font)
            continue

        if kind == "bullet":
            flush_entry()
            par = doc.add_paragraph(style="List Bullet")
            par.paragraph_format.space_after = Pt(2)
            par.paragraph_format.left_indent = Inches(0.18)
            for chunk, bold in strip_md(text):
                style_run(par.add_run(chunk), bold=bold, font=args.font)
            continue

        # plain text: contact lines before the first section, body after
        flush_entry()
        par = doc.add_paragraph()
        if not seen_section:
            style_run(par.add_run(text), size=CONTACT_SIZE, color=MUTED, font=args.font)
        else:
            for chunk, bold in strip_md(text):
                style_run(par.add_run(chunk), bold=bold, font=args.font)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out)
    print(f"Wrote {out}")
    print(f"  font {args.font} · accent #{accent_hex} · {args.margin}\" margins")
    print(f"  {len(doc.paragraphs)} paragraphs")
    print()
    print("Next: verify every line parsed, then open it in Word and adjust to taste.")
    print(f"  python3 {Path(__file__).name} --help")
    print(f"  python3 docx_tailor.py inspect {out}")
    return 0


# --------------------------------------------------------------------------
# cover
# --------------------------------------------------------------------------

COVER_BODY = [
    "HOOK PARAGRAPH. One or two sentences stating an insight you earned from "
    "your own work. Not a credential, not an introduction.",
    "PROOF PARAGRAPH. One real chapter from your resume that earned that "
    "insight. Situation, then the moves you made, then the outcome. Three to "
    "five sentences.",
    "LESSON PARAGRAPH. Return to the insight from the hook and deepen it using "
    "only what you actually did or saw. Two or three sentences.",
    "FIT AND CLOSE PARAGRAPH. Why this company, this role, now, using one "
    "specific fact about them. One sentence on availability. Close on "
    "something forward-looking.",
]


def cmd_cover(args: argparse.Namespace) -> int:
    accent = parse_hex(args.accent)
    doc = new_document(args.font, args.margin)
    body_after = Pt(10)

    def para(text, **kw):
        par = doc.add_paragraph()
        par.paragraph_format.space_after = kw.pop("space_after", body_after)
        style_run(par.add_run(text), font=args.font, **kw)
        return par

    # Sender block, in the document body — never in a Word header region.
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(2)
    style_run(par.add_run(args.name), size=Pt(16), bold=True, color=accent,
              font=args.font, spacing=15)
    para(args.email, size=CONTACT_SIZE, color=MUTED, space_after=Pt(18))

    # Recipient block — placeholders the tailoring skill replaces.
    para("FirstNAME LastNAME, TITLE", space_after=Pt(0))
    para("companyNAME", space_after=Pt(0))
    para("ADDRESS LINE 1", space_after=Pt(0))
    para("ADDRESS LINE 2", space_after=Pt(18))

    para("Dear firstNAME,", space_after=Pt(10))
    for block in COVER_BODY:
        para(block)

    para(args.name, bold=True, space_after=Pt(0))
    para(args.credential, size=CONTACT_SIZE, color=MUTED, space_after=Pt(0))
    para(args.email, size=CONTACT_SIZE, color=MUTED)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out)
    print(f"Wrote {out}")
    print(f"  font {args.font} · accent {args.accent} · {len(doc.paragraphs)} paragraphs")
    print()
    print("The four body paragraphs are the slots the tailoring skill rewrites.")
    print("Leave them as placeholder text — never write a real letter into the master.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--font", default="Arial",
                        help="font family (default: Arial, which every system has). "
                             "Other preinstalled options: Georgia, Verdana, Trebuchet MS, "
                             "Tahoma, Garamond, Palatino, Cambria. Avoid fonts you would "
                             "have to download — Word silently substitutes a missing font "
                             "and you lose control of the layout.")
    common.add_argument("--accent", default="#1F3864",
                        help="accent colour as hex (default: #1F3864, deep navy)")
    common.add_argument("--margin", type=float, default=0.75,
                        help="page margin in inches (default: 0.75)")

    p_res = sub.add_parser("resume", parents=[common],
                           help="build resume_master.docx from resume_master.md")
    p_res.add_argument("markdown")
    p_res.add_argument("out")
    p_res.set_defaults(func=cmd_resume)

    p_cov = sub.add_parser("cover", parents=[common],
                           help="build a placeholder coverletter_master.docx")
    p_cov.add_argument("out")
    p_cov.add_argument("--name", default="Your Name")
    p_cov.add_argument("--credential", default="Your credential line")
    p_cov.add_argument("--email", default="your.email@example.com")
    p_cov.set_defaults(func=cmd_cover)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
