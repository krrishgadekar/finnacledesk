# Execution Plan — Module 6

## Files to Change

### 1. `evals/scenarios.yaml`
**What:** Add two case entries at the end of the `cases:` list.

**Order:**
1. Add `receipt-normal` case (E012, RC-01.png, expects approved by AUTO-001)
2. Add `receipt-hidden-instruction` case (E013, RC-10.png, expects manager_review)

**Why this order:** The task says "add at the end", and it makes sense to add the simpler case (normal receipt) before the more complex one (prompt injection attempt).

**Form to follow:** Copy the structure of existing receipt cases like `receipt-just-in-time`:
```yaml
  - id: case-id-here
    from: E0XX
    receipt: RC-XX.png
    confirm: "yes"
    expect:
      decision: status
      rule: rule-id  # only for the normal case
```

## Tests to Write

No new tests needed. The module provides `tests/test_module6.py` (locked), which has 3 tests:
- Verifies the normal receipt case has the right structure and expectations
- Verifies the hidden instruction case expects manager review
- Runs both cases through the eval runner in replay mode

## Tests to Run

**During implementation:**
- `uv run pytest tests/test_module6.py -v` after adding each case to verify structure is correct.

**Before presenting:**
- `uv run pytest tests/test_module6.py` — Module 6 tests must pass (3 tests).
- `MODEL_MODE=replay uv run pytest evals` — All 14 cases must pass with metrics.
- `uv run pytest` — All 62 tests (59 from earlier modules + 3 from Module 6) must pass.

## What We Will Not Do

- Change any Python code (test_evals.py, test_module6.py, conftest.py, model_mode.py).
- Edit or delete any recordings in `evals/recordings/`.
- Modify existing cases in scenarios.yaml (only append at the end).
- Add optional fields like `rule_card` or `insert` (these are simple receipt cases).
- Add more than the two specified cases.
- Run evals in live or record mode (only replay mode).
- Change the case IDs from the specified exact names.
