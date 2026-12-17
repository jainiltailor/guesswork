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
- **Write only to `.guesswork/`** in the project root until the user has answered. After that, change only what the task needs.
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

## Step 7: Do the task, and keep the ledger up to date

Now do the task, following every CONFIRMED and ASSUMED guess, and the `Answer` of every CHANGED one. While you work:

- **Link guesses to code.** When code depends on a guess, add or extend its `Where` line with the file and line, for example `Where: shop/export.py:18, shop/views.py:72`.
- **Record new guesses.** If you have to guess something new, add it with the next ID. If it meets the asking rule in `references/scoring.md`, stop and ask about it before going on. Otherwise mark it ASSUMED and carry on.
- **Keep IDs stable.** Never renumber or delete a guess. If a guess turns out not to matter, leave it and say so in `Why`.

## Step 8: Finish

Before saying the task is done, run this skill's checker from the project root:

```bash
python <path to this skill>/scripts/ledger.py check .guesswork/ledger.md --final
python <path to this skill>/scripts/ledger.py summary .guesswork/ledger.md
```

Use `python3` if `python` is not found. If `check` reports a problem, fix the ledger and run it again. If any guess is still OPEN, ask about it now: the task is not finished until nothing is OPEN. If Python is not available, check the same things by reading the ledger yourself.

Then draw the shareable card, using your own name (for example Claude) for `--agent`:

```bash
python <path to this skill>/scripts/render_card.py .guesswork/ledger.md -o .guesswork/card.svg --agent <your name>
```

If Python is not available, skip the card and say so.

End your reply with this block, using the summary's numbers:

```markdown
## Guesswork: done

<total> guesses: <asked> asked (<changed> changed), <assumed> assumed, 0 open.
Worth a look: <the "Worth a look" lines from the summary, if any>

Card: `.guesswork/card.svg` (opens in any browser)
Change your mind about any guess? Tell me the ID, for example "G3: last 30 days", and I'll update the code.
```

If the summary lists guesses as "Not linked to code yet", either add their `Where` or, if no code depends on them, say so in one line.

## Changing a guess later

When the user changes a guess after the work is done, for example "G3: last 30 days after all":

1. Set its Status to CHANGED and write their words in `Answer`.
2. Go to every place in its `Where` line and change the code to follow the new answer.
3. Run the project's tests, if it has any, and fix anything you broke.
4. Run the checker again, redraw the card, and reply with what changed, file by file.

## Reviewing a ledger

If the user runs `/guesswork review` or asks what was assumed, read `.guesswork/ledger.md`, run the summary, and reply with the CHANGED guesses, the "Worth a look" guesses and anything still OPEN. Check that each `Where` still points at code that uses the guess, and say if any no longer do.

## When you are unsure

- If the task is tiny and has no real guesses (for example "fix this typo"), say so in one line and just do it.
- If the user asks for the check only ("what would you assume?"), stop after step 6.
- If the task is split across several sessions, read the existing ledger first and carry on from it rather than starting a new one.
- Suggest adding `.guesswork/` to `.gitignore` the first time you create it, unless the user wants to commit the ledger.

---

*The rest of this section is `references/guess-types.md`.*

# Guess types

Twelve kinds of gap that AI agents fill with guesses. Use this list to find the guesses in a request before starting work, and to notice new ones while working.

A guess is anything the request, the code and the project's docs don't settle, where a reasonable person could choose differently. If the answer is clearly in the code or docs, it is a fact, not a guess: follow it and don't list it.

| # | Type | Typical question |
|---|---|---|
| 1 | Scope | What exactly is included? |
| 2 | Meaning of words | What does this term mean here? |
| 3 | Time and dates | Which time zone, period or format? |
| 4 | Money and numbers | Which currency, rounding or units? |
| 5 | Who can do it | Which users may see or do this? |
| 6 | Existing behaviour | Keep, change or remove what's there? |
| 7 | Data shape | Which fields, formats and empty values? |
| 8 | Scale | How much data, how often, how fast? |
| 9 | When it fails | What should happen when something goes wrong? |
| 10 | Privacy and security | What must be protected, hidden or logged? |
| 11 | Tools and dependencies | Which library, service or version? |
| 12 | Definition of done | What counts as finished? |

---

## 1. Scope

**Spot it:** words like "all", "the orders", "users", "everything", "the page", or a request that names a thing but not its edges.

**Examples:** Do archived records count? Does "the dashboard" include the mobile view? Are test accounts included?

**Usually costly when:** the result is used for money, reporting or bulk changes, or the wrong scope deletes or changes data.

## 2. Meaning of words

**Spot it:** business words that sound obvious but have local meanings: "active", "customer", "complete", "this month", "recent", "duplicate", "fast".

**Examples:** Is an "active user" someone who logged in this week or this year? Is a "customer" anyone with an account, or only someone who has paid?

**Usually costly when:** the word decides who gets charged, contacted, counted or removed.

## 3. Time and dates

**Spot it:** any date, time, period, deadline, schedule or "today".

**Examples:** UTC or local time? Calendar month or the last 30 days? Inclusive or exclusive end dates? DD/MM or MM/DD?

**Usually costly when:** results cross midnight, month end or a clock change, or when people in different time zones use them.

## 4. Money and numbers

**Spot it:** prices, totals, discounts, tax, percentages, measurements, counts.

**Examples:** Pounds or pence? Round each line or only the total? Before or after tax? Metres or feet?

**Usually costly when:** money moves, invoices are produced, or totals are compared with another system.

## 5. Who can do it

**Spot it:** new pages, buttons, endpoints, exports, admin tools, shared links.

**Examples:** Who sees the new button? Can users see each other's data? Do the existing role checks apply?

**Usually costly when:** the feature shows personal data or changes something important. Guessing too open is a security problem; too closed is just annoying.

## 6. Existing behaviour

**Spot it:** "change", "replace", "update", "fix", "clean up", or new code that touches something already in use.

**Examples:** Should the old endpoint keep working? Do existing saved settings carry over? Is the odd behaviour a bug or something people rely on?

**Usually costly when:** other teams, customers or integrations depend on the current behaviour.

## 7. Data shape

**Spot it:** imports, exports, APIs, forms, database columns, file formats.

**Examples:** Which columns, and in what order? What happens to empty or missing values? Text encoding? Headers or no headers?

**Usually costly when:** another system reads the data, or the data is stored and hard to change later.

## 8. Scale

**Spot it:** lists, searches, reports, imports, background jobs, anything that loops over data.

**Examples:** Ten rows or ten million? Run once, hourly or on every request? Is a one-second wait acceptable?

**Usually costly when:** the guess decides whether the work runs in memory, needs paging, or can block other users.

## 9. When it fails

**Spot it:** calls to other services, file or network access, payments, emails, anything that can partly succeed.

**Examples:** Retry or give up? Show an error or fail silently? Keep what succeeded or undo it all?

**Usually costly when:** a failure halfway leaves data, money or messages in an unclear state.

## 10. Privacy and security

**Spot it:** personal data, passwords, tokens, logs, uploads, sharing, third-party services.

**Examples:** Is it okay to log the email address? Can the file be shared by link? Can this data leave the country or go to an outside service?

**Usually costly when:** personal or secret data is stored, logged, shown or sent somewhere new.

## 11. Tools and dependencies

**Spot it:** a task that could use a new library, service, framework or version.

**Examples:** Add a CSV library or use the built-in one? Upgrade the framework or work around it? Which API version?

**Usually costly when:** the choice adds cost, licences, long-term maintenance, or a dependency the team has rejected before.

## 12. Definition of done

**Spot it:** every task has this one, even when nobody says it.

**Examples:** Are tests needed? Documentation? A database migration? Should it be deployed, or just merged?

**Usually costly when:** the user expects something shipped and gets a draft, or expects a draft and gets a change to production.

---

*The rest of this section is `references/ledger-format.md`.*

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

---

*The rest of this section is `references/scoring.md`.*

# Scoring guesses and deciding what to ask

The point of Guesswork is to ask the user about the few guesses that matter, and nothing else. Too many questions and people stop reading. Too few and the expensive mistakes slip through.

## 1. Score each guess

**Cost if wrong: what happens if this guess turns out to be wrong after the work is done?**

| Score | Meaning | Example |
|---|---|---|
| 3 | Data lost or wrong, money affected, a security or privacy problem, or the work must be redone | Wrong scope on a bulk delete; exposing customer data to the wrong role |
| 2 | Noticeable rework, or users are confused or annoyed | Wrong column order in an export another team imports |
| 1 | A small, quick change later | A file name, a label, a default sort order |

**Chance wrong: how likely is it that the guess is wrong?**

| Score | Meaning | Example |
|---|---|---|
| 3 | A coin toss; two choices are equally reasonable | "This month": calendar month or last 30 days? |
| 2 | A reasonable default, but nothing confirms it | Amounts without a currency sign |
| 1 | Strong evidence in the code or docs, but not stated outright | Other admin pages check the same role |

**Risk = cost if wrong × chance wrong**, from 1 to 9.

## 2. Decide what to ask

| Condition | Action | Status |
|---|---|---|
| Risk is 6 or more | Ask before starting | OPEN until answered |
| Cost if wrong is 3 and chance wrong is 2 or more | Ask before starting, even if risk is below 6 | OPEN until answered |
| Anything else | Use the default and list it | ASSUMED |

**Ask at most 5 questions at once.** If more than 5 guesses need asking, ask the 5 highest-risk ones first, use the defaults for the rest for now, and keep them OPEN.

If nothing needs asking, say so in one line and start the work. Don't ask questions just to look careful.

## 3. Ask well

Every question is phrased as **a default plus one alternative**, so the user can reply "yes" or with a short correction:

> **G1. "This month" means the calendar month so far (UK time).** Or did you mean the last 30 days?

Rules:

- Lead with the default you will use. Never ask an open question like "What do you mean by this month?"
- Give one alternative, the most likely other answer. Don't list every possibility.
- Number questions with their ledger IDs, so the user can answer "G1: last 30 days, rest fine".
- Keep each question to one or two lines.
- If the user answers only some, update those and keep the rest OPEN.
- If the user says "use your defaults" or similar, mark every OPEN guess CONFIRMED.

## 4. Re-score when you learn more

Scores aren't fixed. If later evidence makes a guess more certain (for example, you find a spec in the repo), lower its chance-wrong score and say why in `Why`. If you find that a guess affects more code than expected, raise its cost and ask about it if it now crosses the threshold.
