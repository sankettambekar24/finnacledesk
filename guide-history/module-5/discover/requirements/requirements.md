# Module 5: Requirements

## Goal
Implement four functions in `links.py` that enable the manager to approve or reject expense claims through signed, tamper-proof links. Each link can be used exactly once: the first decision is recorded, and any subsequent clicks change nothing.

## Functional Requirements

### FR1: Cryptographic Signing
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload using the secret key, returning 64 lowercase hexadecimal characters. This signature proves the token was created by the desk and hasn't been altered.

**Test:** The locked test `test_the_signature_is_hmac_sha256_in_hex` checks that the signature for "EXP-0035.approve.1800172800" with a known key matches the expected hash, that different inputs produce different signatures, and that the output contains only lowercase hex characters (0-9, a-f).

### FR2: Token Creation
`make_token(claim_id, decision, expires_at, key)` assembles a token in the form `claim_id.decision.expires_at.signature`, where the signature covers the first three parts joined by dots. This token is embedded in the Approve and Reject links the manager receives.

**Test:** The locked test `test_a_good_link_works` verifies that a token for claim "EXP-0035", decision "approve", created with a known key and expiry, starts with "EXP-0035.approve." and has exactly three dots, and that `check_token` accepts it as "ok".

### FR3: Token Validation
`check_token(token, key, now)` returns a tuple `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired". A token is invalid if it has the wrong form (claim ID must match EXP-\d{4}, decision must be "approve" or "reject", expiry must be digits, signature must be 64 lowercase hex characters), or if the signature doesn't match. A token is expired if the current time is at or after the expiry time. Signature comparison uses `hmac.compare_digest` to prevent timing attacks that could reveal partial signature matches.

**Test:** The locked tests `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, `test_a_badly_formed_token_is_refused`, and `test_an_expired_link_is_refused` cover all the validation cases. For invalid tokens, claim_id and decision are returned as empty strings.

### FR4: Atomic Decision Recording
`record_decision(conn, claim_id, new_status)` records the manager's decision by updating the claim's status to the new_status (either "approved" or "rejected") and setting decided_by to "manager". The function returns `True` if this was the first decision (the update changed a row), or `False` if the claim was already decided or doesn't exist. The UPDATE includes `WHERE status = 'manager_review'` so only waiting claims can be updated. The function does not commit; `approvals.py` manages the transaction.

**Test:** The locked tests `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`, and `test_a_claim_that_is_not_waiting_is_never_changed` verify that the first click sets the status and decided_by correctly, the second click returns False and leaves the status unchanged, and claims not in manager_review status are never modified.

## Guardrails

### G1: Links Cannot Be Forged
Every token carries an HMAC-SHA256 signature made with a secret key that only the desk holds. Changing any character in the claim ID, decision, or expiry invalidates the signature. Without the secret key, an attacker cannot create a valid token. The signature comparison uses `hmac.compare_digest` instead of `==` to prevent timing attacks where measuring comparison time could reveal how many characters of a forged signature matched.

**Code enforcement:** `check_token` recomputes the signature from the token's claim_id, decision, and expires_at, then compares it to the signature in the token using `hmac.compare_digest`. If they don't match, the outcome is "invalid".

### G2: Only the First Decision Counts
If the manager clicks Approve twice, or clicks Approve and then Reject, the second click changes nothing, even if both requests arrive at the same instant. This prevents race conditions where two simultaneous decisions could both be recorded, or where a manager could change their mind after clicking.

**Code enforcement:** `record_decision` uses a single guarded UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause ensures the update only affects claims still waiting. If the status is already "approved" or "rejected", the WHERE clause fails and the row count is 0, so the function returns False. The database handles the atomicity: even if two threads execute this at the same moment, only one UPDATE will find status = 'manager_review' and return a row count of 1.

### G3: Keys Never Leave the System
The secret key in `data/approval.key` is never printed, logged, or committed to version control. The file is already in `.gitignore`. The key is only read by `approvals.py` and passed as a bytes parameter to the `sign`, `make_token`, and `check_token` functions.

**Code enforcement:** None of the four functions in `links.py` print or log the key. The key parameter is used only for the HMAC computation and is never stored or returned. At the Finish stage, the key check verifies that `data/approval.key` is not staged for commit.
