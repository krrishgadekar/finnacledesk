# Requirement Verification Questions: Module 4

## Question 1: Order of rule checking
The docstring says the rules are "in this order" (FIN-001, FIN-003, FIN-008), but then says a duplicate "wins over" the deadline. Should all three rules always run and record their results in the checks list, or should checking stop early when a rule fails?

A. Run all three rules every time and record each result, then pick the decision based on which failed  
B. Stop checking as soon as a rule fails and only record checks up to that point  
C. Run FIN-003 and FIN-008 first to decide refusal, then check FIN-001 for manager_review  
D. Other (please describe)

**Recommended:** A — The tests show all three checks in the list even when a claim is refused, and `claim_decision.py` adds its own checks afterward, so running all three gives a complete audit trail.

[Answer]:

---

## Question 2: Vendor normalization for duplicates
The docstring says vendors match "ignoring capitals and extra spaces" with the example "Cafe  Aroma" matching "CAFE AROMA". Should normalization also strip leading/trailing spaces, or only collapse internal runs?

A. Strip leading/trailing spaces and collapse internal runs of spaces to one  
B. Only collapse internal runs, keep leading/trailing as-is  
C. Use `claims_store.normalise_vendor()` which does both and converts to lowercase  
D. Other (please describe)

**Recommended:** A — This matches the example and is what developers expect from "ignoring extra spaces". (Note: `claims_store.normalise_vendor()` already does this plus lowercase.)

[Answer]:

---

## Question 3: Date comparison for FIN-003
The rules say "compare dates as dates `datetime.date`), never as text." The claim has `expense_date` as a string "YYYY-MM-DD". Should we parse it to a date object for the age check?

A. Yes, parse the string to `datetime.date` using `date.fromisoformat()`  
B. No, the caller should have already converted it to a date  
C. Accept either string or date and convert if needed  
D. Other (please describe)

**Recommended:** A — The claim comes from `claim_decision.py` with the date as a string, and the docstring says to compare as dates. Parsing once at the start keeps the age check clean.

[Answer]:

---

## Question 4: What to include in the "checked" field
Each check must include a "checked" field showing what was compared. How detailed should it be?

A. Just the values, e.g. "2500 against 2500" or "31 days old against 30 days max"  
B. Include the rule context, e.g. "Amount ₹2500 against grade 3 limit ₹2500"  
C. Match the test's expectations: simple comparisons without currency symbols  
D. Other (please describe)

**Recommended:** C — The test checks that `check["checked"]` exists and is not empty, and that it shows what was compared. Keep it simple and factual.

[Answer]:

---

## Question 5: Grade not in the meal_limit dictionary
If the grade is an empty string or a grade not in the rules (e.g., "4"), what should FIN-001 report?

A. Mark FIN-001 as failed with checked="Grade X has no meal limit"  
B. Mark FIN-001 as passed but decision="manager_review" (the check didn't fail, it just can't auto-approve)  
C. Mark FIN-001 as failed with checked="Unknown grade", and decision="manager_review" with decided_by=""  
D. Other (please describe)

**Recommended:** A — The test `test_no_known_limit_for_the_grade_goes_to_the_manager` expects `decision="manager_review"`, and a failed check explains why it went there. This is clearer than a passed check that still results in manager_review.

[Answer]:

---

## Question 6: Assumptions I'm making
Please confirm these are correct or tell me what to change:

1. **Empty earlier_claims**: If the employee has no earlier claims, the duplicate check always passes (the set is empty, so no match).
2. **Date parsing errors**: If `expense_date` can't be parsed as ISO format, that's a data error that should raise an exception rather than silently sending to manager_review.
3. **Amount is already a number**: The claim's `amount` field is a float or int, not a string needing conversion.
4. **Rules dictionary shape**: The `rules` parameter will always have the shape shown in the tests: `{"meal_limit": {grade: float, ...}, "max_age_days": int}`.
5. **Result dictionary fields**: The function returns exactly these keys: `decision`, `decided_by`, and `checks` (a list), nothing more.

[Answer]:

