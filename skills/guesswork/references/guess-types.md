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
