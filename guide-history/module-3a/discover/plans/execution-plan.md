# Execution Plan: Module 3a — Expense Claims Tool

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Create an empty Pydantic model `GetMyExpenseClaimsInput` with no fields (enforces zero inputs)
- Add `@mcp.tool()` decorated function `get_my_expense_claims` with `ctx: Context` parameter
- Read `asker_id` from `ctx.request_context.meta` using `getattr()` (following the existing `asker_id_from()` helper)
- Raise `ValueError` if no asker is present
- Read `data/expense_claims.csv` using Python's `csv` module
- Filter rows where `employee_id == asker_id`
- Sort by `expense_date` descending (newest first)
- Convert each row to a dictionary with integer amounts
- Return JSON string using `json.dumps(..., ensure_ascii=False)`
- Log the call with `logger.info()` to stderr

## Files Not Changed

- `mcp_runtime.py`: Already passes `asker_id` in request metadata
- `tests/test_module3a.py`: Locked test file
- `data/expense_claims.csv`: Given data file
- `data/employees.csv`: Given data file
- All other project files

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module3a.py` — All 7 tests must pass
2. **Integration test 1:** `uv run tools_check.py --as E017` — Must show only EXP-0033
3. **Integration test 2:** `uv run tools_check.py --as E012` — Must show EXP-0031 and EXP-0027 (newest first)
4. **Code quality:** `uv run check.py` — All checks must pass

## What We Will Not Do

- We will not add a web UI for browsing claims (that's beyond this module's scope)
- We will not add filtering by date range or status (the tool returns all of the asker's claims)
- We will not validate the CSV structure (we trust the given data)
- We will not add caching (each call reads the CSV fresh, keeping the tool simple)

## Implementation Notes

**Why no inputs:** The core security requirement is that the AI model, which writes tool arguments, cannot specify whose claims to retrieve. By accepting zero parameters, the tool makes it impossible for the model to leak data, even if prompted to do so.

**Why read asker from meta:** The `mcp_runtime.py` module sets `asker_id` in the request metadata, which flows from the web request's session. The model never sees this field, so it cannot manipulate it.

**Why sort by expense_date:** "Newest first" means most recent expenses appear at the top. This matches how employees typically want to see their claims: recent activity first.
