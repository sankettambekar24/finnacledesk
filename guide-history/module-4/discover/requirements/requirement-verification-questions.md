# Module 4: Requirement verification questions

Please answer each question by writing your choice (A, B, C, D, or Other) on the `[Answer]:` line.

## Question 1: Duplicate check - same vendor, different amounts
An employee has an earlier claim for "Cafe Aroma" on 2026-12-07 for ₹1,200. They submit a new claim for "CAFE AROMA" on the same date but for ₹1,500. Is this a duplicate?

A. Yes, refused by FIN-008 (same vendor and date, amount doesn't matter)  
B. No, approved if other rules pass (different amounts mean different receipts)  
C. Manager review (suspicious but not clearly a duplicate)  
D. Ask the employee to explain the difference  
Other (please describe):

**Recommended: A** - The docstring says duplicates are "same vendor and date" with no mention of amount. Two receipts from one vendor on one day would be two separate claims, not a resubmission of the same receipt.

[Answer]:A

---

## Question 2: Vendor normalization - punctuation and multiple spaces
Which of these vendor names should match "Cafe Aroma"?

A. Only "CAFE AROMA" and "cafe aroma" (capitals don't matter, spacing must match)  
B. "CAFE  AROMA" with two spaces, "Cafe    Aroma" with many spaces, "CAFEAROMA" with no space (all whitespace variations)  
C. "Cafe  Aroma" with extra spaces but not "CAFEAROMA" (normalize spaces to single spaces, but keep at least one)  
D. Exact match only after lowercasing (one normalization step)  
Other (please describe):

**Recommended: C** - The docstring says "ignoring capitals and extra spaces". Extra spaces means multiple consecutive spaces, not all spaces. "Cafe  Aroma" becomes "cafe aroma" after normalization.

[Answer]:: "Change both names to capitals and remove extra spaces before comparing them. Build a set of (vendor, date) pairs once from the earlier claims, and look each new claim up in it."

---

## Question 3: Date comparison - exactly 30 days old
If today is 2026-12-09 and the expense date is 2026-11-09, the claim is exactly 30 days old. Does it pass FIN-003?

A. Yes, 30 days passes (the docstring says "at most max_age_days old")  
B. No, 30 days is too old (only 0-29 days pass)  
C. Manager review (edge case)  
D. Check the rule card for clarification  
Other (please describe):

**Recommended: A** - The docstring says "at most max_age_days old passes (30 days passes, 31 fails)" which is explicit.

[Answer]:"Yes, record all three checks. If a claim is both a duplicate and late, refuse it under FIN-008."

---

## Question 4: Multiple rule failures - which decided_by wins?
A claim is both a duplicate (FIN-008) and past the 30-day deadline (FIN-003). Which rule is recorded in `decided_by`?

A. FIN-008 (duplicates are checked first, refuse immediately)  
B. FIN-003 (deadline is more important)  
C. Both rules, separated by a comma  
D. The first rule that failed in document order  
Other (please describe):

**Recommended: A** - The docstring says "refused if a duplicate, else ... if past the deadline", and the test `test_a_duplicate_wins_over_the_deadline` confirms FIN-008 takes precedence.

[Answer]:A

---

## Question 5: Grade with no meal limit - what happens?
An employee has grade "4" but the rule card only has limits for grades 1, 2, and 3. What decision does `decide_claim()` return?

A. Manager review with decided_by "" (anything not clearly fine goes to manager review)  
B. Refused with decided_by "FIN-001" (no limit means the rule fails)  
C. Approved with decided_by "AUTO-001" (assume a high default limit)  
D. Raise an error (invalid grade)  
Other (please describe):

**Recommended: A** - The docstring and test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirm this. No known limit is not clearly fine.

[Answer]:A

---

## Question 6: Check structure - what goes in the "checked" field?
Each check must record what was compared. For the meal limit check, what should `checked` contain?

A. Just the amount: "2500"  
B. The comparison: "2500 <= 2500"  
C. A description: "amount ₹2,500 against limit ₹2,500 for grade 3"  
D. The rule text from the handbook  
Other (please describe):

**Recommended: C** - The test `test_each_check_says_what_was_compared` requires `check["checked"]` to be truthy and meaningful. A human-readable description of what was compared is clearest for auditing.

[Answer]:C

---

## Assumptions

Based on the code and tests, I'm assuming:

1. **Vendor normalization is case-insensitive and collapses multiple spaces to one:** "Cafe  Aroma" matches "CAFE AROMA" after both are lowercased and spaces normalized.

2. **Date comparison uses datetime.date arithmetic:** To check if a claim is at most 30 days old, I'll compute `(today - expense_date).days <= 30`.

3. **The three rules are checked in order (FIN-001, FIN-003, FIN-008) but all three are always run:** Even if the meal limit fails, all checks still run and appear in the checks list. The decision logic then looks at which failed and returns the appropriate decision.

4. **The checks list always has three entries, one per rule, in order:** Even if the claim is refused early, all three checks are recorded so the audit trail is complete.

5. **Empty grade (empty string "") is treated as "no known limit":** The test `test_no_known_limit_for_the_grade` uses `grade=""`.

6. **expense_date is a string in YYYY-MM-DD format in the claim dict:** I'll parse it to a date object using `datetime.date.fromisoformat()`.

Please confirm these assumptions or let me know what I should change.
