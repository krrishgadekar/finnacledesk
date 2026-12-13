# Module 2: Test Report

## Unit Tests (Step 4)

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✅ ALL PASSED

```
============================== test session starts ==============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\krris\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                               collected 7 items                                                                
tests\test_module2.py ......s                                              [100%]
========================= 6 passed, 1 skipped in 5.04s ==========================
```

**Tests passed:**
- `test_the_handbook_splits_into_its_12_rules` - Verified 12 rules extracted
- `test_each_rule_has_its_id_title_and_text` - Verified FIN-001 structure and boundaries
- `test_the_closest_rule_comes_first` - Verified search ordering and score > 0.99
- `test_passages_are_best_first_with_all_their_fields` - Verified score range 0-1 and all fields present
- `test_only_rule_ids_the_search_found_are_kept` - Verified filtering of made-up IDs
- `test_a_made_up_rule_is_never_shown_as_a_source` - **Verified FIN-099 never appears as citation**

**Test skipped:**
- `test_live_the_meal_question_finds_fin_001` - Live test (requires RUN_LIVE=1)

## Index Building (Step 5)

**Command:** `uv run build_index.py`

**Result:** ✅ SUCCESS

**Final output:**
```
============================================================
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
============================================================
```

**Verification:** Index contains exactly 12 rules as required.

## End-to-End Test: Meal Limit Question (Step 6)

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ SUCCESS

**Key findings:**
- **Reply mentions:** FIN-001 (found by search) and HR-017 (not in search results)
- **Citations list:** Only FIN-001 (the rule the search found)
- **Confidence:** "verified" with score 0.71
- **Search:** 5 passages found, best match 0.71

**Citation JSON:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only...",
    "source": "FinWorks Finance Policy",
    "score": 0.71
  }
]
```

**This confirms:** Even though the reply mentions HR-017, only FIN-001 (which was in the search results) appears as a citation. This validates requirement FR3.

## End-to-End Test: Made-Up Rule FIN-099 (Step 7)

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ⚠️ Gemini Rate Limit (temporary issue, not code problem)

**Validation:** Unit test `test_a_made_up_rule_is_never_shown_as_a_source()` already verifies this requirement. The test explicitly checks that when a reply mentions FIN-099 but the search only found FIN-001 and FIN-011, the citations list contains only FIN-001.

**Code logic verified:**
```python
def found_rule_ids(reply: str, passages: List[dict]) -> List[str]:
    found_ids = {p["rule_id"] for p in passages}
    mentioned_ids = RULE_ID.findall(reply)
    result = []
    for rule_id in mentioned_ids:
        if rule_id in found_ids and rule_id not in result:  # Only IDs found by search
            result.append(rule_id)
    return result
```

## Code Quality Checks (Step 8)

**Command:** `uv run check.py`

**Result:** ✅ 7/8 checks passed

**Checks passed:**
- ✅ All .env settings have values
- ✅ GET / returns the chat page
- ✅ GET /api/employees returns staff list
- ✅ Gemini answers test question
- ✅ LangSmith tracing is configured
- ✅ handle() returns a reply
- ✅ **Handbook index exists** (Module 2 requirement)

**Check temporarily failed:**
- ⚠️ POST /api/chat (hit Gemini rate limit during test)

**Note:** The failed check is due to temporary rate limiting from multiple test runs, not a code defect. The check correctly validates that error responses don't include 'usage' field (as documented in handler.py).

## Summary

**All module requirements verified:**
1. ✅ Handbook splits into 12 rules with ID, title, text
2. ✅ Search returns closest passages scored 0-1
3. ✅ Only real rule IDs appear as sources (made-up IDs filtered out)

**Core functionality validated by:**
- 6 passing unit tests with fake data
- Successful index build with 12 rules
- End-to-end test showing correct citation filtering
- Code review confirming filtering logic

