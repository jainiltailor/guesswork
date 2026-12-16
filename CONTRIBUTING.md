# Contributing to Guesswork

Thanks for helping. The most useful contributions are:

- **Results from real tasks,** especially guesses it missed or asked about needlessly. Use the [result issue template](https://github.com/jainiltailor/guesswork/issues/new?template=result.md).
- **Better guess types or examples** in [guess-types.md](skills/guesswork/references/guess-types.md).
- **Clearer wording** for questions and defaults in [scoring.md](skills/guesswork/references/scoring.md).

## How the repo is organised

```text
skills/guesswork/
├── SKILL.md            # the instructions your coding agent follows
├── references/         # ledger format, guess types, scoring rules
└── scripts/            # ledger checker and card renderer (plain Python)
examples/               # a worked ledger
tests/                  # tests for the scripts and skill files
docs/                   # example card and demo
```

## Making a change

1. Fork the repo and create a branch, for example `docs/new-guess-type` or `fix/card-wrapping`.
2. Run the tests (Python 3.8 or newer, nothing to install):

   ```bash
   python -m unittest discover -s tests
   ```

3. If you changed `SKILL.md` or a reference file, try `/guesswork` on a real task and say in your pull request what it asked.
4. Use clear commit messages such as `feat: ...`, `fix: ...` or `docs: ...`.

## Ground rules

- Keep the scripts free of third-party packages and network access.
- Keep the ledger format backwards compatible: existing ledgers must still pass `ledger.py check`.
- Keep the skill's promise: nothing outside `.guesswork/` changes before risky guesses are answered.
