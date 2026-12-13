# Module 4: Execution plan

## File to change

**`claim_rules.py`** - Add implementation to the `decide_claim()` function

This is the only file I will modify. The locked test file `tests/test_module4.py` and all given files remain unchanged.

## Implementation order

### 1. Helper function: normalize vendor name
Create a helper function `_normalize_vendor(vendor: str) -> str` that converts the vendor name to uppercase and collapses multiple consecutive spaces to single spaces. This ensures consistent matching for duplicate detection.

### 2. Helper function: build duplicate set
Create a helper function `_build_duplicate_set(earlier_claims: list[dict]) -> set[tuple[str, date]]` that processes the earlier claims list once, normalizing each vendor and pairing it with its expense date.

### 3. Main function: decide_claim
Fill in the `decide_claim()` function with these steps:

**a. Parse and prepare data**
- Parse the expense_date string to a `datetime.date` object
- Get the meal limit for the employee's grade from `rules["meal_limit"]`
- Build the duplicate set from `earlier_claims`

**b. Check FIN-001: meal limit**
- Compare claim amount to the grade's meal limit
- Record the check with what was compared
- Mark passed as True if the limit exists and amount is at or under the limit

**c. Check FIN-003: deadline**
- Calculate days old: `(today - expense_date).days`
- Compare to `rules["max_age_days"]`
- Record the check with what was compared
- Mark passed as True if days old is at most max_age_days

**d. Check FIN-008: duplicate**
- Normalize the claim's vendor and pair with its expense date
- Look up the pair in the duplicate set
- Record the check with what was compared
- Mark passed as True if not found in the set

**e. Decide based on results**
- If FIN-008 failed: return refused with decided_by "FIN-008"
- Else if FIN-003 failed: return refused with decided_by "FIN-003"
- Else if all three passed: return approved with decided_by "AUTO-001"
- Otherwise: return manager_review with decided_by ""

**f. Return the result**
- Dict with decision, decided_by, and checks list

## Tests to run

1. **`uv run pytest tests/test_module4.py`** - All 11 locked tests must pass
2. **`uv run pytest`** - All tests including earlier modules must pass
3. **`uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`** - Integration test, should show approved (AUTO-001)
4. **`uv run check.py`** - Code quality checks must all pass

## What I will NOT do

- Change any other files (the given files work and are locked)
- Add AI calls, file I/O, database queries, or system clock access to `decide_claim()`
- Change the test file `tests/test_module4.py`
- Add extra features beyond the three rules described in the docstring

## Unit of work

This is one unit of work: implementing `decide_claim()` with its two helper functions. The function is about 60-80 lines total (helpers ~15 lines, main function ~50 lines).
