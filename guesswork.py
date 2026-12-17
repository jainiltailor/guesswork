#!/usr/bin/env python3
"""Guesswork from the command line. No AI needed.

Run a guess check by hand, for yourself or your team, before starting a task:

    python guesswork.py new "Add a CSV export of this month's orders"
    python guesswork.py types                          the 12 kinds of guess to look for
    python guesswork.py add "Month" --guess "Calendar month, UTC" --why "Request says this month" --cost 3 --chance 2
    python guesswork.py ask                            what needs an answer, riskiest first
    python guesswork.py answer G1 yes                  or: answer G1 "last 30 days"
    python guesswork.py where G1 shop/export.py:18     link a guess to the code that uses it
    python guesswork.py check --final                  nothing left open?
    python guesswork.py summary
    python guesswork.py card                           draw the shareable card
    python guesswork.py prompt [-o prompt.md]          the skill as one prompt, for any AI chat

Every command uses .guesswork/ledger.md unless you pass --ledger.
Needs Python 3.9 or newer. Nothing to install.
"""

import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILL = ROOT / "skills" / "guesswork"
TYPES_FILE = SKILL / "references" / "guess-types.md"
PROMPT = ROOT / "PROMPT.md"
DEFAULT_LEDGER = ".guesswork/ledger.md"
sys.path.insert(0, str(SKILL / "scripts"))

import ledger as ledger_tool  # noqa: E402  (needs the path above)

YES = {"yes", "y", "ok", "okay", "fine", "confirm", "confirmed", "agreed", "default"}


def fail(message):
    print(f"Error: {message}", file=sys.stderr)
    return 1


def read_lines(path):
    load_ledger(path)
    try:
        return Path(path).read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")
    except OSError as error:
        raise ledger_tool.LedgerError(f"Cannot read {path}: {error.strerror or error}")


def load_ledger(path):
    if not Path(path).exists():
        raise ledger_tool.LedgerError(f"There is no ledger at {path}. "
                                      "Start one with: python guesswork.py new \"<task>\"")
    return ledger_tool.load(path)


def write_lines(path, lines):
    text = "\n".join(lines).rstrip("\n") + "\n"
    Path(path).write_bytes(text.encode("utf-8"))


def one_line(text, label):
    text = " ".join(str(text).split())
    if not text:
        raise ledger_tool.LedgerError(f"{label} cannot be empty.")
    return text


def block(lines, guess_id):
    """Return (start, end) line indexes of a guess's block."""
    start = next((i for i, line in enumerate(lines) if line.startswith(f"## {guess_id}: ")), None)
    if start is None:
        raise ledger_tool.LedgerError(f"There is no {guess_id} in the ledger.")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return start, end


def field_index(lines, start, end, name):
    return next((i for i in range(start, end) if lines[i].startswith(f"- {name}: ")), None)


def cmd_new(args):
    path = Path(args.ledger)
    if path.exists() and not args.force:
        existing = ledger_tool.load(path)
        if existing["guesses"]:
            open_ids = [g["id"] for g in existing["guesses"]
                        if g["fields"].get("Status") == "OPEN"]
            note = f" {', '.join(open_ids)} still OPEN." if open_ids else ""
            return fail(f"{path} already has guesses for another task.{note} "
                        "Use --force to start again.")
    path.parent.mkdir(parents=True, exist_ok=True)
    started = datetime.now().strftime("%Y-%m-%d %H:%M")
    write_lines(path, ["# Guesswork ledger", "", f"Task: {one_line(args.task, 'The task')}",
                       f"Started: {started}"])
    print(f"Started {path}.")
    print("List the guesses this task needs (see: python guesswork.py types), then add each one:")
    print('  python guesswork.py add "Short name" --guess "What you will assume" '
          '--why "Why it is a guess" --cost 1-3 --chance 1-3')
    return 0


def cmd_add(args):
    lines = read_lines(args.ledger)
    current = ledger_tool.parse("\n".join(lines))
    number = max((g["number"] for g in current["guesses"]), default=0) + 1
    for label, value in (("--cost", args.cost), ("--chance", args.chance)):
        if value not in (1, 2, 3):
            return fail(f"{label} must be 1, 2 or 3.")
    name = one_line(args.name, "The name")
    guess = {"fields": {"Cost if wrong": str(args.cost), "Chance wrong": str(args.chance)}}
    status = "OPEN" if ledger_tool.needs_asking(guess) else "ASSUMED"
    entry = ["", f"## G{number}: {name}", "",
             f"- Guess: {one_line(args.guess or name, 'The guess')}",
             f"- Why: {one_line(args.why, 'The reason')}",
             f"- Cost if wrong: {args.cost}",
             f"- Chance wrong: {args.chance}",
             f"- Status: {status}"]
    if args.where:
        entry.append(f"- Where: {one_line(args.where, 'Where')}")
    while lines and not lines[-1].strip():
        lines.pop()
    write_lines(args.ledger, lines + entry)
    risk = args.cost * args.chance
    verdict = ("risky enough to ask about first (OPEN)" if status == "OPEN"
               else "low risk, so it is ASSUMED")
    print(f"Added G{number}: risk {risk} of 9, {verdict}.")
    return 0


def cmd_ask(args):
    current = load_ledger(args.ledger)
    open_guesses = [g for g in current["guesses"] if g["fields"].get("Status") == "OPEN"]
    if not open_guesses:
        print("Nothing needs an answer. Every guess is decided.")
        return 0
    open_guesses.sort(key=lambda g: (-ledger_tool.risk(g), g["number"]))
    count = len(open_guesses)
    print(f"{count} guess{'es need' if count != 1 else ' needs'} an answer, riskiest first:\n")
    for g in open_guesses:
        print(f"{g['id']}. {g['fields'].get('Guess', g['name'])}  (risk {ledger_tool.risk(g)})")
        print(f"    Why it's a guess: {g['fields'].get('Why', '')}")
    first = open_guesses[0]["id"]
    print(f'\nAgree with one: python guesswork.py answer {first} yes')
    print(f'Change one:     python guesswork.py answer {first} "what it should be"')
    return 0


def set_answer(lines, guess_id, reply):
    start, end = block(lines, guess_id)
    status_at = field_index(lines, start, end, "Status")
    if status_at is None:
        raise ledger_tool.LedgerError(f"{guess_id} has no Status line.")
    answer_at = field_index(lines, start, end, "Answer")
    if answer_at is not None:
        del lines[answer_at]
    confirmed = reply.strip().lower() in YES
    lines[status_at] = f"- Status: {'CONFIRMED' if confirmed else 'CHANGED'}"
    if not confirmed:
        lines.insert(status_at + 1, f"- Answer: {one_line(reply, 'The answer')}")
    return "confirmed" if confirmed else "changed"


def cmd_answer(args):
    lines = read_lines(args.ledger)
    if args.id.lower() == "open":
        if args.reply.strip().lower() not in YES:
            return fail('"answer open" can only accept your defaults: answer open yes')
        current = ledger_tool.parse("\n".join(lines))
        ids = [g["id"] for g in current["guesses"] if g["fields"].get("Status") == "OPEN"]
        if not ids:
            print("Nothing was OPEN.")
            return 0
        for guess_id in ids:
            set_answer(lines, guess_id, "yes")
        write_lines(args.ledger, lines)
        print(f"Confirmed {', '.join(ids)}.")
        return 0
    guess_id = args.id.upper()
    result = set_answer(lines, guess_id, args.reply)
    write_lines(args.ledger, lines)
    print(f"{guess_id} {result}.")
    return 0


def cmd_where(args):
    lines = read_lines(args.ledger)
    guess_id = args.id.upper()
    start, end = block(lines, guess_id)
    place = one_line(args.place, "The place")
    where_at = field_index(lines, start, end, "Where")
    if where_at is not None:
        lines[where_at] = f"{lines[where_at]}, {place}"
    else:
        last = max(i for i in range(start, end) if lines[i].startswith("- "))
        lines.insert(last + 1, f"- Where: {place}")
    write_lines(args.ledger, lines)
    print(f"{guess_id} is used in {place}.")
    return 0


def cmd_check(args):
    return ledger_tool.main(["check", args.ledger] + (["--final"] if args.final else []))


def cmd_summary(args):
    return ledger_tool.main(["summary", args.ledger] + (["--json"] if args.json else []))


def cmd_card(args):
    import render_card

    output = args.output or str(Path(args.ledger).with_name("card.svg"))
    return render_card.main([args.ledger, "-o", output, "--agent", args.agent])


def cmd_types(args):
    text = TYPES_FILE.read_text(encoding="utf-8")
    rows = re.findall(r"^\| (\d+) \| ([^|]+?) \| ([^|]+?) \|$", text, flags=re.M)
    print("The 12 kinds of guess a task can hide. Ask yourself each question:\n")
    for number, name, question in rows:
        print(f"{number:>3}. {name:<24} {question}")
    print(f"\nExamples and when each gets costly: {TYPES_FILE.relative_to(ROOT).as_posix()}")
    return 0


def cmd_prompt(args):
    try:
        text = PROMPT.read_text(encoding="utf-8")
    except OSError as error:
        return fail(f"cannot read {PROMPT.name}: {error}")
    if args.output:
        Path(args.output).write_bytes(text.encode("utf-8"))
        print(f"Wrote {args.output}. Paste or upload it into any AI chat.")
        return 0
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.stdout.write(text)
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog="guesswork", description="See every guess before it costs you. No AI needed.")
    commands = parser.add_subparsers(dest="command", metavar="command")
    commands.required = True

    def command(name, run, help_text):
        sub = commands.add_parser(name, help=help_text)
        sub.add_argument("--ledger", default=DEFAULT_LEDGER, help=f"default: {DEFAULT_LEDGER}")
        sub.set_defaults(run=run)
        return sub

    new = command("new", cmd_new, "start a ledger for a task")
    new.add_argument("task", help="the task, in one line")
    new.add_argument("--force", action="store_true", help="replace an existing ledger")

    add = command("add", cmd_add, "add a guess (OPEN if risky, else ASSUMED)")
    add.add_argument("name", help="a short name, for example 'Which month'")
    add.add_argument("--guess", help="the default you will use (default: the name)")
    add.add_argument("--why", required=True, help="why it is a guess")
    add.add_argument("--cost", type=int, required=True, help="cost if wrong: 1, 2 or 3")
    add.add_argument("--chance", type=int, required=True, help="chance it is wrong: 1, 2 or 3")
    add.add_argument("--where", help="file:line that uses it, if any")

    command("ask", cmd_ask, "list the guesses that need an answer")

    answer = command("answer", cmd_answer, "record an answer: yes, or what it should be")
    answer.add_argument("id", help="for example G1, or 'open' to accept every OPEN default")
    answer.add_argument("reply", help="'yes' to agree, or the correct answer in your words")

    where = command("where", cmd_where, "link a guess to the code that uses it")
    where.add_argument("id")
    where.add_argument("place", help="for example shop/export.py:18")

    check = command("check", cmd_check, "check the ledger's format")
    check.add_argument("--final", action="store_true", help="also fail if any guess is OPEN")

    summary = command("summary", cmd_summary, "count guesses and show what is worth a look")
    summary.add_argument("--json", action="store_true")

    card = command("card", cmd_card, "draw the shareable card as an SVG")
    card.add_argument("-o", "--output", help="SVG to write (default: next to the ledger)")
    card.add_argument("--agent", default="We", help="who made the guesses (default: We)")

    types = commands.add_parser("types", help="the 12 kinds of guess to look for")
    types.set_defaults(run=cmd_types)

    prompt = commands.add_parser("prompt", help="print the skill as one prompt for any AI chat")
    prompt.add_argument("-o", "--output", help="write it to a file instead")
    prompt.set_defaults(run=cmd_prompt)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.run(args)
    except ledger_tool.LedgerError as error:
        return fail(str(error))


if __name__ == "__main__":
    sys.exit(main())
