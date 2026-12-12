# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` - Fill the body of `call_gemini()`
**Current state:** The function signature, imports, MODEL_NAME, GeminiAPIError class, and @traceable decorator are all in place. The function body raises NotImplementedError.

**Changes:**
- Replace the NotImplementedError with the implementation
- Add a nested helper function decorated with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), before_sleep=<log_function>)` that performs the actual API call
- Measure the total duration with `time.time()` before and after the retry-wrapped call
- Create the Gemini client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with the three required parameters
- Extract the response text (or "" if none), the three token counts from usage_metadata, and return them in the specified dict format
- Wrap the entire retry block in a try/except to catch tenacity.RetryError and raise GeminiAPIError instead

**Lines affected:** Approximately lines 32-34 (the function body only)

## Tests to Run

### Unit tests (fake Gemini client, no API key needed)
```bash
uv run pytest tests/test_module1.py
```
This runs 7 tests that verify:
- The function returns Gemini's answer
- Token counts come from the response (not made up)
- The question and instruction are sent correctly
- Duration is measured
- Failures are retried
- After 3 failures, GeminiAPIError is raised
- The live test is skipped (unless RUN_LIVE=1)

### Live test through the CLI
```bash
uv run ask.py "What is FinnacleDesk?" --as E012
```
This sends a real question to Gemini and prints the JSON response, including the reply text and usage with real token counts above zero.

### Live test through the chat endpoint
```bash
uv run python -c "from fastapi.testclient import TestClient; from main import app; client = TestClient(app); response = client.post('/api/chat', json={'message': 'Hello', 'employee_id': 'E012', 'history': [], 'image': None, 'image_mime': None}); print(response.json())"
```
This tests the full path: HTTP request → handler.py → call_gemini() → Gemini API → response.

### Full system check
```bash
uv run check.py
```
This runs 7 checks including env settings, endpoints, Gemini API, LangSmith tracing, and handler function. All must pass.

## What We Will Not Do

- **Not changing the locked test file:** `tests/test_module1.py` is locked and must not be modified
- **Not changing given files:** `handler.py`, `main.py`, `ask.py`, `check.py`, and `ui/` are working and given as-is
- **Not changing the @traceable decorator:** The existing decorator sends data to LangSmith and must stay exactly as it is
- **Not changing library versions:** `pyproject.toml` dependencies stay at their current versions
- **Not adding conversation history:** Module 1 handles only the current message; history is for Module 3
- **Not adding image support:** Module 1 is text-only; images are for Module 2
- **Not logging the API key:** The key is used but never printed or logged

## Order of Work

1. Write the implementation in `call_gemini()` following the requirements
2. Run `uv run pytest tests/test_module1.py` to verify unit tests pass
3. Run `uv run ask.py "What is FinnacleDesk?" --as E012` to test with real Gemini
4. Run the chat endpoint test to verify the full HTTP path
5. Run `uv run check.py` to verify all system checks pass
6. Review the PASS/FAIL checklist before marking this stage complete
