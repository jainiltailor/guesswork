# Ledger format

Every guess the AI makes for a task is written to one file: `.guesswork/ledger.md` in the project root. People read it, and the card script parses it, so the format is strict but plain Markdown.

## The file

```markdown
# Guesswork ledger

Task: <the user's request, in one line>
Started: <YYYY-MM-DD HH:MM>

## G1: <short name of the guess>

- Guess: <what the AI will assume, in one sentence>
- Why: <what led to the guess, in one sentence>
- Cost if wrong: <1, 2 or 3>
- Chance wrong: <1, 2 or 3>
- Status: <OPEN, CONFIRMED, CHANGED or ASSUMED>
- Answer: <the user's correction; only when Status is CHANGED>
- Where: <file:line, file:line>; leave out until code uses the guess

## G2: ...
```

## Rules

- **One file per task.** Starting a new task replaces the file. If the old ledger still has OPEN guesses, show them to the user before replacing it.
- **IDs never change.** Number guesses G1, G2, G3 in the order they are made. Never renumber, even if a guess is removed.
- **One guess per entry.** "Dates are UTC and shown as DD/MM/YYYY" is two guesses.
- **Plain words.** Write each guess so someone who did not see the conversation understands it.
- **Field names are fixed.** Keep the order shown above, one field per line, starting with `- `.

## Fields

| Field | Required | Meaning |
|---|---|---|
| Guess | Yes | What will be assumed, phrased as the default that will be used |
| Why | Yes | The evidence, or the gap, that forced a guess |
| Cost if wrong | Yes | 1 = easy to change later, 2 = rework or annoyed users, 3 = data loss, money, security, or a redo |
| Chance wrong | Yes | 1 = strong evidence for it, 2 = reasonable but unconfirmed, 3 = a coin toss |
| Status | Yes | See below |
| Answer | Only for CHANGED | The user's decision, in their words where possible |
| Where | Once used | The files and lines that depend on the guess, so it can be found and changed |

**Risk** is `Cost if wrong × Chance wrong`, from 1 to 9. It is worked out, not stored.

## Status

| Status | Meaning |
|---|---|
| OPEN | Not decided yet. The user still needs to see it. |
| CONFIRMED | The user agreed with the guess. |
| CHANGED | The user gave a different answer. The work follows `Answer`, not `Guess`. |
| ASSUMED | Low risk, so the default was used without asking. It is still listed so the user can check it later. |

A task is only finished when **no guess is OPEN**.
