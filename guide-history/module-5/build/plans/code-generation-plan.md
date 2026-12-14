# Code Generation Plan — Module 5

## Steps

### Step 1: Add imports
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`

### Step 2: Implement sign()
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload as UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hex digest in lowercase: `.hexdigest()`

### Step 3: Implement make_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the token: `f"{payload}.{signature}"`

### Step 4: Implement check_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Handle empty/whitespace tokens: return `("invalid", "", "")` immediately
- [x] Split the token by dots: `token.split(".")`
- [x] Validate it has exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract: `claim_id, decision, expiry_str, provided_sig = parts`
- [x] Validate claim_id matches pattern `EXP-` followed by digits using regex or manual check
- [x] Validate decision is exactly `"approve"` or `"reject"`
- [x] Validate expiry_str is all digits (can be converted to int)
- [x] Validate provided_sig is exactly 64 hexadecimal characters
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Convert expiry to int: `expires_at = int(expiry_str)`
- [x] Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] Compute expected signature: `expected_sig = sign(f"{claim_id}.{decision}.{expires_at}", key)`
- [x] Compare signatures using `hmac.compare_digest(provided_sig, expected_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] If all checks pass, return `("ok", claim_id, decision)`

### Step 5: Implement record_decision()
- [x] Remove the `raise NotImplementedError` line
- [x] Execute UPDATE with guarded WHERE clause: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Get the row count: `cursor.rowcount`
- [x] Return `True` if rowcount is 1, `False` if 0

### Step 6: Run Module 5 tests
- [x] Run `uv run pytest tests/test_module5.py -v`
- [x] Verify all 8 tests pass

### Step 7: Run all tests
- [x] Run `uv run pytest`
- [x] Verify all tests from earlier modules still pass

### Step 8: Run integration tests
- [x] Run `uv run approvals.py list` to see waiting claims
- [x] If no claims waiting, file RC-10 as E013
- [x] Copy an Approve link from the output
- [x] Run `uv run approvals.py decide "<approve_link>"` and verify "Decision recorded: approved"
- [x] Run the same command again and verify "Decision already recorded"

### Step 9: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass
