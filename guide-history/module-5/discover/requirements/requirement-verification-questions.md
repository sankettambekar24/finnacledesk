# Module 5: Requirements Verification Questions

## Question 1: Claim ID format validation
When checking a token's form, how strict should the claim ID pattern be?

A. Accept only "EXP-" followed by exactly 4 digits (EXP-0035, EXP-1234) *(recommended)*  
B. Accept "EXP-" followed by any number of digits (EXP-1, EXP-00001)  
C. Accept any non-empty string before the first dot  
D. Other (please describe)

**Recommendation:** A, because the existing code and tests use the four-digit format, and strict validation catches malformed tokens early.

[Answer]:

---

## Question 2: Whitespace handling in tokens
Should `check_token()` accept tokens with leading or trailing whitespace?

A. Reject tokens with any whitespace *(recommended)*  
B. Strip leading/trailing whitespace before checking  
C. Accept whitespace anywhere in the token  
D. Other (please describe)

**Recommendation:** A, because the token comes from a URL parameter and should be exact. However, `approvals.py` already strips it with `.strip()` before calling us, so this is handled at that layer.

[Answer]:

---

## Question 3: Signature case sensitivity
Should the signature validation accept uppercase hexadecimal characters?

A. Accept only lowercase hex (0-9, a-f) as the docstring specifies *(recommended)*  
B. Accept both uppercase and lowercase hex  
C. Accept uppercase only  
D. Other (please describe)

**Recommendation:** A, because the docstring for `sign()` says "64 lower-case hexadecimal characters" and the token pattern in `approvals.py` uses `[0-9a-f]{64}`.

[Answer]:

---

## Question 4: Empty or null inputs
How should the functions handle empty strings or unexpected input types?

A. Return "invalid" outcome for empty tokens, raise exceptions for wrong types  
B. Return "invalid" for any bad input, never raise exceptions *(recommended)*  
C. Raise ValueError for empty or wrong-type inputs  
D. Other (please describe)

**Recommendation:** B, because the web layer sends user input directly, and returning "invalid" is cleaner than catching exceptions.

[Answer]:

---

## Question 5: Database transaction behavior
Should `record_decision()` validate that the claim exists before attempting the UPDATE?

A. No, just run the UPDATE; if the row count is 0, return False *(recommended)*  
B. Yes, check the claim exists first, then update  
C. Yes, and raise an exception if the claim doesn't exist  
D. Other (please describe)

**Recommendation:** A, because the guarded UPDATE handles both "claim doesn't exist" and "claim already decided" with the same outcome (row count = 0), and checking first would add an extra query.

[Answer]:

---

## Question 6: Expiry boundary condition
When the current time exactly equals the expiry time (now == expires_at), should the token be considered expired?

A. Yes, expired at exactly the expiry time *(recommended)*  
B. No, valid until the second after the expiry time  
C. Other (please describe)

**Recommendation:** A, because the docstring says "now is at or after the expiry" and the test `test_an_expired_link_is_refused` checks that `NOW` exactly equals the expiry.

[Answer]:

---

## Assumptions

1. **The secret key is always 32 bytes:** `approvals.py` creates it with `secrets.token_bytes(32)`, so I won't validate the key length in my functions.

2. **The claim_id pattern is "EXP-" + 4 digits:** This matches all the test data and the regex in `approvals.py`.

3. **Decisions are always "approve" or "reject":** These are the only two values used in `approvals.py` and the tests.

4. **The status transitions are enforced elsewhere:** My code only checks that the current status is `manager_review` before updating; I don't validate that the claim was in the right state to reach `manager_review`.

5. **Signature validation must use `hmac.compare_digest`:** This is a security requirement stated in the rules to prevent timing attacks.

6. **Only `links.py` changes:** No changes to the given files or the locked test file.
