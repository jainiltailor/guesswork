# Guesswork

[![CI](https://github.com/jainiltailor/guesswork/actions/workflows/ci.yml/badge.svg)](https://github.com/jainiltailor/guesswork/actions/workflows/ci.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)

See every guess your AI made, before it costs you.

![A Guesswork card: Claude made 6 guesses, 2 needed you, 2 were wrong. It shows the two guesses the user corrected.](docs/example-card.svg)

You ask an AI coding agent to "export this month's orders". It has to guess: calendar month or the last 30 days? Pounds or pence? Include cancelled orders? Most guesses are fine. A few are expensive, and you only find out after the work is done.

Guesswork is an AI skill that makes those guesses visible. It works in Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI and other agents, in any AI chat, and by hand with no AI at all:

1. **Before the work:** it lists the guesses the task needs, ranked by what they'd cost if wrong, each with the default it will use. You only answer the risky ones, usually in one line.
2. **During the work:** every guess is recorded in a ledger and linked to the code that depends on it.
3. **At the end:** the task isn't done until no guess is left open, and you get a card showing what was caught.

In a [real run](docs/demo.md), Guesswork found two gaps that weren't in the request at all: the shop had nowhere to store orders, and orders had no date.

## Install

Guesswork uses the open [Agent Skills](https://agentskills.io) format (`SKILL.md`), so the
same files work in Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI and many other
AI agents.

**Any agent, one command.** With [Node.js](https://nodejs.org) installed:

```bash
npx skills add jainiltailor/guesswork
```

It asks which of your agents to install it for. Add `-g` to make it available in every project.

**By hand.** Copy the `skills/guesswork` folder into your agent's skills folder, then restart the agent:

| Agent | Skills folder |
|---|---|
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.codex/skills/` |
| Cursor | `~/.cursor/skills/` |
| Gemini CLI | `~/.gemini/skills/` |
| GitHub Copilot | `~/.copilot/skills/` |

For example, for Claude Code on macOS or Linux:

```bash
git clone https://github.com/jainiltailor/guesswork.git
mkdir -p ~/.claude/skills
cp -r guesswork/skills/guesswork ~/.claude/skills/
```

On Windows, in PowerShell:

```powershell
git clone https://github.com/jainiltailor/guesswork.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse -Force guesswork\skills\guesswork "$HOME\.claude\skills\"
```

**Claude apps.** Download `guesswork-skill.zip` from the
[latest release](https://github.com/jainiltailor/guesswork/releases/latest) and add it as a
skill in Claude's settings.

No agent? Guesswork also works [in any AI chat](#use-it-in-any-ai-chat) and
[without AI](#use-it-without-ai).

## Use it

Put `/guesswork` in front of any task:

```text
/guesswork add a button that exports this month's orders as a CSV
```

It replies with only the guesses that need you:

```text
Guesswork: 6 guesses, 2 need you

G1. "This month" means the calendar month so far (UK time). Or the last 30 days?
G4. Cancelled orders are left out of the file. Or included with a status column?

Using my defaults for the rest (G2, G3, G5, G6): see .guesswork/ledger.md.
Reply yes to accept all, or correct by ID, for example "G1: last 30 days".
```

Answer, and it does the task using your answers. When it's done:

```text
Guesswork: done

6 guesses: 2 asked (2 changed), 4 assumed, 0 open.
Worth a look: G2 How money is written in the file (risk 4) used in shop/export.py:31
Card: .guesswork/card.svg (opens in any browser)
```

Changed your mind? Say "G2: write whole pence", and it updates every place that guess is used and reruns your tests. Run `/guesswork review` any time to look back at what was assumed.

## Use it in any AI chat

No skills support? [PROMPT.md](PROMPT.md) is the whole skill in one file. Paste it into
ChatGPT, Gemini, Copilot, Claude or any other AI chat, or upload it, then ask: "Guesswork: add a CSV export of this month's orders."

The chat does the thinking and keeps the ledger in its replies. Save it as `.guesswork/ledger.md`, then check it and draw the card with the command-line tool below. `python guesswork.py prompt` prints the same file.

## Use it without AI

The ledger works the same whether a person or an AI fills it in, so you can run a guess
check by hand, for example in a planning meeting or before a code review. Download this
repository (**Code**, then **Download ZIP**), unzip it, and run it with Python 3.9 or
newer. Nothing to install.

```
python guesswork.py new "Export this month's orders"
python guesswork.py types                  # the 12 kinds of guess to look for
python guesswork.py add "Which month" --guess "Calendar month, UTC" --why "The request says this month" --cost 3 --chance 2
python guesswork.py ask                    # what needs an answer, riskiest first
python guesswork.py answer G1 "last 30 days"
python guesswork.py where G1 shop/export.py:18
python guesswork.py check --final          # fails while any guess is OPEN
python guesswork.py card                   # draws .guesswork/card.svg
```

`add` works out whether a guess is risky enough to ask about, using the same
[scoring rules](skills/guesswork/references/scoring.md) as the skill. Use `python3` if
`python` is not found.

## How it decides what to ask

Each guess gets two scores from 1 to 3: **cost if wrong** and **chance wrong**. It asks when their product is 6 or more, or when being wrong would cost data, money, security or a redo. Everything else uses a sensible default and is listed, not asked. It never asks more than 5 questions at once, and each one is a default plus one alternative, so "yes" is a complete answer.

The full rules are in [scoring.md](skills/guesswork/references/scoring.md), and the 12 kinds of guess it looks for are in [guess-types.md](skills/guesswork/references/guess-types.md).

## The ledger

Guesses live in `.guesswork/ledger.md`, in plain Markdown you can read and edit:

```markdown
## G1: Which orders count as "this month"

- Guess: "This month" means the calendar month so far, using the UK time zone.
- Why: The request doesn't say, and order times are stored in UTC.
- Cost if wrong: 3
- Chance wrong: 2
- Status: CHANGED
- Answer: Use the last 30 days, not the calendar month.
- Where: shop/export.py:18
```

See the [format](skills/guesswork/references/ledger-format.md) and a [full example](examples/ledger-example.md). Add `.guesswork/` to your `.gitignore` if you don't want to commit it, or commit it so reviewers can see what was decided.

## How it compares

Other skills tackle parts of the same problem. Guesswork's focus is the AI's own guesses, ranked by cost, from the start of a task to the end.

| Approach | When it runs | What you get |
|---|---|---|
| Interview skills, such as grill-me | Before the work | The AI questions you about your plan |
| Diff reviewers, such as [Assumptions](https://github.com/Teycir/Assumptions) | After the work | An evidence-backed risk ledger for a finished change |
| Multi-agent logs, such as [ystack's assumptions-ledger](https://github.com/ychampion/ystack) | During the work | Subagents' assumptions triaged, with business calls sent to a person |
| **Guesswork** | **Before, during and after** | **The AI's guesses ranked by cost, each with a default; linked to code; not done until none are open** |

They work well together: interview first if the plan itself is unclear, then let Guesswork catch what's left.

## Safe by design

- **Asks before acting.** Nothing outside `.guesswork/` changes until the risky guesses are answered.
- **No hidden decisions.** Every guess is in the ledger, even the ones it didn't ask about.
- **Nothing leaves your computer.** Guesswork is a set of instructions plus two small Python scripts with no packages and no network access.

## FAQ

**Won't this slow me down?**
On most tasks it asks 0 to 3 questions, each answerable with "yes". If a task has no real guesses, it says so in one line and gets on with it.

**Does it work for tasks that aren't code?**
The ledger and scoring work for any task, but the guess types and code linking are designed for software work.

**Do I need Python?**
Only for the ledger check and the card. Without Python, you still get the questions, the ledger and the summary.

**What if it misses a guess?**
Tell it, and it adds the guess to the ledger. If it keeps missing a kind of guess, please [share the result](https://github.com/jainiltailor/guesswork/issues/new?template=result.md) so the guide can improve.

## Contributing

New guess types, better default wording and results from real projects are all welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[MIT](LICENSE)
