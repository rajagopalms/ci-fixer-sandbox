# Instructions for AI agents

This repository is a sandbox for an AI agent that proposes fixes for failed
CI runs. A person reviews and merges every pull request. Nothing you do is
merged without that review, so explain your change clearly.

## Project

- `shop/pricing.py`: price, discount and GST calculations, and rupee formatting.
- `tests/test_pricing.py`: pytest tests. They describe the intended behaviour.
- `.github/workflows/ci.yml`: the CI checks (lint, format, tests).
- `.github/workflows/ci-fixer.yml` and `tools/ci_fixer.py`: the automation
  that asks you for a fix when CI fails. Not yours to change.

## Commands

Run all three before you finish. They are exactly what CI runs.

```
pip install -r requirements-dev.txt
ruff check .
ruff format --check .
python -m pytest -v
```

## Rules

- Keep changes small and focused on the task. No unrelated refactors.
- Money is `Decimal`, never `float`. Round with `to_money`.
- Never edit anything under `.github/` or `tools/`. Never add secrets, tokens
  or real customer data.
- Never delete, skip or weaken a test to make CI pass. If you believe a test
  itself is wrong, say so in the pull request and explain why.
- Never merge a pull request or enable auto-merge.

## Fixing a failed CI run

Use the `ci-failure-fix` skill in `.github/skills/ci-failure-fix/SKILL.md`.
