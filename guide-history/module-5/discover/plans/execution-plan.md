# Execution Plan — Module 5

## Files to Change

### 1. `links.py`
**What:** Fill in four functions: `sign()`, `make_token()`, `check_token()`, `record_decision()`.

**Order:**
1. Import `hmac` and `hashlib` at the top.
2. Implement `sign()` — creates HMAC-SHA256 signature.
3. Implement `make_token()` — assembles the four-part token.
4. Implement `check_token()` — validates form, signature, and expiry.
5. Implement `record_decision()` — guarded UPDATE for first-click-wins.

**Why this order:** `sign()` is used by `make_token()`, and `make_token()` is used by the tests for `check_token()`. Build the foundation first.

## Tests to Write

No new tests needed. The module provides `tests/test_module5.py` (locked), which has 8 tests covering:
- Signature generation and hex format
- Good tokens working
- Changed characters refused
- Different keys refused
- Malformed tokens refused
- Expired tokens refused
- First click records decision
- Second click changes nothing
- Non-waiting claims never changed

## Tests to Run

**During implementation:**
- `uv run pytest tests/test_module5.py -v` after each function to verify correctness.

**Before presenting:**
- `uv run pytest tests/test_module5.py` — Module 5 tests must pass.
- `uv run pytest` — All earlier module tests must still pass (no regression).
- `uv run approvals.py list` — See waiting claim with links.
- `uv run approvals.py decide "<approve_link>"` — First call records, second call refuses.
- `uv run check.py` — All linting and formatting checks pass.

## What We Will Not Do

- Change any file other than `links.py` (the given files work as-is).
- Add new test files (the locked tests are sufficient).
- Modify the token format or signature algorithm (HMAC-SHA256 is specified).
- Add logging or error messages to the functions (they return outcomes, not messages).
- Handle database connection errors in `record_decision()` (the caller manages transactions and errors).
- Validate the secret key's length or format (we trust `approvals.py` to provide a good key).
