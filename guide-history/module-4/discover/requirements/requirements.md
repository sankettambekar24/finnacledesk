# Module 4: Requirements

## Goal
Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate expense claims using three business rules, with no AI calls, file access, or database queries. The function must be pure and testable, receiving all data as arguments.

## Functional requirements

### FR1: Check meal limit by grade (FIN-001)
The claim amount must be at or below the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500 respectively from the rule card. If the grade has no known limit, or if the amount exceeds the limit, the check fails.

**Test:** A claim for ₹2,500 by a grade 3 employee passes. A claim for ₹2,501 fails. A claim with an empty grade or unknown grade fails.

### FR2: Check 30-day deadline (FIN-003)
The expense date must be at most 30 days before today (30 days passes, 31 days fails). Dates are compared as `datetime.date` objects, never as strings.

**Test:** With today as 2026-12-09, an expense dated 2026-11-09 (exactly 30 days old) passes. An expense dated 2026-11-08 (31 days old) is refused with decided_by "FIN-003".

### FR3: Detect duplicates (FIN-008)
A claim is a duplicate if an earlier claim from the same employee has the same vendor and expense date. Vendor matching ignores capitalization and collapses multiple consecutive spaces to single spaces before comparison. Build a set of `(normalized_vendor, date)` pairs once from `earlier_claims` for fast lookup.

**Test:** "Cafe  Aroma" on 2026-12-07 matches "CAFE AROMA" on 2026-12-07 (duplicate). "Cafe Aroma" on 2026-12-07 does not match "Cafe Aroma" on 2026-12-02 (different dates).

### FR4: Return the decision and audit trail
Return a dict with:
- `decision`: "approved", "refused", or "manager_review"
- `decided_by`: "AUTO-001" if approved, "FIN-008" or "FIN-003" if refused, "" if manager review
- `checks`: a list of three check dicts, one per rule, in order (FIN-001, FIN-003, FIN-008)

Each check has:
- `rule_id`: the rule identifier
- `name`: a short rule name
- `checked`: a human-readable description of what was compared (e.g., "amount ₹2,500 against limit ₹2,500 for grade 3")
- `passed`: True or False

**Test:** All three checks are recorded even if the claim is refused. The `checked` field is always truthy and meaningful.

### FR5: Decision logic
- If FIN-008 fails (duplicate), refuse with decided_by "FIN-008" (duplicates take precedence over other failures)
- Else if FIN-003 fails (past deadline), refuse with decided_by "FIN-003"
- Else if all three rules pass, approve with decided_by "AUTO-001"
- Otherwise (FIN-001 fails, no known limit, or any unclear case), manager_review with decided_by ""

**Test:** A claim that is both a duplicate and late is refused under FIN-008. A claim over the meal limit goes to manager review, never to approval.

## Guardrails

### GR1: No external dependencies
`decide_claim()` must not call AI models, read files, query databases, or check the system clock. Everything it needs arrives as arguments. This makes the function deterministic, testable with no setup, and immune to prompt injection.

**Enforced by:** Function signature and code review. The locked tests run with no API key, no database connection, and isolated test data.

### GR2: Fail safe to manager review
Any case that is not clearly approvable must return "manager_review", never "approved". This includes amounts over the limit, grades with no known limit, or any unexpected data. Only claims that explicitly pass all three rules are approved.

**Enforced by:** Decision logic checks. The tests verify that borderline cases (₹2,501 for grade 3, empty grade) go to manager review.

### GR3: Vendor normalization is consistent
Normalizing vendors to uppercase and collapsing spaces must work the same way for the duplicate set and for each lookup. The normalization is defined once and applied to both paths.

**Enforced by:** A single normalization function used when building the set and when checking membership. The test `test_a_duplicate_is_refused_by_fin_008` confirms matching works across different capitalizations and spacing.

## Testing approach

- **Unit tests:** `tests/test_module4.py` (locked) exercises all three rules, edge cases (exactly at the limit, exactly 30 days old), decision precedence (duplicate wins over late), and audit trail completeness.
- **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` files a claim and confirms automatic approval (AUTO-001).
- **Regression:** `uv run pytest` confirms earlier modules still pass.
- **Code quality:** `uv run check.py` verifies style and type hints.
