#!/usr/bin/env python3
"""Tailor Word docs for the job-tailor skill.

Three subcommands:
  inspect <docx>                                          -> JSON of all paragraphs
  apply   <master.docx> <edits.json> <out.docx> [--font]  -> apply text edits to master
  pdf     <docx> [out.pdf]                                -> export docx to PDF via Word

Run `python3 docx_tailor.py <command> --help` for argument details.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from docx import Document


def cmd_inspect(args: argparse.Namespace) -> int:
    doc = Document(args.docx)
    out = []
    for i, p in enumerate(doc.paragraphs):
        out.append({"index": i, "style": p.style.name, "text": p.text})
    json.dump(out, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


def _replace_paragraph_text(paragraph, new_text: str) -> None:
    """Replace paragraph text while preserving the first run's formatting.

    python-docx exposes runs as the formatting carriers. Setting paragraph.text
    nukes runs and resets to default font, so we instead clear all runs and
    write the new text into run[0] (whose font/bold/italic survives).
    """
    runs = paragraph.runs
    if not runs:
        paragraph.add_run(new_text)
        return
    runs[0].text = new_text
    for r in runs[1:]:
        r.text = ""


def _normalize_font(doc, font_name: str) -> None:
    """Set every run's font.name to font_name. Preserves size/bold/italic.

    Also updates the Normal style's font so newly-created runs inherit it.
    """
    try:
        doc.styles["Normal"].font.name = font_name
    except KeyError:
        pass
    for p in doc.paragraphs:
        for r in p.runs:
            r.font.name = font_name


def cmd_apply(args: argparse.Namespace) -> int:
    edits = json.loads(Path(args.edits).read_text(encoding="utf-8"))
    if not isinstance(edits, list):
        print("edits.json must be a JSON list of {index, new_text[, expect]}", file=sys.stderr)
        return 2

    doc = Document(args.master)
    n = len(doc.paragraphs)
    mismatches: list[str] = []

    for edit in edits:
        i = edit["index"]
        new_text = edit["new_text"]
        expect = edit.get("expect")
        if i < 0 or i >= n:
            mismatches.append(f"  index {i} out of range (0..{n - 1})")
            continue
        p = doc.paragraphs[i]
        if expect is not None and p.text.strip() != expect.strip():
            mismatches.append(
                f"  index {i} expected != actual\n"
                f"     expected: {expect[:120]!r}\n"
                f"     actual:   {p.text[:120]!r}"
            )
            continue
        _replace_paragraph_text(p, new_text)

    if mismatches and not args.force:
        print("Refusing to write — drift detected vs. master:", file=sys.stderr)
        for m in mismatches:
            print(m, file=sys.stderr)
        print("\nRun `inspect` to refresh indices, or pass --force to ignore.", file=sys.stderr)
        return 3

    if args.font:
        _normalize_font(doc, args.font)

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    doc.save(args.out)
    print(f"Wrote {args.out}")
    if mismatches:
        print("(warnings — --force was used)")
        for m in mismatches:
            print(m)
    return 0


def cmd_pdf(args: argparse.Namespace) -> int:
    """Export a .docx to PDF using Microsoft Word via AppleScript (macOS).

    Uses Word so the PDF matches exactly what the .docx renders. No extra
    Python deps. Requires Microsoft Word installed and Automation permission
    granted (first run may prompt in System Settings > Privacy > Automation).
    """
    in_path = Path(args.docx).resolve()
    if not in_path.exists():
        print(f"input not found: {in_path}", file=sys.stderr)
        return 2
    out_path = Path(args.out).resolve() if args.out else in_path.with_suffix(".pdf")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        out_path.unlink()  # remove stale output so existence == success
    except FileNotFoundError:
        pass

    def esc(s: str) -> str:
        return s.replace("\\", "\\\\").replace('"', '\\"')

    # Close any open doc matching this base name (both the .docx we open and the
    # .pdf Word may rename it to after save-as). Index loop, in a try, so a
    # flaky close never leaves documents accumulating in Word.
    base = esc(in_path.stem)
    script = (
        f'set outRef to (POSIX file "{esc(str(out_path))}") as text\n'
        'tell application "Microsoft Word"\n'
        '    activate\n'
        '    with timeout of 600 seconds\n'
        f'        open (POSIX file "{esc(str(in_path))}")\n'
        '        save as document 1 file name outRef file format format PDF\n'
        '    end timeout\n'
        '    try\n'
        '        repeat with i from (count documents) to 1 by -1\n'
        f'            if (name of document i) starts with "{base}" then close document i saving no\n'
        '        end repeat\n'
        '    end try\n'
        'end tell\n'
    )

    proc = subprocess.run(
        ["osascript", "-e", script], capture_output=True, text=True
    )
    # Success is defined by the PDF existing. A nonzero return from a benign
    # trailing close error is not a real failure if the file was written.
    if not out_path.exists():
        if proc.stdout:
            sys.stderr.write(proc.stdout)
        if proc.stderr:
            sys.stderr.write(proc.stderr)
        print(
            "PDF export failed. Confirm Microsoft Word is installed and that "
            "Automation control of Word is allowed (System Settings > Privacy "
            "& Security > Automation).",
            file=sys.stderr,
        )
        return 4
    print(f"Wrote {out_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Tailor Word docs for the job-tailor skill.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_inspect = sub.add_parser("inspect", help="Print master.docx paragraphs as JSON")
    p_inspect.add_argument("docx")
    p_inspect.set_defaults(func=cmd_inspect)

    p_apply = sub.add_parser("apply", help="Apply text edits to master.docx, write to out.docx")
    p_apply.add_argument("master")
    p_apply.add_argument("edits")
    p_apply.add_argument("out")
    p_apply.add_argument("--force", action="store_true", help="Ignore expect-mismatch warnings")
    p_apply.add_argument("--font", default=None,
                         help="If set, normalize all runs to this font family (e.g. 'Georgia')")
    p_apply.set_defaults(func=cmd_apply)

    p_pdf = sub.add_parser("pdf", help="Export a .docx to PDF via Microsoft Word (macOS)")
    p_pdf.add_argument("docx")
    p_pdf.add_argument("out", nargs="?", default=None,
                       help="Output .pdf path (defaults to same name/folder as the .docx)")
    p_pdf.set_defaults(func=cmd_pdf)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
