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
