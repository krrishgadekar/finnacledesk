# Requirement Verification Questions - Module 1

## Question 1: Error types to retry
When a call to Gemini fails, should we retry on **all exceptions** or only specific ones (like network errors, 503 overload)?

**A.** Retry on all exceptions (RuntimeError, network errors, timeouts, everything)  
**B.** Retry only on specific exceptions that indicate temporary failures (503, network errors)  
**C.** Retry only on RuntimeError (matching the test's fake exception)  
**D.** Other (please describe)

**Recommended: A** - The tests use RuntimeError to simulate any failure. In production, retrying all exceptions gives the best chance of recovery when Gemini is temporarily unavailable, and after 3 attempts we give up anyway.

[Answer]:**A.** Retry on all exceptions (RuntimeError, network errors, timeouts, everything)  

---

## Question 2: What to log during retries
Should the function log each retry attempt, or stay quiet until it either succeeds or gives up?

**A.** Log every retry attempt with the error message  
**B.** Log only when all retries fail  
**C.** No logging at all (handler.py already logs)  
**D.** Other (please describe)

**Recommended: A** - Logging each retry helps diagnose intermittent issues. The existing logger is already set up in gemini_client.py.

[Answer]:**A.** Log every retry attempt with the error message

---

## Question 3: Empty response text handling
If Gemini returns a response object but `response.text` is empty or missing, should we return an empty string or treat it as an error?

**A.** Return empty string "" (the docstring says: reply is "" if there is none)  
**B.** Treat it as an error and retry  
**C.** Raise GeminiAPIError immediately  
**D.** Other (please describe)

**Recommended: A** - The docstring explicitly says to return "" if there is no text. This keeps the function simple and lets handler.py decide how to present empty responses.

[Answer]:**A.** Return empty string "" (the docstring says: reply is "" if there is none) 

---

## Question 4: Duration measurement scope
Should "duration" include only the successful call's time, or the total time including all failed attempts?

**A.** Total time including all retries and waits  
**B.** Only the final successful call's time  
**C.** Other (please describe)

**Recommended: A** - The docstring says "the seconds the call took, including any retries." This gives an honest picture of how long the user waited.

[Answer]:**A.** Total time including all retries and waits 

---

## Assumptions

1. **The @retry decorator timing:** I'll wrap the entire Gemini API call (client creation + generate_content) with tenacity's @retry decorator, which handles both the retry logic and the wait times automatically.

2. **Token count safety:** The response's usage_metadata will always have the three token count fields. If it doesn't, the code will fail (this is a programming error, not a retry-able issue).

3. **API key validation:** If GEMINI_API_KEY is missing or invalid, genai.Client will raise an exception. Since this indicates a configuration problem (not a temporary Gemini issue), it makes sense to retry it the same as any other error—after 3 attempts, GeminiAPIError tells handler.py something is wrong.

4. **GeminiAPIError message:** I'll make the error message brief and descriptive, like "Gemini API failed after 3 attempts" so handler.py can show a friendly version to the user.
