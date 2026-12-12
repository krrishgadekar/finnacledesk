# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

- [x] **Step 1:** Remove the `NotImplementedError` line from `call_gemini()` body
- [x] **Step 2:** Add timing: store `start_time = time.time()` at the beginning of the function
- [x] **Step 3:** Define a nested helper function `_make_call()` that creates the Gemini client and calls generate_content
- [x] **Step 4:** In `_make_call()`, create client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] **Step 5:** In `_make_call()`, call API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] **Step 6:** In `_make_call()`, return the response object
- [x] **Step 7:** Create a logging callback function for tenacity's `before_sleep` parameter that logs each retry attempt
- [x] **Step 8:** Decorate `_make_call()` with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), before_sleep=<log_callback>)`
- [x] **Step 9:** Wrap the call to `_make_call()` in try/except to catch tenacity.RetryError and raise GeminiAPIError instead
- [x] **Step 10:** After successful call, extract response text with `response.text` (or "" if missing/empty)
- [x] **Step 11:** Extract token counts from `response.usage_metadata`: prompt_token_count, candidates_token_count, total_token_count
- [x] **Step 12:** Calculate duration: `duration = time.time() - start_time`
- [x] **Step 13:** Build and return the result dict with keys: "reply", "usage_metadata" (with input_tokens, output_tokens, total_tokens), and "duration"
- [x] **Step 14:** Run `uv run pytest tests/test_module1.py` to verify all unit tests pass
- [x] **Step 15:** Run `uv run ask.py "What is FinnacleDesk?" --as E012` to verify real Gemini call works
- [x] **Step 16:** Run the chat endpoint test to verify full HTTP path
- [x] **Step 17:** Run `uv run check.py` to verify all system checks pass

## Verification After Implementation

After completing all steps, verify against the Code Generation Plan checklist:
- The call uses `genai.Client(...).models.generate_content(model=MODEL_NAME, contents=..., config=types.GenerateContentConfig(system_instruction=...))`
- The retry allows 3 attempts in all, with growing wait (tenacity's `stop_after_attempt(3)` and `wait_exponential`)
- The given `@traceable` line above `call_gemini()` stays as it is
