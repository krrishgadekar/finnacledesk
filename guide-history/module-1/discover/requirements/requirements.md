# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send questions to Google's Gemini API and return the answer with accurate token usage data. The function must handle temporary failures by retrying up to 3 times, ensuring the help desk remains reliable even when the AI service is briefly unavailable.

## Functional Requirements

### FR1: Send question to Gemini and return the answer
The function receives a text question and a system instruction. It creates a Gemini client using the API key from the GEMINI_API_KEY environment variable, calls `generate_content()` with the specified model, question text, and system instruction, and returns the response text. If the response has no text, return an empty string.

**Test:** The test `test_it_returns_the_answer` checks that the function returns "Hello from Gemini." when the fake client succeeds.

### FR2: Return real token counts from Gemini's response
Read three token counts from the response's `usage_metadata`: `prompt_token_count` (input), `candidates_token_count` (output), and `total_token_count`. Return them in the result dict as `input_tokens`, `output_tokens`, and `total_tokens`. Never estimate or calculate these values—they must come directly from Gemini's response because LangSmith uses them to calculate the cost of each call.

**Test:** The test `test_it_returns_the_real_token_counts` verifies the returned dict contains `{"input_tokens": 12, "output_tokens": 5, "total_tokens": 17}`, matching the fake response's usage_metadata.

### FR3: Use the correct API call structure
Call Gemini with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`, then `client.models.generate_content()` with three parameters: `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`.

**Test:** The test `test_it_sends_the_question_and_the_instruction` inspects the call arguments to verify the model name, the question text in contents, and the system instruction in the config.

### FR4: Retry failed calls up to 3 times with exponential backoff
If a call to Gemini raises any exception, retry the call. Allow at most 3 attempts in total. Wait between retries using exponential backoff: 1 second, then 2 seconds, then 4 seconds (tenacity's `wait_exponential(multiplier=1, min=1, max=4)`). Log each retry attempt with the error message. After 3 failed attempts, raise `GeminiAPIError` with a descriptive message like "Gemini API failed after 3 attempts".

**Test:** The test `test_a_failure_is_retried` verifies that one failure followed by success results in 2 calls total. The test `test_it_gives_up_after_three_attempts` verifies that repeated failures result in exactly 3 attempts and a GeminiAPIError.

### FR5: Measure and return total call duration
Measure the time from the start of the first attempt to the end of the successful call (or the final failed attempt). Include all retries and wait times. Return the duration in seconds as a float.

**Test:** The test `test_it_reports_how_long_the_call_took` verifies the returned dict contains a `duration` key with a non-negative number.

## Guardrails

### GR1: The API key never leaves the environment
The GEMINI_API_KEY is read from `.env` using `os.getenv()`. The key is never printed to logs, never written to any file, and never included in error messages. This prevents accidental exposure in version control, screenshots, or shared logs.

**Enforcement:** The code passes the key directly from `os.getenv()` to `genai.Client()` without storing it in a variable or logging it. The workflow includes a pre-commit check (`git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`) that searches staged files for key patterns and blocks the commit if any are found.

### GR2: The given code stays intact
The existing imports, MODEL_NAME, GeminiAPIError class, and the `@traceable` decorator above `call_gemini()` must not be changed. These pieces are part of the working system: the decorator sends call metadata to LangSmith for cost tracking, and handler.py depends on GeminiAPIError to show friendly error messages.

**Enforcement:** Code review during the execution plan stage verifies that only the body of `call_gemini()` changes. The locked test file `tests/test_module1.py` is not modified.

### GR3: Library versions are fixed
The library versions in `pyproject.toml` (google-genai, langsmith, tenacity, etc.) must remain as specified. These versions are known to work together. Changing them without testing could break LangSmith tracing or the API call structure.

**Enforcement:** Before suggesting any version change, check the official package index (PyPI) to verify the current version is incorrect. The pyproject.toml file is not modified in this module.
