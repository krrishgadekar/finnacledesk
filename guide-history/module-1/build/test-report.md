# Test Report - Module 1: The Gemini Call

## Unit Tests (Fake Gemini, No API Key Required)

**Command:** `uv run pytest tests/test_module1.py`

**Result:**
```
......s                                                                  [100%]
6 passed, 1 skipped in 4.42s
```

All 6 unit tests passed. The 7th test (live Gemini) was skipped because RUN_LIVE=1 was not set. The tests verified:
- The function returns Gemini's answer
- Token counts come from the response (not made up)
- The question and system instruction are sent correctly
- Duration is measured and returned
- Failed calls are retried (1 failure + success = 2 calls)
- After 3 failures, GeminiAPIError is raised (exactly 3 attempts)

## Live Test Through CLI

**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**Result:**
```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant. I'm here to help you with HR, IT, and general workplace inquiries. How can I assist you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 3.45,
      "tokens": 82
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 38,
    "total_tokens": 82,
    "seconds": 3.45
  }
}
```

**Verification:** The reply is present, and the usage shows real token counts above zero (input: 44, output: 38, total: 82). The call took 3.45 seconds.

## Live Test Through Chat Endpoint

**Command:** Test POST /api/chat with TestClient

**Result:**
```json
{
  "reply": "Hello! Welcome to FinnacleDesk. How can I assist you with your employee services today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 0.7,
      "tokens": 58
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 39,
    "output_tokens": 19,
    "total_tokens": 58,
    "seconds": 0.7
  }
}
```

**Verification:** The full HTTP path works (request → main.py → handler.py → call_gemini() → Gemini API → response). Token counts are present and correct.

## Full System Check

**Command:** `uv run check.py`

**Result:**
```
============================================================
FinnacleDesk Module 1 - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
============================================================
Results: 7/7 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Verification:** All 7 system checks passed, including environment settings, all endpoints, Gemini API, LangSmith tracing, and the handler function.

## Summary

All tests pass. The implementation correctly:
1. Calls Gemini with the specified API structure
2. Returns real token counts from the response
3. Retries failed calls up to 3 times with exponential backoff
4. Measures total duration including retries
5. Raises GeminiAPIError after 3 failures
6. Works through both CLI (ask.py) and HTTP endpoint (POST /api/chat)
7. Integrates with LangSmith tracing for cost tracking
