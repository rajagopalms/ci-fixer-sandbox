# ci-fixer-sandbox

Sandbox for experimenting with an AI agent that proposes CI fixes. Humans review and merge.

When CI fails on a pull request, a workflow gathers the failure and the
GitHub Copilot cloud agent opens a fix PR into that branch. A person approves
the fix's CI run, reviews it and merges it. Nothing merges automatically.

```mermaid
flowchart TD
    A[Developer opens PR into main] --> B{CI checks}
    B -- pass --> M[Person merges PR]
    B -- fail --> C[Merge blocked]
    C --> D[CI fixer: failed step + key log lines]
    D -- token set --> E[Starts Copilot via API]
    D -- no token --> F[Comments a ready prompt on the PR]
    F -- person pastes into Copilot Autopilot --> G
    E --> G[Copilot opens fix PR on ci-fix/pr-N]
    G --> H[Person approves CI, reviews, merges fix]
    H --> B
```

## What's in the repository

| Path | What it is |
| --- | --- |
| `shop/pricing.py`, `tests/test_pricing.py` | Sample app (discounts, GST, rupee formatting) and its tests: the code that gets broken on purpose |
| `.github/workflows/ci.yml` | CI: one job `checks` with Lint, Format and Tests steps. Required to merge into `main` |
| `.github/workflows/ci-fixer.yml`, `tools/ci_fixer.py` | The fixer: runs after a failed CI run on a PR into `main` |
| `tests/test_ci_fixer.py` | Offline tests for the fixer (log extraction, masking, skip rules, prompt and comment) |
| `AGENTS.md` | Rules for any agent working here: commands, conventions, what it must never touch |
| `.github/skills/ci-failure-fix/SKILL.md` | The procedure Copilot follows to fix a CI failure, and the PR format |
| `.github/workflows/copilot-setup-steps.yml` | Prepares the agent's machine with Python and the dev tools |

## Guardrails

- **Ruleset on `main`:** pull request required, `checks` must pass, no force push or deletion, no bypass.
- **Auto-merge off.** A person clicks merge every time.
- **Workflow approval:** CI on commits pushed by Copilot waits until a person approves it.
- **Trusted code only:** the fixer runs from the default branch (`workflow_run`), so a PR cannot change it.
- **Loop guard:** no proposals for fix PRs (they target the feature branch), `ci-fix/` branches,
  forks, a commit already handled, or more than 3 per PR.
- **Facts, not logs:** at most 25 key lines reach the prompt, token-shaped strings masked, labelled as data.
- **Agent rules:** never edit `.github/` or `tools/`, never delete or weaken a test, never merge.

## Two modes

| Plan | How Copilot starts | Setup |
| --- | --- | --- |
| Copilot Free or Pro | A person pastes the prompt from the fixer's PR comment into github.com/copilot (Autopilot) | Nothing |
| Copilot Business or Enterprise | The fixer calls the agent tasks API and comments the session link | Repository secret `COPILOT_AGENT_TOKEN`: a fine-grained token with "Agent tasks" read and write, owned by an account with a Copilot seat |

If the API call fails, the fixer falls back to the paste-ready prompt.

## Try it

1. Branch off `main` and break something: an unused import, or a wrong change to the code under test.
2. Open a PR into `main`. CI fails and the merge is blocked.
3. Wait for the **CI failed: fix proposal** comment, then start Copilot with its prompt.
4. On the fix PR: approve its workflows, check the diff, and merge it into your branch.
5. Your PR reruns CI. When it is green, merge it.

## Run the checks locally

```
python -m venv .venv
.venv\Scripts\activate          # Windows; use source .venv/bin/activate elsewhere
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m ruff format --check .
python -m pytest -v
```

## Known gap

In one test run the agent could not install the dev tools in its session, so it skipped lint and
tests and said so in the PR. The required CI check still ran both. Check the Copilot session's tool
permissions and the setup steps before relying on the agent's own verification.
