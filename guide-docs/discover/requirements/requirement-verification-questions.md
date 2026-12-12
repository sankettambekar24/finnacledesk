# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on empty or missing reply text
When Gemini returns a response with `usage_metadata` but the `text` attribute is empty or missing (unusual but possible), should we:
- **A) Return an empty string as the reply** (recommended - the response is valid, just empty)
- B) Treat it as a failure and retry
- C) Raise GeminiAPIError immediately
- D) Other (please describe)

**Recommended:** A
**Reason:** If Gemini returns usage_metadata, the call technically succeeded. An empty reply is valid data, not a failure.

[Answer]:  **A) Return an empty string as the reply** (recommended - the response is valid, just empty)

---

## Question 2: What exceptions should trigger a retry?
When calling the Gemini API, which failures should we retry (up to 3 attempts)?
- **A) Any exception at all** (recommended - simple and safe)
- B) Only specific exceptions like network errors, rate limits, and 503s
- C) Only RuntimeError and its subclasses
- D) Other (please describe)

**Recommended:** A
**Reason:** The test file uses generic `RuntimeError`, and catching all exceptions ensures reliability. After 3 attempts, we give up anyway.

[Answer]:  **A) Any exception at all** (recommended - simple and safe)

---

## Question 3: Should we log each retry attempt?
When a call fails and we retry, should we:
- A) Log nothing (silent retries)
- **B) Log at INFO level showing which attempt failed** (recommended - helpful for debugging)
- C) Log at WARNING level for each retry
- D) Other (please describe)

**Recommended:** B
**Reason:** Service desk reliability matters. Logging helps diagnose issues without cluttering logs (INFO level is appropriate).

[Answer]: *B) Log at INFO level showing which attempt failed** (recommended - helpful for debugging)

---

## Question 4: Duration measurement scope
The returned `duration` should measure:
- **A) Total time including all retry attempts** (recommended - true end-to-end time)
- B) Only the successful call's time
- C) Average time across all attempts
- D) Other (please describe)

**Recommended:** A
**Reason:** The function's caller (handler.py) shows this duration to understand the real response time the user experienced.

[Answer]:- **A) Total time including all retry attempts** (recommended - true end-to-end time) 

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **The `@traceable` decorator stays exactly as is** - it's given, and LangSmith reads the `usage_metadata` dict we return
2. **Tenacity's retry decorator goes on a helper function** - since `@traceable` must be the outermost decorator, we'll have `call_gemini()` call a helper with `@retry`
3. **The test's FakeClient is representative** - real Gemini responses have `.text` and `.usage_metadata` with the three token count fields
4. **Empty API key is handled by genai.Client** - we don't need to validate it ourselves; the library will raise an exception
5. **The model name `gemini-3.5-flash-lite` is correct** - even though it's unusual, the given MODEL_NAME is what we'll use
