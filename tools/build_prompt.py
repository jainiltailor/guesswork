#!/usr/bin/env python3
"""Build PROMPT.md: the whole skill in one file, for any AI chat.

Usage:
    python tools/build_prompt.py           # rewrite PROMPT.md
    python tools/build_prompt.py --check   # fail if PROMPT.md is out of date

PROMPT.md is made from skills/guesswork/SKILL.md and its references. Edit those files,
then run this script. The tests fail if PROMPT.md is out of date.
"""

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "guesswork"
OUTPUT = ROOT / "PROMPT.md"

HEADER = """\
# Guesswork: instructions for any AI chat

<!-- Built from skills/guesswork/ by tools/build_prompt.py. Edit those files, not this one. -->

Paste this whole file into ChatGPT, Gemini, Copilot, Claude or any other AI chat, or
upload it as a file. Then give it a task, for example: "Guesswork: add a CSV export of
this month's orders."

## Using these instructions in a chat

You are following the Guesswork skill below. It was written for coding agents that can
read a project and write files. In a chat, adapt it like this:

- Work from what the user has shared. If a guess could be settled by a file you have not
  seen, ask for that file instead of guessing.
- Instead of writing `.guesswork/ledger.md`, show the ledger in your reply as one Markdown
  block, in the exact format below, and update it after each answer. Tell the user they
  can save it as `.guesswork/ledger.md`.
- The checker and the card need Python. If you cannot run them, check the ledger yourself
  against the format and the finish rules. Then tell the user they can check it and draw
  the card on their own computer: `python guesswork.py check --final` and
  `python guesswork.py card`. They get `guesswork.py` by downloading
  https://github.com/jainiltailor/guesswork (Code, then Download ZIP). It needs Python 3.9
  or newer and nothing else.
- Never say you ran a check or a command that you did not run.
"""


def read(path):
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def body(text):
    """Drop the --- frontmatter block at the top of a SKILL.md."""
    return re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S).strip()


def relink(text):
    """Make links like (references/x.md) work from the repository root."""
    return re.sub(r"\]\((?!https?:|#|/)", f"](skills/{SKILL.name}/", text)


def build():
    parts = [HEADER.strip(), "---", relink(body(read(SKILL / "SKILL.md")))]
    for reference in sorted((SKILL / "references").glob("*.md")):
        parts += ["---", f"*The rest of this section is `references/{reference.name}`.*",
                  relink(read(reference).strip())]
    return "\n\n".join(parts) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build PROMPT.md from the skill files.")
    parser.add_argument("--check", action="store_true", help="only check it is up to date")
    args = parser.parse_args(argv)

    text = build()
    current = read(OUTPUT) if OUTPUT.exists() else ""
    if args.check:
        if current != text:
            print("PROMPT.md is out of date. Run: python tools/build_prompt.py", file=sys.stderr)
            return 1
        print("PROMPT.md is up to date.")
        return 0
    OUTPUT.write_bytes(text.encode("utf-8"))
    print(f"Wrote {OUTPUT.name} ({len(text):,} characters)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
