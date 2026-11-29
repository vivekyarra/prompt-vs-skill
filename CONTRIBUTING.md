# Contributing to Handoff

Thank you for your interest in Handoff. Contributions are welcome: bug reports, new app stacks, grader checks, skills and documentation.

## Quick start

```bash
git clone https://github.com/vivekyarra/prompt-vs-skill
cd prompt-vs-skill
pip install playwright==1.63.0 mitmproxy requests flagsmith flask pytest pyyaml ruff
python -m playwright install chromium
pytest runner/tests tests analysis -q   # unit tests
pytest grader -m grader -q              # grader self-tests (Linux, macOS or WSL)
```

Setup details are in [docs/setup.md](docs/setup.md). The design is in [docs/architecture.md](docs/architecture.md).

## How to contribute

1. Open an issue that describes the change, or comment on an existing one.
2. Create a branch from `main`.
3. Make the change and add or update tests.
4. Run the tests and `ruff check .`.
5. Open a pull request to `main`. CI must pass before a merge.

## Good first contributions

- **A new app stack.** Add an app under `apps/` and its install, test and start steps in the grader.
- **A new grader check.** Add the check, and a fixture under `apps/broken/` that fails only that check.
- **A new handoff.** Add a skill under `skill/` and run it as an arm of a Flagsmith experiment.
- **Another model.** Run the three-arm experiment on a model of your choice and share the results.

## Rules for experiment data

- `EXPERIMENT.md` is append-only. Add an amendment at the end; do not edit earlier text.
- Trial records in `data/` come only from real runs of the `trials` workflow. Do not edit them by hand.
- Numbers in the README must come from the committed data. `python scripts/check_readme_numbers.py` checks this.

## Code style

Python 3.12, formatted and linted with `ruff`. Keep functions small and name things for what they do.

## License

By contributing, you agree that your contributions are licensed under the [MIT License](LICENSE).
