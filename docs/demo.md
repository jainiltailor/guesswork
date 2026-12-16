# Demo: a vague task, caught

A real run of Guesswork in Claude Code on 16 December 2026, unedited apart from formatting.

## The task

The project was the [demo shop from 3am](https://github.com/jainiltailor/3am/tree/main/examples/demo-shop): a small Python shop with checkout, stock and a fake payment provider.

```text
/guesswork add a function that exports this month's orders as a CSV file
```

It sounds simple. It isn't: the shop doesn't store its orders anywhere, and orders have no date. An agent working without Guesswork has to invent both, quietly.

## What Guesswork asked

```text
Guesswork: 12 guesses, 4 need you

G1. The function takes a list of orders you pass in, with no order store added.
    Or should checkout save each order to a new store that the export reads from?
    (Right now the shop keeps no record of its orders.)

G2. Order gets a new placed_at field, a UTC time set by checkout.
    Or do orders already get a date somewhere outside this code?

G3. "This month" is the current calendar month so far, in UTC.
    Or the last 30 days?

G4. Totals are written in pounds with two decimals, for example 44.00.
    Or as whole pence, for example 4400, as the code stores them?
```

The other 8 guesses were low risk, so it used its defaults and listed them in the ledger instead of asking.

## Why these four

| Guess | Type | Why it matters |
|---|---|---|
| G1 | Scope | Decides whether the change is one new function or a new storage layer touching checkout |
| G2 | Data shape | Without a date, "this month" can't be worked out at all |
| G3 | Time and dates | Calendar month and last 30 days give different totals, which matters for finance |
| G4 | Money and numbers | Another system importing the file would read 44.00 and 4400 very differently |

G1 and G2 are the interesting ones. Neither was in the request: Guesswork found them by reading the code and noticing what wasn't there.

## Try it yourself

```bash
git clone https://github.com/jainiltailor/3am.git
cd 3am/examples/demo-shop
```

Install Guesswork (see the [README](../README.md#install)), start a new Claude Code session in that folder, and run the same task. Your guesses may be worded differently, but G1 and G2 should come up.
