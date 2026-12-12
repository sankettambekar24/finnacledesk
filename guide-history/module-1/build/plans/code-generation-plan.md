# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Create the helper function `_call_with_retry()`
- [x] Define `_call_with_retry(message_text: str, system_instruction: str, api_key: str)` above `call_gemini()`
- [x] Add the `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- [x] Add a `before_sleep` callback to log retry attempts at INFO level
- [x] Inside the function:
  - Create the Gemini client: `client = genai.Client(api_key=api_key)`
  - Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
  - Return the response object

**Why:** This function does the actual API call. The `@retry` decorator automatically retries on any exception.

### Step 2: Implement the main `call_gemini()` function body
- [x] Get the API key: `api_key = os.getenv("GEMINI_API_KEY")`
- [x] Record the start time: `start_time = time.time()`
- [x] Wrap the helper call in try/except:
  - Try: call `response = _call_with_retry(message_text, system_instruction, api_key)`
  - Except `tenacity.RetryError`: raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`
  - Except any other exception: re-raise it (shouldn't happen, but be safe)
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Extract the reply text: `reply = getattr(response, "text", "")` (handles missing text attribute)
- [x] Extract usage metadata: `usage = response.usage_metadata`
- [x] Build and return the result dict with three keys:
  - `"reply"`: the reply text
  - `"usage_metadata"`: dict with `input_tokens`, `output_tokens`, `total_tokens`
  - `"duration"`: the duration in seconds

**Why:** This function manages timing and error handling, leaving the retry logic to the helper.

### Step 3: Run the tests
- [x] Run `uv run pytest tests/test_module1.py` - all 6 non-live tests should pass
- [x] Check the test output shows 6 passed, 1 skipped

### Step 4: Test with real Gemini API
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012`
- [x] Verify the output shows a reply and usage with token counts > 0

### Step 5: Run all checks
- [x] Run `uv run check.py`
- [x] Verify all 7 checks pass

## Technical Details

**Import needed:** `from tenacity import retry, stop_after_attempt, wait_exponential, RetryError, before_sleep_log`

**Token count mapping:**
- `response.usage_metadata.prompt_token_count` → `input_tokens`
- `response.usage_metadata.candidates_token_count` → `output_tokens`
- `response.usage_metadata.total_token_count` → `total_tokens`

**Error handling:** Only `tenacity.RetryError` is caught (raised after 3 failed attempts). It's converted to `GeminiAPIError` so `handler.py` can show a friendly message.

**Logging:** Use `before_sleep_log(logger, logging.INFO)` in the retry decorator to automatically log each retry attempt.
