#!/usr/bin/env python3
"""Draw a shareable Guesswork card from a ledger.

Usage:
    python render_card.py .guesswork/ledger.md -o .guesswork/card.svg
    python render_card.py .guesswork/ledger.md -o .guesswork/card.svg --agent Claude

Needs Python 3.8 or newer. No other packages.
"""

import argparse
import sys
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ledger import LedgerError, load, validate  # noqa: E402

WIDTH, HEIGHT = 1200, 630
SERIF = "Georgia, 'Times New Roman', serif"
SANS = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "'Cascadia Code', Consolas, 'Courier New', monospace"

PAPER = "#FBFCFE"
RULE = "#D6E2F0"
MARGIN = "#E0565B"
INK = "#1E2A44"
MUTED = "#5E6B85"

STATUS_STYLE = {
    "CHANGED": ("#E0565B", "#FFFFFF", "Changed by you"),
    "CONFIRMED": ("#2F8F6B", "#FFFFFF", "Confirmed"),
    "ASSUMED": ("#E4E9F2", INK, "Assumed"),
    "OPEN": ("#F2B33D", INK, "Still open"),
}
TILES_PER_ROW = 18


def text_width(text, size):
    """Estimate a line's width in pixels. Generous, because fonts vary."""
    total = 0.0
    for letter in text:
        if letter in "WM@%" or ord(letter) > 0x2E7F:
            total += 0.95
        elif letter.isupper() or letter.isdigit():
            total += 0.68
        elif letter in "il.,;:'!| ":
            total += 0.3
        else:
            total += 0.55
    return total * size


def fit(text, size, max_width):
    """Shorten text with an ellipsis so it fits on one line."""
    text = " ".join(text.split())
    if text_width(text, size) <= max_width:
        return text
    while text and text_width(text + "…", size) > max_width:
        text = text[:-1]
    return text.rstrip(" ,.;:") + "…"


def plural(number, singular, plural_form):
    return f"{number} {singular if number == 1 else plural_form}"


def text(x, y, content, size, fill, weight=400, family=SANS, anchor="start", extra=""):
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{escape(content)}</text>'
    )


def headline(ledger, agent):
    guesses = ledger["guesses"]
    statuses = [g["fields"]["Status"] for g in guesses]
    asked = sum(1 for s in statuses if s in ("CONFIRMED", "CHANGED", "OPEN"))
    changed = statuses.count("CHANGED")
    still_open = statuses.count("OPEN")

    first = f"{agent} made {plural(len(guesses), 'guess', 'guesses')}."
    if asked == 0:
        second = "None were risky enough to ask about."
    else:
        needed = f"{asked} needed you." if asked != 1 else "1 needed you."
        if changed:
            caught = f"{changed} {'was' if changed == 1 else 'were'} wrong."
        else:
            caught = "All held up."
        second = f"{needed} {caught}"
    if still_open:
        second += f" {still_open} still open."
    return first, second


def render_card(ledger, agent="The AI"):
    """Return a complete SVG document for a ledger."""
    guesses = ledger["guesses"]
    first, second = headline(ledger, agent)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'width="{WIDTH}" height="{HEIGHT}" role="img">',
        f"<title>{escape(first + ' ' + second)}</title>",
        f"<desc>{escape('Task: ' + (ledger['task'] or ''))}</desc>",
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{PAPER}"/>',
    ]
    for y in range(74, HEIGHT, 38):
        parts.append(f'<line x1="0" y1="{y}" x2="{WIDTH}" y2="{y}" stroke="{RULE}" stroke-width="1.5"/>')
    parts.append(f'<line x1="104" y1="0" x2="104" y2="{HEIGHT}" stroke="{MARGIN}" stroke-width="3"/>')

    parts.append(text(140, 120, fit(first, 54, 1000), 54, INK, 700, SERIF))
    parts.append(text(140, 186, fit(second, 40, 1000), 40, MUTED, 400, SERIF))

    # One tile per guess, coloured by what happened to it, in a single row
    tile, gap, top = 46, 10, 232
    overflow = len(guesses) > TILES_PER_ROW
    shown = guesses[:TILES_PER_ROW - 1] if overflow else guesses
    for index, guess in enumerate(shown):
        x = 140 + index * (tile + gap)
        fill, label_colour, _ = STATUS_STYLE[guess["fields"]["Status"]]
        parts.append(f'<rect x="{x}" y="{top}" width="{tile}" height="{tile}" rx="8" fill="{fill}"/>')
        parts.append(text(x + tile / 2, top + 29, guess["id"], 15, label_colour, 700, MONO, "middle"))
    if overflow:
        x = 140 + len(shown) * (tile + gap)
        parts.append(f'<rect x="{x}" y="{top}" width="{tile}" height="{tile}" rx="8" fill="none" '
                     f'stroke="{MUTED}" stroke-width="2" stroke-dasharray="4 4"/>')
        parts.append(text(x + tile / 2, top + 29, f"+{len(guesses) - len(shown)}", 15, MUTED, 700, MONO, "middle"))

    # Legend, only for statuses that appear
    present = [s for s in ("CHANGED", "CONFIRMED", "ASSUMED", "OPEN")
               if any(g["fields"]["Status"] == s for g in guesses)]
    legend_y = top + tile + 44
    x = 140
    for status in present:
        fill, _, label = STATUS_STYLE[status]
        parts.append(f'<rect x="{x}" y="{legend_y - 15}" width="18" height="18" rx="4" fill="{fill}"/>')
        parts.append(text(x + 28, legend_y, label, 18, MUTED))
        x += 28 + text_width(label, 18) + 34

    # The guesses the user caught
    changed = [g for g in guesses if g["fields"]["Status"] == "CHANGED"][:2]
    y = legend_y + 92
    if changed:
        parts.append(text(140, y, "Caught before it shipped", 22, MARGIN, 700))
        y += 40
        for guess in changed:
            fields = guess["fields"]
            parts.append(text(140, y, guess["id"], 20, MARGIN, 700, MONO))
            parts.append(text(200, y, fit(f"Guessed: {fields['Guess']}", 20, 900), 20, MUTED,
                              extra=' text-decoration="line-through"'))
            parts.append(text(200, y + 28, fit(f"You said: {fields['Answer']}", 20, 900), 20, INK, 600))
            y += 66

    task = fit(f"Task: {ledger['task'] or ''}", 18, 640)
    parts += [
        text(140, HEIGHT - 26, task, 18, MUTED),
        text(WIDTH - 50, HEIGHT - 26, "github.com/jainiltailor/guesswork", 18, MUTED, 500, MONO, "end"),
        "</svg>",
        "",
    ]
    return "\n".join(parts)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Draw a shareable Guesswork card from a ledger.")
    parser.add_argument("ledger", nargs="?", default=".guesswork/ledger.md")
    parser.add_argument("-o", "--output", default=".guesswork/card.svg", help="SVG file to write")
    parser.add_argument("--agent", default="The AI", help="name to show, for example Claude")
    args = parser.parse_args(argv)

    try:
        ledger = load(args.ledger)
        problems = validate(ledger)
        if problems:
            raise LedgerError("the ledger has problems. Run ledger.py check to see them.")
        svg = render_card(ledger, args.agent.strip() or "The AI")
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(svg.encode("utf-8"))
    except (LedgerError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
