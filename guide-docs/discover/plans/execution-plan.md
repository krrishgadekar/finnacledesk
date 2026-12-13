# Execution Plan: Module 4 — decide_claim()

## Files to Change
1. **claim_rules.py** — Fill in the `decide_claim()` function body (currently raises NotImplementedError)

## Files That Will Not Change
- `tests/test_module4.py` — Locked test file
- `claim_decision.py` — Given, already works
- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py` — Given files for earlier modules
- All other project files

## Implementation Steps

### Step 1: Build the vendor normalization helper
Create a local function inside `decide_claim()` that normalizes vendor names: strip leading/trailing spaces, collapse internal space runs to one space, convert to lowercase. This keeps the duplicate-checking logic clean.

### Step 2: Parse the expense date
Parse `claim["expense_date"]` from string to `datetime.date` using `date.fromisoformat()`. Calculate the age in days by subtracting the expense date from today.

### Step 3: Build the duplicate detection set
Create a set of (normalized_vendor, expense_date) tuples from `earlier_claims`. Build this once at the start so each duplicate check is a single O(1) lookup.

### Step 4: Check FIN-001 meal limit
Look up the employee's grade in `rules["meal_limit"]`. If the grade is not in the dictionary or is empty, the check fails. Otherwise compare `claim["amount"]` to the limit. Record the check with rule_id "FIN-001", name, what was compared, and passed True/False.

### Step 5: Check FIN-003 deadline
Compare the age in days to `rules["max_age_days"]`. If age is at most max_age_days, the check passes. Record the check with rule_id "FIN-003", name, what was compared, and passed True/False.

### Step 6: Check FIN-008 duplicate
Normalize the claim's vendor and check if (normalized_vendor, expense_date) is in the earlier claims set. If found, the check fails (duplicate). Record the check with rule_id "FIN-008", name, what was compared, and passed True/False.

### Step 7: Decide based on the three checks
- If FIN-008 failed: decision="refused", decided_by="FIN-008"
- Else if FIN-003 failed: decision="refused", decided_by="FIN-003"
- Else if all three passed: decision="approved", decided_by="AUTO-001"
- Else (FIN-001 failed or unclear): decision="manager_review", decided_by=""

Return the dictionary with decision, decided_by, and the checks list.

## Tests to Run
1. `uv run pytest tests/test_module4.py` — All 11 tests must pass
2. `uv run pytest` — All tests including earlier modules must pass
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — Must show "Approved automatically (AUTO-001)"
4. `uv run check.py` — All checks must pass

## What Will Not Be Done
- No changes to the given files
- No additional helper functions outside `decide_claim()`
- No new test file (the locked tests are sufficient)
- No validation of the input arguments (the caller guarantees their shape)
