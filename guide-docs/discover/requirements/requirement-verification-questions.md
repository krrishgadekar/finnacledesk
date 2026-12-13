# Requirements Verification Questions — Module 3a

## 1. Error message when no asker is provided
When a call has no asker_id in the request's _meta, what should the error message say?

**Options:**
- A. "Missing asker_id in request metadata"
- B. "No asker_id provided. Cannot retrieve expense claims without knowing who is asking."
- C. "asker not found"
- D. Other (please describe)

**Recommended:** B — Clear explanation of why the tool needs this information, helpful for debugging.

[Answer]: B

---

## 2. Unknown employee behavior
When an employee ID exists in the request but has no claims in the CSV (or doesn't exist as an employee), what should the tool return?

**Options:**
- A. Empty list `[]`
- B. Error message "Employee not found"
- C. Error message "No claims found for this employee"
- D. Other (please describe)

**Recommended:** A — An employee with zero claims is valid; return empty list (matches test expectation).

[Answer]: A

---

## 3. Field inclusion in returned claims
Should the tool return all fields from the CSV, or only a subset?

**Options:**
- A. All fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
- B. Omit decided_by (internal detail employees don't need)
- C. Only: claim_id, expense_date, vendor, category, amount, status, submitted_on
- D. Other (please describe)

**Recommended:** A — The test checks for all these fields including employee_id. Keep it complete unless the prompt says to filter.

[Answer]: A

---

## 4. Amount format
How should the amount field be returned?

**Options:**
- A. As an integer (650)
- B. As a float (650.0)
- C. As a string with rupee symbol ("₹650")
- D. Other (please describe)

**Recommended:** A — CSV has integers; keep them as integers. The description says "in rupees" so the unit is documented.

[Answer]: A

---

## 5. Date field format validation
Should the tool validate that dates are in YYYY-MM-DD format, or trust the CSV?

**Options:**
- A. Trust the CSV data as-is
- B. Parse and reformat every date to ensure YYYY-MM-DD
- C. Validate format and raise error if CSV date is malformed
- D. Other (please describe)

**Recommended:** A — The CSV is synthetic test data already in the right format. No need to add parsing overhead.

[Answer]: A

---

## 6. Logging detail
What should be logged when the tool is called?

**Options:**
- A. Log the asker_id and the number of claims returned
- B. Log only that the tool was called, with no details
- C. Log the asker_id only (following the search_handbook pattern)
- D. Other (please describe)

**Recommended:** C — Matches the existing pattern in `search_handbook`: `logger.info("get_my_expense_claims called by %s", asker_id)`.

[Answer]: C

---

## Assumptions

1. **CSV file location**: The expense claims CSV is at `data/expense_claims.csv` relative to the project root.

2. **CSV format is stable**: The CSV has headers and uses comma delimiters with no quoted fields containing commas.

3. **Sort order**: "Newest first" means sorted by `expense_date` descending. If two claims have the same expense_date, their relative order doesn't matter (or we can use submitted_on as a tiebreaker).

4. **No authentication beyond asker_id**: The tool trusts that the system (mcp_runtime.py) has already authenticated the user and provided a valid employee ID.

5. **Case sensitivity**: Employee IDs are case-sensitive (E012 ≠ e012).

6. **UTF-8 encoding**: The CSV file uses UTF-8 encoding, matching the `ensure_ascii=False` pattern from search_handbook.
