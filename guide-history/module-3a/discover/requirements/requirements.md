# Requirements: Module 3a — Expense Claims Tool

## Goal
Add a new MCP tool `get_my_expense_claims` to the FinnacleDesk server that lets an employee retrieve their own expense claims. The tool enforces strict data isolation: an employee sees only their own claims, never another employee's data, regardless of how the AI model phrases the request.

## Functional Requirements

### FR1: Return employee's own claims only
The tool returns all expense claims where `employee_id` matches the asker's ID. Claims are sorted newest first (by `expense_date` descending). If the employee has no claims, return an empty list.

**Test:** Call the tool as E017; verify only EXP-0033 is returned. Call as E012; verify EXP-0031 and EXP-0027 are returned in that order (newest first).

### FR2: No input parameters
The tool accepts zero input parameters. The AI model has no way to specify an employee ID or filter criteria. This guarantees the model cannot request another employee's data.

**Test:** Inspect the tool's input schema; verify it has no properties. Attempt to call with arguments; verify the Pydantic validation rejects it.

### FR3: Asker identification from system metadata
The tool reads `asker_id` from `ctx.request_context.meta.asker_id`, which the desk's runtime sets. If no asker is present, the tool raises an error: "No asker_id provided. Cannot retrieve expense claims without knowing who is asking."

**Test:** Call the tool with no asker in the request metadata; verify it returns an error (not data) and the error message mentions "asker".

### FR4: Complete claim data
Each returned claim includes all fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates are in YYYY-MM-DD format; amounts are integers representing rupees.

**Test:** Call the tool as E017; verify the returned claim has all nine fields and `expense_date` equals "2026-12-07".

## Guardrails (what must never happen)

### G1: No cross-employee data leakage
An employee must never see another employee's claim, even if the AI model constructs a request that asks for it. The tool's design prevents this: it has no input parameters, and the asker ID comes from the system, not the model.

**How code enforces this:** The tool accepts no arguments (enforced by an empty Pydantic model). The asker ID is read with `getattr(ctx.request_context.meta, "asker_id", None)`, which the model cannot influence. The CSV filter `row["employee_id"] == asker_id` ensures only matching claims are returned.

### G2: No silent failures
If the tool cannot determine who is asking, it must fail loudly with a clear error rather than returning arbitrary data or an empty list that looks like success.

**How code enforces this:** When `asker_id` is `None`, the tool raises `ValueError` with the message from FR3, before reading any CSV data.

### G3: No output to stdout
The MCP server communicates over standard output. Any print statement breaks the protocol. All logging uses standard error.

**How code enforces this:** Use `logger.info()` for all logging (the logger is configured to write to stderr). No `print()` calls anywhere in the tool.

## Testing Strategy

- **Unit tests (locked):** `tests/test_module3a.py` verifies data isolation, sort order, field completeness, zero-input schema, and error handling.
- **Integration tests:** `tools_check.py --as <employee_id>` calls the real MCP server and prints the claims, demonstrating end-to-end functionality.
- **Code quality:** `check.py` runs linting and style checks.
