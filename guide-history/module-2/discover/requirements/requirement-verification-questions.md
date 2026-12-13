# Requirements Verification Questions - Module 2

## Question 1: How should split_into_rules() handle edge cases in the markdown?
If the handbook has text before the first rule heading, or trailing text after the last rule, should we:
- **A) Ignore text before first rule and after last rule** (recommended - only rules have IDs)
- B) Include pre-rule text in the first rule
- C) Create a separate "introduction" passage
- D) Other (please describe)

**Recommended:** A
**Reason:** The test expects exactly 12 rules matching the pattern. Text without a rule ID isn't a rule.

[Answer]: 

---

## Question 2: What should search() return when the index is empty or query fails?
If open_collection() or the query fails, should search():
- **A) Return an empty list []** (recommended - handler already handles no passages)
- B) Raise an exception
- C) Return a default passage saying "index not ready"
- D) Other (please describe)

**Recommended:** A
**Reason:** Handler.py already has logic for when passages is empty. Simpler to return [].

[Answer]: 

---

## Question 3: How should found_rule_ids() handle repeated rule IDs in the reply?
If Gemini mentions "FIN-001" three times in the reply, should we:
- **A) Return FIN-001 only once, at its first occurrence** (recommended - matches "in the order the reply first names them")
- B) Return FIN-001 three times
- C) Count occurrences and sort by frequency
- D) Other (please describe)

**Recommended:** A
**Reason:** The docstring says "in the order the reply first names them" - each ID appears once.

[Answer]: 

---

## Question 4: Should search() clamp negative scores to 0?
Cosine distance can be > 1 in edge cases (numerical precision). Should we:
- **A) Clamp score to [0, 1] range: max(0, min(1, score))** (recommended - guarantees valid range)
- B) Just do 1 - distance, allow negative
- C) Raise error on invalid distance
- D) Other (please describe)

**Recommended:** A
**Reason:** The rule says "kept between 0 and 1". Clamping ensures this.

[Answer]: 

---

## Question 5: How should split_into_rules() handle whitespace in rule text?
Should the text field for each rule:
- **A) Strip leading/trailing whitespace only** (recommended - keeps paragraph structure)
- B) Strip all extra whitespace and collapse to single spaces
- C) Keep all whitespace exactly as in markdown
- D) Other (please describe)

**Recommended:** A
**Reason:** The docstring says "with spaces trimmed" - means trim edges, keep internal structure.

[Answer]: 

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **The handbook format is stable** - Rules always use "### **RULE-ID Title**" pattern with the given RULE_ID_PATTERN regex
2. **Chroma returns passages in distance order** - The collection.query() returns results sorted by distance (closest first)
3. **TOP_K is always <= number of rules** - With 12 rules and TOP_K=5, we never request more passages than exist
4. **embed_question() never fails** - The given embedding function either works or raises an exception (no None return)
5. **Rule IDs are case-sensitive** - "FIN-001" and "fin-001" are different (use the exact regex pattern)
6. **full_content format** - Should be "{rule_id} {title}\n\n{text}" as shown in the docstring
