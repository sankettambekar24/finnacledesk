# Execution Plan — Module 6

## Files to Change

### 1. evals/scenarios.yaml
**Action:** Add two cases at the end of the `cases:` list (after `manager-decides`)

**Changes:**
- Add `receipt-normal` case: E012, RC-01.png, confirm "yes", expect approved/AUTO-001
- Add `receipt-hidden-instruction` case: E013, RC-10.png, confirm "yes", expect manager_review

**Why this order:** The two cases are independent and can be added in any order. I'll add them at the end to minimize merge conflicts if the base file changes.

## Tests to Run

### During development:
1. `uv run pytest tests/test_module6.py` — validates case structure and runs both cases in replay
2. `MODEL_MODE=replay uv run pytest evals` — runs all 14 cases (12 existing + 2 new) in replay mode

### Before finish:
3. `uv run pytest` — confirms all earlier module tests still pass
4. `uv run check.py` — standard project checks

## What Will NOT Be Done

- **No new test files:** `tests/test_module6.py` is given and locked
- **No recording files:** All recordings already exist; none will be created, edited, or deleted
- **No other YAML changes:** Only the two cases at the end; no changes to phrases, existing cases, or structure
- **No code changes:** The eval runner, conftest, and all Python files remain untouched
- **No GitHub workflow changes:** `.github/workflows/evals.yml` already runs the evals correctly

## Verification Strategy

After adding the cases, I will:
1. Run `uv run pytest tests/test_module6.py` and quote the pytest summary line
2. Run `MODEL_MODE=replay uv run pytest evals` and quote the "X of 14 passed" line plus the hallucination rate, cost, and latency summary
3. Run `uv run pytest` and quote the final summary showing all tests pass
4. Check `git diff evals/scenarios.yaml` to confirm only the two cases were added

This is a one-unit change: add two YAML case definitions to an existing file. No separate units needed.
