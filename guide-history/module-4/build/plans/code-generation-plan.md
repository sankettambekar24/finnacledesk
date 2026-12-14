# Module 4: Code generation plan

## File: claim_rules.py

### Step 1: Add helper function `_normalize_vendor`
- [x] Write `_normalize_vendor(vendor: str) -> str` above `decide_claim()`
- [x] Convert vendor to uppercase with `.upper()`
- [x] Split by whitespace and rejoin with single spaces to collapse multiple spaces
- [x] Return the normalized string

### Step 2: Add helper function `_build_duplicate_set`
- [x] Write `_build_duplicate_set(earlier_claims: list[dict]) -> set[tuple[str, date]]` above `decide_claim()`
- [x] Create empty set
- [x] Loop through each claim in `earlier_claims`
- [x] For each claim: normalize the vendor, parse the expense_date string to a date, add `(normalized_vendor, date)` tuple to the set
- [x] Return the set

### Step 3: Parse and prepare data in `decide_claim()`
- [x] Parse `claim["expense_date"]` to a date object using `date.fromisoformat()`
- [x] Get `meal_limit` from `rules["meal_limit"].get(claim["grade"])` (returns None if grade not found)
- [x] Get `max_age_days` from `rules["max_age_days"]`
- [x] Build duplicate set by calling `_build_duplicate_set(earlier_claims)`
- [x] Initialize empty `checks` list

### Step 4: Implement FIN-001 meal limit check
- [x] Determine if check passed: `meal_limit is not None and claim["amount"] <= meal_limit`
- [x] Build human-readable `checked` description including amount, limit (or "no limit"), and grade
- [x] Create check dict with rule_id "FIN-001", name "Meal limit for grade", checked description, and passed boolean
- [x] Append to `checks` list

### Step 5: Implement FIN-003 deadline check
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Determine if check passed: `age <= max_age_days`
- [x] Build human-readable `checked` description including expense date, age in days, and max allowed
- [x] Create check dict with rule_id "FIN-003", name "Claim filed within deadline", checked description, and passed boolean
- [x] Append to `checks` list

### Step 6: Implement FIN-008 duplicate check
- [x] Normalize the claim's vendor with `_normalize_vendor(claim["vendor"])`
- [x] Create lookup key: `(normalized_vendor, expense_date)`
- [x] Determine if check passed: `lookup_key not in duplicate_set`
- [x] Build human-readable `checked` description including vendor, date, and whether found in earlier claims
- [x] Create check dict with rule_id "FIN-008", name "Not a duplicate", checked description, and passed boolean
- [x] Append to `checks` list

### Step 7: Implement decision logic
- [x] Check if FIN-008 failed (duplicates): `if not checks[2]["passed"]`: return refused, decided_by "FIN-008"
- [x] Check if FIN-003 failed (deadline): `elif not checks[1]["passed"]`: return refused, decided_by "FIN-003"
- [x] Check if all three passed: `elif all(c["passed"] for c in checks)`: return approved, decided_by "AUTO-001"
- [x] Otherwise: return manager_review, decided_by ""

### Step 8: Return result dict
- [x] Return dict with keys: decision, decided_by, checks

### Step 9: Remove the NotImplementedError line
- [x] Delete the `raise NotImplementedError(...)` line from the original stub

## Verification steps after coding

### Step 10: Run module 4 tests
- [x] Execute `uv run pytest tests/test_module4.py`
- [x] Verify all 11 tests pass

### Step 11: Run full test suite
- [ ] Execute `uv run pytest`
- [ ] Verify all tests pass including earlier modules

### Step 12: Integration test with RC-14
- [ ] Execute `uv run ask.py --receipt receipts/RC-14.png --as E012`
- [ ] Execute `uv run ask.py "Yes, file it" --as E012`
- [ ] Verify response shows "Approved automatically (AUTO-001)"

### Step 13: Run code quality checks
- [ ] Execute `uv run check.py`
- [ ] Verify all checks pass
