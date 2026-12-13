"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: uppercase and collapse multiple spaces to single spaces."""
    return " ".join(vendor.upper().split())


def _build_duplicate_set(earlier_claims: list[dict]) -> set[tuple[str, date]]:
    """Build a set of (normalized_vendor, date) pairs from earlier claims for fast lookup."""
    duplicate_set = set()
    for claim in earlier_claims:
        normalized_vendor = _normalize_vendor(claim["vendor"])
        expense_date = date.fromisoformat(claim["expense_date"])
        duplicate_set.add((normalized_vendor, expense_date))
    return duplicate_set


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Parse and prepare data
    expense_date = date.fromisoformat(claim["expense_date"])
    meal_limit = rules["meal_limit"].get(claim["grade"])
    max_age_days = rules["max_age_days"]
    duplicate_set = _build_duplicate_set(earlier_claims)
    checks = []

    # FIN-001: Check meal limit
    fin001_passed = meal_limit is not None and claim["amount"] <= meal_limit
    if meal_limit is not None:
        checked_desc = f"amount ₹{claim['amount']:,.2f} against limit ₹{meal_limit:,.2f} for grade {claim['grade']}"
    else:
        checked_desc = f"amount ₹{claim['amount']:,.2f}, no limit known for grade '{claim['grade']}'"
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_desc,
        "passed": fin001_passed
    })

    # FIN-003: Check deadline
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    checks.append({
        "rule_id": "FIN-003",
        "name": "Claim filed within deadline",
        "checked": f"expense date {expense_date} is {age_days} days old, max allowed {max_age_days} days",
        "passed": fin003_passed
    })

    # FIN-008: Check for duplicate
    normalized_vendor = _normalize_vendor(claim["vendor"])
    lookup_key = (normalized_vendor, expense_date)
    fin008_passed = lookup_key not in duplicate_set
    if fin008_passed:
        checked_desc = f"vendor '{claim['vendor']}' on {expense_date} not found in earlier claims"
    else:
        checked_desc = f"vendor '{claim['vendor']}' on {expense_date} matches an earlier claim"
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": checked_desc,
        "passed": fin008_passed
    })

    # Decide based on results
    if not checks[2]["passed"]:  # FIN-008 duplicate takes precedence
        decision = "refused"
        decided_by = "FIN-008"
    elif not checks[1]["passed"]:  # FIN-003 deadline
        decision = "refused"
        decided_by = "FIN-003"
    elif all(c["passed"] for c in checks):  # All three pass
        decision = "approved"
        decided_by = "AUTO-001"
    else:  # FIN-001 failed or any unclear case
        decision = "manager_review"
        decided_by = ""

    return {"decision": decision, "decided_by": decided_by, "checks": checks}
