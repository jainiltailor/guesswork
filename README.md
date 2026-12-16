# Guesswork

[![CI](https://github.com/jainiltailor/guesswork/actions/workflows/ci.yml/badge.svg)](https://github.com/jainiltailor/guesswork/actions/workflows/ci.yml)

See every guess your AI made, before it costs you.

![A Guesswork card: Claude made 6 guesses, 2 needed you, 2 were wrong. It shows the two guesses the user corrected.](docs/example-card.svg)

When you give an AI coding agent a task, it fills the gaps with guesses: which time zone, who can see the button, what happens to cancelled orders. Most are fine. A few are expensive, and you only find out after the work is done.

Guesswork is an AI skill that makes those guesses visible:

1. **Before the work:** the AI lists the guesses it's about to rely on, ranked by what it would cost if they were wrong, each with the default it will use. You only check the risky ones.
2. **During the work:** every new guess goes into a ledger, linked to the code that depends on it.
3. **At the end:** nothing is finished until every guess is confirmed, changed or knowingly assumed.

> **Almost there:** everything works. Version 1.0 lands with the final docs. See a [real run](docs/demo.md) where it caught two gaps nobody had mentioned.

## Install

Guesswork works with Claude Code and other coding agents that support Agent Skills (`SKILL.md`).

**macOS or Linux**

```bash
git clone https://github.com/jainiltailor/guesswork.git
mkdir -p ~/.claude/skills
cp -r guesswork/skills/guesswork ~/.claude/skills/
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/jainiltailor/guesswork.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse guesswork\skills\guesswork "$HOME\.claude\skills\"
```

Restart Claude Code after installing.

## Use it

Put `/guesswork` in front of any task:

```text
/guesswork add a button that exports this month's orders as a CSV
```

You get something like:

```text
Guesswork: 6 guesses, 2 need you

G1. "This month" means the calendar month so far (UK time). Or the last 30 days?
G4. Cancelled orders are left out of the file. Or included with a status column?

Using my defaults for the rest (G2, G3, G5, G6): see .guesswork/ledger.md.
Reply yes to accept all, or correct by ID, for example "G1: last 30 days".
```

Answer, and the AI does the task using your answers. As it works, it links each guess to the code that depends on it. When it's done, you get a short summary:

```text
Guesswork: done

6 guesses: 2 asked (2 changed), 4 assumed, 0 open.
Worth a look: G2 How money is written in the file (risk 4) used in shop/export.py:31
```

It also draws a card like the one above at `.guesswork/card.svg`.

Change your mind later ("G2: write whole pence") and it updates every place that guess is used. Run `/guesswork review` to look back at what was assumed.

Add `.guesswork/` to your `.gitignore` if you don't want to commit the ledger.

## The ledger

Guesses live in `.guesswork/ledger.md`, in plain Markdown that you can read and edit. See the [format](skills/guesswork/references/ledger-format.md) and a [worked example](examples/ledger-example.md), where the AI asked about only two of its six guesses, and both turned out to be wrong.

## Roadmap

- [x] Ledger format and example
- [x] [Guide to 12 common guess types](skills/guesswork/references/guess-types.md) and [how to score them](skills/guesswork/references/scoring.md)
- [x] Installable skill: check guesses before the work starts
- [x] Track guesses during and after the work
- [x] Shareable guesswork card
- [x] Tests, CI and [demo](docs/demo.md)

## Licence

[MIT](LICENSE)
