#!/usr/bin/env python3
"""Check and summarise a Guesswork ledger.

Usage:
    python ledger.py check .guesswork/ledger.md           # is the format valid?
    python ledger.py check .guesswork/ledger.md --final   # ...and nothing left OPEN?
    python ledger.py summary .guesswork/ledger.md         # counts and what's worth a look
    python ledger.py summary .guesswork/ledger.md --json

Needs Python 3.8 or newer. No other packages.
"""

import argparse
import json
import re
import sys
from pathlib import Path

STATUSES = ("OPEN", "CONFIRMED", "CHANGED", "ASSUMED")
REQUIRED = ("Guess", "Why", "Cost if wrong", "Chance wrong", "Status")
HEADING = re.compile(r"^## (G(\d+)): (.+)$")
FIELD = re.compile(r"^- ([A-Za-z ]+): (.*)$")


class LedgerError(Exception):
    """The ledger cannot be read or does not follow the format."""


def parse(text):
    """Turn ledger text into a dictionary with the task and a list of guesses."""
    ledger = {"task": None, "started": None, "guesses": []}
    current = None
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.rstrip()
        heading = HEADING.match(line)
        if heading:
            current = {"id": heading.group(1), "number": int(heading.group(2)),
                       "name": heading.group(3).strip(), "line": number, "fields": {}}
            ledger["guesses"].append(current)
        elif current is None and line.startswith("Task: "):
            ledger["task"] = line[len("Task: "):].strip()
        elif current is None and line.startswith("Started: "):
            ledger["started"] = line[len("Started: "):].strip()
        elif current is not None:
            field = FIELD.match(line)
            if field:
                current["fields"][field.group(1).strip()] = field.group(2).strip()
    return ledger


def score(value, label, guess_id):
    if value not in ("1", "2", "3"):
        raise LedgerError(f"{guess_id}: '{label}' must be 1, 2 or 3, not {value!r}.")
    return int(value)


def validate(ledger):
    """Return a list of problems. An empty list means the ledger is valid."""
    problems = []
    if not ledger["task"]:
        problems.append("Missing the 'Task:' line at the top.")
    if not ledger["guesses"]:
        problems.append("No guesses found. Each one starts with a heading like '## G1: Name'.")

    seen = set()
    last = 0
    for guess in ledger["guesses"]:
        gid, fields = guess["id"], guess["fields"]
        if gid in seen:
            problems.append(f"{gid} appears more than once.")
        seen.add(gid)
        if guess["number"] <= last:
            problems.append(f"{gid} is out of order. IDs must go up: G1, G2, G3...")
        last = max(last, guess["number"])

        for name in REQUIRED:
            if not fields.get(name):
                problems.append(f"{gid}: missing '{name}'.")
        status = fields.get("Status")
        if status and status not in STATUSES:
            problems.append(f"{gid}: Status must be one of {', '.join(STATUSES)}, not {status!r}.")
        if status == "CHANGED" and not fields.get("Answer"):
            problems.append(f"{gid}: Status is CHANGED, so it needs an 'Answer'.")
        if fields.get("Answer") and status != "CHANGED":
            problems.append(f"{gid}: has an 'Answer' but Status is {status}. Use CHANGED.")
        for label in ("Cost if wrong", "Chance wrong"):
            if fields.get(label):
                try:
                    score(fields[label], label, gid)
                except LedgerError as error:
                    problems.append(str(error))
    return problems


def risk(guess):
    fields = guess["fields"]
    return int(fields["Cost if wrong"]) * int(fields["Chance wrong"])


def needs_asking(guess):
    fields = guess["fields"]
    cost, chance = int(fields["Cost if wrong"]), int(fields["Chance wrong"])
    return cost * chance >= 6 or (cost == 3 and chance >= 2)


def summarise(ledger):
    guesses = ledger["guesses"]
    by_status = {status: [g["id"] for g in guesses if g["fields"]["Status"] == status]
                 for status in STATUSES}
    assumed = [g for g in guesses if g["fields"]["Status"] == "ASSUMED"]
    worth_a_look = sorted(assumed, key=lambda g: (-risk(g), g["number"]))[:2]
    return {
        "task": ledger["task"],
        "total": len(guesses),
        "asked": sum(1 for g in guesses if g["fields"]["Status"] in ("CONFIRMED", "CHANGED", "OPEN")),
        "by_status": {status: len(ids) for status, ids in by_status.items()},
        "open": by_status["OPEN"],
        "changed": by_status["CHANGED"],
        "should_have_asked": [g["id"] for g in assumed if needs_asking(g)],
        "not_linked": [g["id"] for g in guesses
                       if g["fields"]["Status"] != "OPEN" and not g["fields"].get("Where")],
        "worth_a_look": [{"id": g["id"], "name": g["name"], "risk": risk(g),
                          "where": g["fields"].get("Where", "")} for g in worth_a_look],
    }


def load(path):
    try:
        return parse(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as error:
        raise LedgerError(f"Cannot read {path}: {error}")


def summary_text(info):
    counts = info["by_status"]
    lines = [
        f"{info['total']} guesses: {info['asked']} asked ({counts['CHANGED']} changed), "
        f"{counts['ASSUMED']} assumed, {counts['OPEN']} open.",
    ]
    if info["open"]:
        lines.append(f"Still open: {', '.join(info['open'])}")
    if info["should_have_asked"]:
        lines.append(f"Assumed but risky enough to ask: {', '.join(info['should_have_asked'])}")
    if info["not_linked"]:
        lines.append(f"Not linked to code yet: {', '.join(info['not_linked'])}")
    for item in info["worth_a_look"]:
        where = f" used in {item['where']}" if item["where"] else ""
        lines.append(f"Worth a look: {item['id']} {item['name']} (risk {item['risk']}){where}")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check and summarise a Guesswork ledger.")
    parser.add_argument("command", choices=("check", "summary"))
    parser.add_argument("ledger", nargs="?", default=".guesswork/ledger.md")
    parser.add_argument("--final", action="store_true", help="also fail if any guess is OPEN")
    parser.add_argument("--json", action="store_true", help="print the summary as JSON")
    args = parser.parse_args(argv)

    try:
        ledger = load(args.ledger)
    except LedgerError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    problems = validate(ledger)
    if problems:
        print("The ledger has problems:", file=sys.stderr)
        for problem in problems:
            print(f"- {problem}", file=sys.stderr)
        return 1

    info = summarise(ledger)
    if args.command == "check":
        if args.final and info["open"]:
            print(f"Not finished: {', '.join(info['open'])} still OPEN.", file=sys.stderr)
            return 1
        print(f"Ledger is valid: {info['total']} guesses.")
        return 0

    print(json.dumps(info, indent=2) if args.json else summary_text(info))
    return 0


if __name__ == "__main__":
    sys.exit(main())
