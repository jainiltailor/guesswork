# Guesswork

See every guess your AI made, before it costs you.

When you give an AI coding agent a task, it fills the gaps with guesses: which time zone, who can see the button, what happens to cancelled orders. Most are fine. A few are expensive, and you only find out after the work is done.

Guesswork is an AI skill that makes those guesses visible:

1. **Before the work:** the AI lists the guesses it's about to rely on, ranked by what it would cost if they were wrong, each with the default it will use. You only check the risky ones.
2. **During the work:** every new guess goes into a ledger, linked to the code that depends on it.
3. **At the end:** nothing is finished until every guess is confirmed, changed or knowingly assumed.

> **Early days:** this repo defines the ledger format so far. The installable skill arrives later this week.

## The ledger

Guesses live in `.guesswork/ledger.md`, in plain Markdown that you can read and edit. See the [format](skills/guesswork/references/ledger-format.md) and a [worked example](examples/ledger-example.md), where the AI asked about only two of its six guesses, and both turned out to be wrong.

## Roadmap

- [x] Ledger format and example
- [x] [Guide to 12 common guess types](skills/guesswork/references/guess-types.md) and [how to score them](skills/guesswork/references/scoring.md)
- [ ] Installable skill: check guesses before the work starts
- [ ] Track guesses during and after the work
- [ ] Shareable guesswork card
- [ ] Tests, CI and demo

## Licence

[MIT](LICENSE)
