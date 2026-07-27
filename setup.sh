#!/usr/bin/env bash
# One-time setup for the job search agent.
# Copies the profile templates into place and checks dependencies.
# Safe to re-run: it never overwrites a profile file you have already filled in.

set -euo pipefail
cd "$(dirname "$0")"

echo "Setting up the job search agent…"
echo

mkdir -p profile Company discovery

copied=0
for f in templates/profile/*.md; do
  base="$(basename "$f")"
  [ "$base" = "README.md" ] && continue
  if [ -e "profile/$base" ]; then
    echo "  kept     profile/$base (already exists)"
  else
    cp "$f" "profile/$base"
    echo "  created  profile/$base"
    copied=$((copied+1))
  fi
done

if [ -e profile/coverletter_master.docx ]; then
  echo "  kept     profile/coverletter_master.docx (already exists)"
else
  cp templates/profile/coverletter_master.docx profile/coverletter_master.docx
  echo "  created  profile/coverletter_master.docx (placeholder letter — edit the header and signature)"
fi

[ -f discovery/_seen.json ] || echo '{"seen": []}' > discovery/_seen.json

echo
if python3 -c "import docx" 2>/dev/null; then
  echo "  ok       python-docx is installed"
else
  echo "  MISSING  python-docx. Install it with:  pip3 install python-docx"
fi

if command -v claude >/dev/null 2>&1; then
  echo "  ok       claude CLI found"
else
  echo "  MISSING  Claude Code. Install it from https://claude.com/claude-code"
fi

echo
echo "Next steps:"
echo "  1. Fill in the files in profile/ (start with resume_master.md and voice_and_context.md)"
echo "  2. Add your resume as profile/resume_master.docx, and put your name"
echo "     and email in the signature block of profile/coverletter_master.docx"
echo "     See templates/profile/README.md for details"
echo "  3. Run:  claude"
echo "  4. In Claude Code, type:  /job-discover"
