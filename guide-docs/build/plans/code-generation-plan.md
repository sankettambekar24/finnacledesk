# Module 5: Code Generation Plan

## Step 1: Import the required modules
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py` for token validation pattern matching

## Step 2: Implement `sign()`
- [x] Create HMAC object using `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return the hexadecimal digest as a lowercase string using `.hexdigest()`
- [x] Remove the `raise NotImplementedError` line

## Step 3: Implement `make_token()`
- [x] Create the payload by joining claim_id, decision, and expires_at (converted to string) with dots
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the payload with the signature appended: `f"{payload}.{signature}"`
- [x] Remove the `raise NotImplementedError` line

## Step 4: Implement `check_token()` - Parse and validate format
- [x] Split the token on dots; if not exactly 4 parts, return `("invalid", "", "")`
- [x] Extract the four parts: claim_id, decision, expires_at_str, signature
- [x] Validate claim_id matches pattern `^EXP-\d{4}$` using regex; if not, return invalid
- [x] Validate decision is either "approve" or "reject"; if not, return invalid
- [x] Validate expires_at_str is all digits using `.isdigit()`; if not, return invalid
- [x] Validate signature is exactly 64 characters and all lowercase hex `[0-9a-f]`; if not, return invalid

## Step 5: Implement `check_token()` - Verify signature
- [x] Reconstruct the payload from the first three parts: `f"{claim_id}.{decision}.{expires_at_str}"`
- [x] Compute the expected signature by calling `sign(payload, key)`
- [x] Compare the expected signature to the token's signature using `hmac.compare_digest(expected, signature)`
- [x] If signatures don't match, return `("invalid", "", "")`

## Step 6: Implement `check_token()` - Check expiry
- [x] Convert expires_at_str to an integer
- [x] Compare now >= expires_at; if true, return `("expired", claim_id, decision)`
- [x] If not expired, return `("ok", claim_id, decision)`
- [x] Remove the `raise NotImplementedError` line

## Step 7: Implement `record_decision()`
- [x] Execute UPDATE query: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get the row count from the cursor: `cursor.rowcount`
- [x] Return `True` if rowcount is 1, `False` if rowcount is 0
- [x] Remove the `raise NotImplementedError` line

## Step 8: Run tests and verify
- [ ] Run `uv run pytest tests/test_module5.py` and confirm all tests pass
- [ ] Run `uv run pytest` and confirm all tests including earlier modules pass
- [ ] Run `uv run approvals.py list` and verify it shows a waiting claim with links
- [ ] Run `uv run approvals.py decide "<approve link>"` and verify it prints "Decision recorded: approved"
- [ ] Run the same decide command again and verify it prints "Decision already recorded"
- [ ] Run `uv run check.py` and confirm all checks pass
