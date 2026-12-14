# Module 5: Execution Plan

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions:
- `sign()` - create HMAC-SHA256 signature
- `make_token()` - assemble the token with signature
- `check_token()` - validate token form, signature, and expiry
- `record_decision()` - atomic UPDATE with first-click-wins logic

This is the only file that will change. No new files will be created.

## Implementation Order

### Step 1: Implement `sign()`
This function creates the HMAC-SHA256 signature. It's the foundation for the other functions. I'll use Python's `hmac` module with `hashlib.sha256`, encode the payload as UTF-8, and return the digest as 64 lowercase hex characters using `.hexdigest()`.

### Step 2: Implement `make_token()`
This function assembles the token by joining claim_id, decision, and expires_at with dots, then calling `sign()` on that payload to get the signature, and appending it as the fourth part.

### Step 3: Implement `check_token()`
This is the most complex function. I'll:
1. Parse the token by splitting on dots (must have exactly 4 parts)
2. Validate each part's format using regex for the claim ID (EXP-\d{4}), checking decision is "approve" or "reject", checking expiry is all digits, checking signature is 64 lowercase hex characters
3. Recompute the signature from parts 0-2 and compare it to part 3 using `hmac.compare_digest`
4. If signature matches, check if expired by comparing now >= expires_at
5. Return the appropriate outcome tuple

### Step 4: Implement `record_decision()`
This function executes one SQL UPDATE statement with a WHERE clause that includes `status = 'manager_review'`. I'll check the cursor's `rowcount` attribute to see if a row was updated (returns True) or not (returns False). The function doesn't commit because `approvals.py` manages the transaction.

## Tests

The implementation will be verified by:
1. **`uv run pytest tests/test_module5.py`** - all locked tests must pass
2. **`uv run pytest`** - all tests from earlier modules must still pass
3. **`uv run approvals.py list`** - shows waiting claim with Approve/Reject links
4. **`uv run approvals.py decide "<link>"`** - records decision on first click, refuses second click
5. **`uv run check.py`** - all project checks pass

## What Will NOT Be Done

- No changes to `approvals.py`, `approval_pages.py`, or any other given files
- No changes to the locked test file `tests/test_module5.py`
- No new test files (the locked tests are sufficient)
- No validation of the secret key length (assumed to be 32 bytes)
- No changes to the web UI or database schema
- No logging or printing of the secret key
