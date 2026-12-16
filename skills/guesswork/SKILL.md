---
name: guesswork
description: Before starting a task, lists the guesses the AI would have to make (scope, meaning of words, dates, money, permissions, data shape, failure handling and more), ranks them by the cost of being wrong, asks the user only about the risky ones with a proposed default for each, and records everything in a ledger. Use when the user runs /guesswork, asks what you're assuming, wants a check before starting, or gives a task that is vague, high-stakes or touches money, data or permissions.
---

# Guesswork

See every guess before it costs the user.

Every task has gaps. You fill them with guesses, and most guesses are fine. Your job here is to find the few that are expensive if wrong, ask about those, and make the rest visible, before any work starts.

## Before you start

Read these files from this skill's folder:

- `references/guess-types.md`: the 12 kinds of guess to look for
- `references/scoring.md`: how to score guesses and when to ask
- `references/ledger-format.md`: the exact format of the ledger file

The task is whatever the user asked for, either after the command (`/guesswork add a CSV export of orders`) or in their previous message.

## Rules

- **Do not start the task** until every guess that needs asking has an answer, unless the user says to go ahead with your defaults.
- **Write only to `.guesswork/`** in the project root. Change nothing else before the user has answered.
- **Facts are not guesses.** If the code, docs or the user already settle something, follow it and don't list it.
- **Be brief.** The user should be able to answer in under a minute.

## Step 1: Learn just enough

Spend a short time reading what the task touches: the relevant files, nearby code that does something similar, README and docs. You are looking for evidence that turns guesses into facts. Don't start designing the solution.

## Step 2: Find the guesses

Go through the 12 types in `references/guess-types.md` and list every real guess the task needs. A typical task has 4 to 12. One guess per entry.

Write each one as the default you would use, for example "Cancelled orders are left out of the file", not as a question.

## Step 3: Score them

Score each guess for cost if wrong and chance wrong, as described in `references/scoring.md`, and decide which ones to ask about.

## Step 4: Write the ledger

Create `.guesswork/ledger.md` following `references/ledger-format.md` exactly:

- Guesses you will ask about: `Status: OPEN`
- Guesses you won't ask about: `Status: ASSUMED`
- Leave out `Where` for now, because no code uses the guesses yet.

If a ledger already exists for a different task and has OPEN guesses, show those to the user first and ask whether to replace it.

## Step 5: Ask

Reply in exactly this shape:

```markdown
## Guesswork: <total> guesses, <number to ask> need you

**G1. <default, in one line>** Or <the most likely alternative>?
**G4. <default, in one line>** Or <the most likely alternative>?

Using my defaults for the rest (G2, G3, G5): see `.guesswork/ledger.md`.
Reply **yes** to accept all, or correct by ID, for example "G1: last 30 days".
```

Order the questions from highest risk to lowest. Ask at most 5. If nothing needs asking, reply instead:

```markdown
## Guesswork: <total> guesses, none risky enough to ask

Using my defaults: see `.guesswork/ledger.md`. Starting now.
```

and go on to step 7.

## Step 6: Record the answers

When the user replies:

- "yes", "fine", "use your defaults" or similar: every OPEN guess becomes CONFIRMED.
- A correction, such as "G1: last 30 days": that guess becomes CHANGED, with the user's words in `Answer`.
- Guesses the user didn't mention, when they answered others: CONFIRMED.
- If an answer creates a new guess, add it with the next ID and ask about it only if it meets the asking rule.

Update `.guesswork/ledger.md`, then confirm in one line, for example: "Got it: G1 changed, G4 confirmed."

## Step 7: Do the task

Now do the task the user asked for, following every CONFIRMED and ASSUMED guess, and every `Answer` for CHANGED ones. If you notice an important new guess while working, stop and ask about it before going on.

When you finish, end your reply with one line: "Guesses used: see `.guesswork/ledger.md`."

## When you are unsure

- If the task is tiny and has no real guesses (for example "fix this typo"), say so in one line and just do it.
- If the user asks for the check only ("what would you assume?"), stop after step 6.
- Suggest adding `.guesswork/` to `.gitignore` the first time you create it, unless the user wants to commit the ledger.
