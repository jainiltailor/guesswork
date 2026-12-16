# Changelog

All notable changes to Guesswork are listed here. Versions follow [Semantic Versioning](https://semver.org).

## [1.0.0] - 2026-12-16

### Added
- Full README with the asking rules, ledger format, a comparison with similar skills, safety notes and FAQ
- Contributing guide and an issue template for sharing results
- Live ledger: while working, the skill links each guess to the code that uses it and records new guesses as they come up
- Finish check: the task isn't done until no guess is open, with a short summary of what was asked, changed and assumed
- Change a guess later ("G3: last 30 days") and the skill updates every place that depends on it
- `/guesswork review` to look back at a ledger
- `ledger.py`: checks a ledger's format and summarises it (plain Python, no packages)
- Shareable card: `render_card.py` draws `.guesswork/card.svg`, showing every guess by status and the ones you caught
- 38 tests for the ledger checker, the card and the skill files, run by GitHub Actions on every pull request
- A demo from a real run, where Guesswork found two gaps that weren't in the request

## [0.1.0] - 2026-12-16

### Added
- The `guesswork` skill: before starting a task, lists the guesses it would make, ranks them by the cost of being wrong, asks only about the risky ones and records them all in `.guesswork/ledger.md`
- Ledger format, with a worked example
- Guide to 12 common guess types, and the rules for scoring them and deciding what to ask
