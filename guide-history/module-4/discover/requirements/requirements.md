# Requirements: Module 4 — decide_claim()

## Goal
Build `decide_claim()` in `claim_rules.py` to apply three business rules to expense claims in pure Python: meal limits by grade, a 30-day deadline, and duplicate detection. The function never approves a claim that isn't clearly fine, never refuses a claim that might be valid, and always produces an audit trail showing what was checked.

## Functional Requirements

### FR-1: Check meal limit by employee grade (FIN-001)
The function checks the claim amount against the meal limit for the employee's grade from the rules dictionary. If the grade is not in the dictionary or is empty, the check fails. A claim at or under the limit passes; one rupee over fails.

**Test:** A claim for ₹2500 by a grade 3 employee (limit ₹2500) passes. A claim for ₹2501 fails and goes to manager_review. A grade 1 employee claiming ₹1800 (over their ₹1500 limit) fails. An employee with no grade or grade "4" (not in the rules) fails.

### FR-2: Check the 30-day deadline (FIN-003)
The function parses the expense_date string to a date object and calculates how many days old it is compared to today. An expense at most max_age_days old passes (30 days passes, 31 days fails).

**Test:** With today as 2026-12-09, an expense dated 2026-11-09 (30 days old) passes. An expense dated 2026-11-08 (31 days old) is refused with decided_by="FIN-003".

### FR-3: Detect duplicate claims (FIN-008)
The function builds a set of (normalized_vendor, date) pairs from earlier_claims once at the start. For each pair, the vendor is normalized: strip leading/trailing spaces, collapse internal runs of spaces to one, convert to lowercase. The function then checks if the current claim's normalized vendor and date are in the set. A match means duplicate and the claim is refused with decided_by="FIN-008".

**Test:** A claim for "Cafe  Aroma " on 2026-12-07 is a duplicate of an earlier claim for "CAFE AROMA" on the same date. The same vendor on a different date is not a duplicate.

### FR-4: Run all three checks and choose the decision
The function runs all three checks every time and records each result in the checks list. After all three have run, it picks the decision: refused if FIN-008 or FIN-003 failed (FIN-008 wins if both), approved only if all three passed, otherwise manager_review. A duplicate always wins over the deadline.

**Test:** A claim that is both a duplicate and past the deadline is refused with decided_by="FIN-008". A claim over the meal limit but passing the other two checks goes to manager_review with decided_by="" (not refused, not approved).

### FR-5: Return the decision with an audit trail
The function returns a dictionary with three keys: decision ("approved", "refused", or "manager_review"), decided_by (the rule ID or "AUTO-001" for approval, or "" for manager_review), and checks (a list of three dictionaries, one per rule, in order FIN-001, FIN-003, FIN-008). Each check has rule_id, name, checked (a string showing what was compared), and passed (True or False).

**Test:** Every returned dictionary has these three keys. The checks list has three items. Each check has a non-empty "checked" field and a boolean "passed" field.

## Guardrails

### GR-1: Pure function with no side effects
`decide_claim()` does not read files, query the database, make AI calls, or check the system clock. Everything it needs arrives as arguments. This makes it easy to test and impossible for external data to change its logic.

**Enforced by:** The function signature accepts only four arguments (claim, rules, earlier_claims, today) and the function body uses only those arguments and the standard library's datetime module.

### GR-2: Never approve a claim that isn't clearly fine
If a check fails or if the data is unexpected (grade not in rules, amount over limit), the function never returns decision="approved". Ambiguous cases go to manager_review, never to automatic approval.

**Enforced by:** The decision logic only sets "approved" if all three checks passed. Any check failure results in either "refused" (for FIN-003 or FIN-008) or "manager_review" (for FIN-001 or if the decision logic can't determine the outcome).

### GR-3: Date comparisons use date objects, never strings
The function parses the expense_date string to a datetime.date object before comparing it to today. This prevents text-based comparison errors like "2026-11-9" appearing newer than "2026-11-10".

**Enforced by:** The function calls `date.fromisoformat(claim["expense_date"])` to parse the string, then compares date objects with arithmetic.

### GR-4: Vendor comparison is case-insensitive and ignores extra spaces
Duplicate detection normalizes vendor names by stripping leading/trailing spaces, collapsing internal space runs to one space, and converting to lowercase. This prevents "Cafe Aroma", "CAFE AROMA", and "cafe  aroma" from being treated as different vendors.

**Enforced by:** The function defines a local normalize function `re.sub(r"\s+", " ", vendor.strip()).lower()` and applies it to both the earlier claims and the current claim's vendor before comparison.

## How Each Requirement Will Be Tested

1. **FR-1 meal limit**: Run `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

2. **FR-2 deadline**: Run `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

3. **FR-3 duplicates**: Run `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`.

4. **FR-4 decision logic**: Run `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`.

5. **FR-5 audit trail**: Run `test_each_check_says_what_was_compared` and verify the structure of the returned dictionary in every test.

6. **GR-1 pure function**: Code review: the function body imports only from datetime and uses only the four arguments.

7. **GR-2 never approve unclear cases**: Run `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

8. **GR-3 date comparison**: Run `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003` and verify the age calculation in the checks list.

9. **GR-4 vendor normalization**: Run `test_a_duplicate_is_refused_by_fin_008` with "Cafe  Aroma " vs "CAFE AROMA".

After all tests pass, run `uv run pytest` to confirm no earlier tests broke, then test the full flow with `uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012`, expecting "Approved automatically (AUTO-001)".
