import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "guesswork"
sys.path.insert(0, str(SKILL / "scripts"))

EXAMPLE = (ROOT / "examples" / "ledger-example.md").read_text(encoding="utf-8")


def guess(number, status="ASSUMED", cost=1, chance=1, answer=None, where=None, name=None):
    lines = [
        f"## G{number}: {name or f'Guess {number}'}",
        "",
        f"- Guess: Default number {number}.",
        "- Why: Nothing in the request says otherwise.",
        f"- Cost if wrong: {cost}",
        f"- Chance wrong: {chance}",
        f"- Status: {status}",
    ]
    if answer:
        lines.append(f"- Answer: {answer}")
    if where:
        lines.append(f"- Where: {where}")
    return "\n".join(lines)


def ledger(*guesses, task="Do the thing"):
    head = "# Guesswork ledger\n\n"
    if task:
        head += f"Task: {task}\nStarted: 2026-12-16 10:00\n\n"
    return head + "\n\n".join(guesses) + "\n"
