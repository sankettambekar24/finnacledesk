# Requirements - Module 1: The Gemini Call

## Goal
Implement the `call_gemini()` function in `gemini_client.py` so FinnacleDesk can send employee questions to Google's Gemini AI and show reliable answers with accurate token counts for cost tracking.

## Functional Requirements

### FR1: Send question to Gemini and return the answer
The function accepts a message text and system instruction, calls Gemini's API using the official `google-genai` library, and returns the AI's reply text.

**How it's tested:** `test_it_returns_the_answer()` sends "What is my meal limit?" and verifies the reply comes back. `test_live_gemini_answers()` (when run with RUN_LIVE=1) confirms the real API responds.

### FR2: Return real token counts, never estimated
The function reads three token counts from Gemini's response metadata (input tokens, output tokens, total tokens) and returns them in a dict with keys `input_tokens`, `output_tokens`, `total_tokens`. These numbers come directly from the API's `usage_metadata` fields: `prompt_token_count`, `candidates_token_count`, `total_token_count`.

**Why this matters:** LangSmith calculates cost from these counts. Wrong counts mean wrong billing data.

**How it's tested:** `test_it_returns_the_real_token_counts()` checks the returned dict has all three counts with the exact values from the fake response.

### FR3: Retry failed calls automatically, up to 3 attempts total
If a call to Gemini fails (network error, rate limit, server overload, any exception), the function waits briefly and tries again. It makes at most 3 attempts in all, with exponentially growing wait times (1 second, then up to 4 seconds). After 3 failures, it raises `GeminiAPIError` with a short message.

**Why this matters:** AI services have temporary hiccups. Retrying makes FinnacleDesk reliable without bothering employees.

**How it's tested:** `test_a_failure_is_retried()` makes the first call fail and the second succeed, verifying 2 calls were made. `test_it_gives_up_after_three_attempts()` makes all calls fail and checks exactly 3 attempts were made before raising `GeminiAPIError`.

### FR4: Report total duration including retries
The function returns the wall-clock time (in seconds) from when it started until it finished, including all retry waits. This shows the actual delay the employee experienced.

**How it's tested:** `test_it_reports_how_long_the_call_took()` checks the returned `duration` is a number >= 0.

### FR5: Pass message and instruction to Gemini correctly
The function uses `genai.Client` with the API key from the `GEMINI_API_KEY` environment variable, calls `client.models.generate_content()` with the model name, the message text as `contents`, and the system instruction wrapped in `types.GenerateContentConfig(system_instruction=...)`.

**How it's tested:** `test_it_sends_the_question_and_the_instruction()` inspects the fake client's call record and verifies the model name, message text, and system instruction were sent.

### FR6: Handle empty replies as valid
If Gemini returns usage metadata but the reply text is empty or missing, return an empty string `""` as the reply. This is not a failure.

**How it's tested:** Implicitly covered by FR2's test - if usage_metadata exists, the call succeeded.

## Guardrails

### G1: API key stays secret
The API key is read from `.env` using `os.getenv("GEMINI_API_KEY")`. The key must never be printed to logs, written to files, or included in error messages.

**How it's enforced:** The code only passes the key to `genai.Client(api_key=...)`. It's never assigned to a variable that could be logged. At the Finish stage, we run a grep command on staged files to verify no key leaked: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing.

### G2: LangSmith tracing stays intact
The existing `@traceable` decorator on `call_gemini()` must remain exactly as given. It tells LangSmith to record each call with its model name, tokens, and cost. The decorator reads token counts from the `usage_metadata` key in the returned dict.

**How it's enforced:** The code doesn't touch the decorator line. The function returns a dict with the `usage_metadata` structure LangSmith expects.

### G3: Retry logic follows tenacity pattern
The retry uses tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. This ensures predictable behavior and testability.

**How it's enforced:** A helper function `_call_with_retry()` has the `@retry` decorator. The main `call_gemini()` calls the helper and wraps it with timing and error handling.

## Summary of Tests

| Test | Verifies |
|------|----------|
| `test_it_returns_the_answer` | FR1: reply text comes back |
| `test_it_returns_the_real_token_counts` | FR2: usage_metadata has correct counts |
| `test_it_sends_the_question_and_the_instruction` | FR5: API called with right params |
| `test_it_reports_how_long_the_call_took` | FR4: duration is returned |
| `test_a_failure_is_retried` | FR3: one failure causes retry |
| `test_it_gives_up_after_three_attempts` | FR3: stops after 3 attempts |
| `test_live_gemini_answers` | FR1 + FR2: real API works |

All tests use a fake Gemini client except the live test, so no API key is needed during development.
