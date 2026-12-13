# Code Generation Plan: Module 4 — decide_claim()

## File: claim_rules.py

- [x] **Step 1:** Remove the `raise NotImplementedError` line from `decide_claim()`

- [x] **Step 2:** Define a local `normalize_vendor(vendor: str) -> str` helper function that uses `re.sub(r"\s+", " ", vendor.strip()).lower()` to normalize vendor names for duplicate detection

- [x] **Step 3:** Parse the expense date from string to date object: `expense_date = date.fromisoformat(claim["expense_date"])`

- [x] **Step 4:** Calculate the age in days: `age_days = (today - expense_date).days`

- [x] **Step 5:** Build the duplicate detection set from earlier_claims: `earlier_set = {(normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`

- [x] **Step 6:** Check FIN-001 meal limit:
  - Get the grade from `claim["grade"]`
  - Try to look up `rules["meal_limit"].get(grade)`
  - If the grade is not in the dictionary or is an empty string, set `limit = None` and `fin001_passed = False`
  - Otherwise compare `claim["amount"] <= limit` to determine `fin001_passed`
  - Build the check dict with rule_id "FIN-001", name "Meal limit for grade", checked showing the comparison, and passed

- [x] **Step 7:** Check FIN-003 deadline:
  - Compare `age_days <= rules["max_age_days"]` to determine `fin003_passed`
  - Build the check dict with rule_id "FIN-003", name "Expense within deadline", checked showing the age and limit, and passed

- [x] **Step 8:** Check FIN-008 duplicate:
  - Normalize the claim's vendor and check if `(normalize_vendor(claim["vendor"]), claim["expense_date"])` is in `earlier_set`
  - Set `fin008_passed = False` if it's a duplicate, otherwise `True`
  - Build the check dict with rule_id "FIN-008", name "Not a duplicate", checked showing what was looked up, and passed

- [x] **Step 9:** Build the checks list in order: `[fin001_check, fin003_check, fin008_check]`

- [x] **Step 10:** Decide based on the checks:
  - If `not fin008_passed`: `decision = "refused"`, `decided_by = "FIN-008"`
  - Else if `not fin003_passed`: `decision = "refused"`, `decided_by = "FIN-003"`
  - Else if `fin001_passed and fin003_passed and fin008_passed`: `decision = "approved"`, `decided_by = "AUTO-001"`
  - Else: `decision = "manager_review"`, `decided_by = ""`

- [x] **Step 11:** Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`

- [x] **Step 12:** Add `import re` at the top of the file for the vendor normalization regex
