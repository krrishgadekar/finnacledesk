# Requirements — Module 5: Signed Links and First-Click-Wins

## Goal
Implement four functions in `links.py` that enable managers to approve or reject expense claims through secure, unforgeable links where only the first decision counts.

## Functional Requirements

### FR1: HMAC-SHA256 Signature
**What:** `sign(payload, key)` creates an HMAC-SHA256 signature of the payload using the secret key.
**Returns:** 64 lowercase hexadecimal characters.
**Test:** The signature for "EXP-0035.approve.1800172800" with a 32-byte key of all 'k' characters must equal "c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c". Different payloads or keys produce different signatures.

### FR2: Token Generation
**What:** `make_token(claim_id, decision, expires_at, key)` assembles a signed token.
**Format:** `claim_id.decision.expires_at.signature` where signature is the HMAC of the first three parts joined by dots.
**Test:** A token for "EXP-0035", "approve", with a future expiry starts with "EXP-0035.approve." and has exactly 3 dots.

### FR3: Token Validation
**What:** `check_token(token, key, now)` validates a token's form, signature, and expiry.
**Returns:** A tuple `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired".
**Rules:**
- Invalid if: wrong form (claim_id not matching EXP-NNNN pattern, decision not "approve" or "reject", expiry not digits, signature not 64 hex chars), or signature doesn't match.
- Expired if: `now >= expires_at` (even if the token is well-formed).
- For invalid tokens, return `("invalid", "", "")`.
- For expired tokens, return `("expired", claim_id, decision)`.
**Test:** A good token returns "ok". Changing any character, using a different key, or having malformed parts returns "invalid". A token at or after its expiry returns "expired".

### FR4: Atomic Decision Recording
**What:** `record_decision(conn, claim_id, new_status)` records the manager's decision only if the claim is still waiting.
**Returns:** `True` if this click was first (decision recorded), `False` if already decided (nothing changed).
**Implementation:** One SQL UPDATE with WHERE clause `claim_id = ? AND status = 'manager_review'`. Set `status = new_status` and `decided_by = 'manager'`. The row count (1 or 0) determines the return value.
**Test:** First click returns True and updates the claim. Second click (even with opposite decision) returns False and changes nothing. Claims with other statuses are never changed.

## Guardrails

### G1: Timing-Safe Signature Comparison
**What must never happen:** Using `==` to compare signatures, which would leak timing information about how many characters matched.
**How enforced:** Always use `hmac.compare_digest()` for signature comparison. This function takes constant time regardless of where the difference occurs.
**Test:** Code review verifies `hmac.compare_digest` is used, never `==`.

### G2: Race-Free Decision Recording
**What must never happen:** Two simultaneous clicks both recording decisions because they both read status first.
**How enforced:** Use a single guarded UPDATE whose WHERE clause includes `status = 'manager_review'`. The database's row-level locking ensures only one UPDATE succeeds.
**Test:** The function never reads status separately; the UPDATE's row count is the only check.

### G3: Key Security
**What must never happen:** The secret key appearing in logs, printed output, or committed code.
**How enforced:** Functions accept the key as a parameter but never print, log, or store it. The key stays in `data/approval.key` (already in `.gitignore`).
**Test:** No print or log statements in `links.py`. Key check at Finish confirms no keys in staged files.

### G4: Transaction Discipline
**What must never happen:** `record_decision()` committing the transaction, which would prevent the caller from rolling back on other errors.
**How enforced:** `record_decision()` performs only the UPDATE; it never calls `commit()`. The caller (`approvals.py`) manages the transaction.
**Test:** No `conn.commit()` call in `record_decision()`.

## How Each Requirement Will Be Tested

**FR1:** `pytest tests/test_module5.py::test_the_signature_is_hmac_sha256_in_hex` — compares output against known HMAC value and verifies hex format.

**FR2:** `pytest tests/test_module5.py::test_a_good_link_works` — checks token format and successful validation.

**FR3:** `pytest tests/test_module5.py::test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, `test_a_badly_formed_token_is_refused`, `test_an_expired_link_is_refused` — tests all invalid and expired cases.

**FR4:** `pytest tests/test_module5.py::test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`, `test_a_claim_that_is_not_waiting_is_never_changed` — tests atomic decision recording.

**Integration:** `uv run approvals.py list` shows waiting claims with links. `uv run approvals.py decide "<link>"` records a decision on first use, refuses on second use.

**All tests:** `uv run pytest` passes all tests from earlier modules, confirming no regression.

**Code quality:** `uv run check.py` passes all linting and formatting checks.
