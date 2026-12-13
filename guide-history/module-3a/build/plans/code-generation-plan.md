# Code Generation Plan: Module 3a — Expense Claims Tool

## Steps

- [x] **Step 1:** Add the import for `csv` module at the top of `finnacle_mcp_server/server.py` (after existing imports)

- [x] **Step 2:** Create empty Pydantic model `GetMyExpenseClaimsInput` with no fields, following the pattern of `SearchHandbookInput`

- [x] **Step 3:** Add the `@mcp.tool()` decorator and function signature for `get_my_expense_claims(ctx: Context) -> str`

- [x] **Step 4:** Write the docstring describing what the tool returns: JSON list of expense claims with all fields (claim_id, employee_id, expense_date, vendor, category, amount in rupees, status, decided_by, submitted_on), dates in YYYY-MM-DD format, newest first, and that it takes no input

- [x] **Step 5:** Read `asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`

- [x] **Step 6:** Add error handling: if `asker_id is None`, raise `ValueError("No asker_id provided. Cannot retrieve expense claims without knowing who is asking.")`

- [x] **Step 7:** Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`

- [x] **Step 8:** Open and read `data/expense_claims.csv` using `csv.DictReader`, filtering rows where `row["employee_id"] == asker_id`

- [x] **Step 9:** Convert the `amount` field to integer for each claim (CSV reads as string)

- [x] **Step 10:** Sort the filtered claims by `expense_date` descending (newest first)

- [x] **Step 11:** Return `json.dumps(claims, ensure_ascii=False)` to match the `search_handbook` pattern

- [x] **Step 12:** Run `uv run pytest tests/test_module3a.py` and verify all tests pass

- [x] **Step 13:** Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033

- [x] **Step 14:** Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027 in that order

- [x] **Step 15:** Run `uv run check.py` and verify all checks pass

## Technical Decisions

**CSV reading:** Use `csv.DictReader` so each row is a dictionary with field names as keys. The file path is `data/expense_claims.csv` relative to the project root (where the MCP server runs with `cwd=PROJECT_FOLDER`).

**Sorting:** Use Python's `sorted()` with `key=lambda c: c["expense_date"], reverse=True` to get newest first.

**Type conversion:** The CSV reader returns all values as strings. Convert `amount` to `int()` before adding to the results list.

**Error handling:** Use `ValueError` for the missing asker case because it's a programming error (the desk should always provide asker_id), not a user input error.

**Following the pattern:** Match `search_handbook`'s style: same logging format, same JSON serialization with `ensure_ascii=False`, same use of the helper `asker_id_from(ctx)` if we choose to use it, or inline `getattr()` call.
