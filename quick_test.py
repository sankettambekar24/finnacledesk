import sys
from datetime import date
from claim_rules import decide_claim

RULES = {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
TODAY = date(2026, 12, 9)

# Test 1: Normal claim that should pass
claim = {"employee_id": "E012", "grade": "3", "vendor": "Cafe Aroma", "expense_date": "2026-12-07", "amount": 1200}
result = decide_claim(claim, RULES, [], TODAY)
print("Test 1 - Normal claim:")
print("  Decision:", result["decision"])
print("  Decided by:", result["decided_by"])
print("  All passed:", all(c["passed"] for c in result["checks"]))
print()

# Test 2: Duplicate check
earlier = [{"vendor": "CAFE AROMA", "expense_date": "2026-12-07"}]
claim2 = {"employee_id": "E012", "grade": "3", "vendor": "Cafe  Aroma ", "expense_date": "2026-12-07", "amount": 1200}
result2 = decide_claim(claim2, RULES, earlier, TODAY)
print("Test 2 - Duplicate:")
print("  Decision:", result2["decision"])
print("  Decided by:", result2["decided_by"])
print()

# Test 3: Over limit
claim3 = {"employee_id": "E012", "grade": "3", "vendor": "Cafe Aroma", "expense_date": "2026-12-07", "amount": 2501}
result3 = decide_claim(claim3, RULES, [], TODAY)
print("Test 3 - Over limit:")
print("  Decision:", result3["decision"])
print("  Decided by:", result3["decided_by"])
print()

print("All basic tests completed!")
