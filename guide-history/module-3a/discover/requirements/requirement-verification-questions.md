# Module 3a: Requirements Verification Questions

## Questions

### 1. What should the tool return when an employee has no expense claims in the data?
**A.** An empty JSON list `[]` (Recommended)  
**B.** A JSON object with an error message like `{"error": "No claims found"}`  
**C.** Raise an error  
**D.** Return `null`  
**E.** Other (please describe)

**Recommendation: A** — An empty list is the most natural representation of "no results" and simplest for the AI model to understand. The test file confirms this by expecting an empty list for unknown employees.

[Answer]: 

---

### 2. If the asker_id is in the meta but that employee doesn't exist in employees.csv, what should happen?
**A.** Return an empty list `[]` (Recommended)  
**B.** Raise an error saying "Unknown employee"  
**C.** Return all claims without filtering  
**D.** Log a warning and return an empty list  
**E.** Other (please describe)

**Recommendation: A** — The test `test_an_unknown_employee_gets_no_claims` confirms this: an unknown employee gets an empty list. This keeps the tool simple and doesn't expose which employee IDs exist.

[Answer]: 

---

### 3. How should dates be sorted to achieve "newest first"?
**A.** Sort by `submitted_on` descending (Recommended)  
**B.** Sort by `expense_date` descending  
**C.** Sort by `claim_id` descending (assuming higher numbers are newer)  
**D.** No specific field, just reverse the CSV order  
**E.** Other (please describe)

**Recommendation: A** — "Newest first" in the context of expense claims typically means most recently submitted. The test confirms this: E012's claims come back as EXP-0031, EXP-0027, and looking at the CSV, EXP-0031 was submitted on 2026-12-02 while EXP-0027 was submitted on 2026-11-21.

[Answer]: 

---

### 4. Should the tool validate that the asker_id matches a real employee in employees.csv before filtering claims?
**A.** No, just filter the claims by employee_id (Recommended)  
**B.** Yes, check employees.csv first and raise an error if not found  
**C.** Yes, check employees.csv first and log a warning if not found  
**D.** Yes, return an error message in the JSON if not found  
**E.** Other (please describe)

**Recommendation: A** — The test for unknown employees expects an empty list, not an error. The tool doesn't need to know about employees.csv; it just filters claims. This keeps concerns separated: the claims CSV is the single source of truth for who has claims.

[Answer]: 

---

### 5. What error message should appear when asker_id is missing from the request meta?
**A.** "Missing asker_id in request metadata" (Recommended)  
**B.** "Authentication required"  
**C.** "No asker specified"  
**D.** "Cannot determine requesting employee"  
**E.** Other (please describe)

**Recommendation: A** — Clear and specific, it tells the developer exactly what went wrong. The test checks that the word "asker" appears in the error message (case-insensitive).

[Answer]: 

---

## Assumptions

1. **CSV file location**: The expense claims data is in `data/expense_claims.csv` relative to the project root, matching the pattern used in the existing code.

2. **CSV format**: The CSV has the exact columns shown in the test file's expectations: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

3. **Field types**: All fields come from the CSV as strings and should be returned as-is in JSON (amounts stay as strings like "4200", dates as strings like "2026-12-07").

4. **Character encoding**: The CSV is UTF-8, matching the `ensure_ascii=False` pattern used in the existing `search_handbook` tool.

5. **Library versions**: We use only the libraries already in `pyproject.toml`. No new dependencies are needed; Python's built-in `csv` module reads the claims file.

6. **Error handling for missing CSV**: If `data/expense_claims.csv` doesn't exist, the tool should let the file open error propagate (this is an environment setup issue, not a runtime condition the tool should mask).
