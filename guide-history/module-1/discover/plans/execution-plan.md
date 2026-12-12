# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` (modify)
Fill in the body of `call_gemini(message_text, system_instruction)` to:
- Create a helper function `_call_with_retry()` decorated with `@retry` from tenacity
- In the helper: create the Gemini client, call `generate_content()`, extract token counts
- In the main function: measure total duration, call the helper, handle `RetryError` by raising `GeminiAPIError`

**Why a helper function:** The `@traceable` decorator must stay outermost on `call_gemini()` so LangSmith sees the full call. The `@retry` decorator goes on the helper so tenacity can retry the API call itself.

## Tests to Write

No new test files needed - all tests exist in the locked `tests/test_module1.py`. We will run:
1. `uv run pytest tests/test_module1.py` - all 7 tests (6 with fake client, 1 live skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - real call showing token counts
3. `uv run check.py` - all 7 validation checks

## What We Will NOT Do

- Change any of the given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`)
- Modify the `@traceable` decorator or its parameters
- Change library versions in `pyproject.toml`
- Add conversation history handling (that's Module 3)
- Add image support (future module)
- Validate or transform the API key (let the library handle it)

## Implementation Order

1. Write the helper function `_call_with_retry()` with retry decorator and API call
2. Fill in `call_gemini()` to measure time and call the helper
3. Run all tests to verify
4. Test through CLI and check.py for integration verification

## Deliverable

One function implementation in `gemini_client.py` that makes all tests pass and all checks pass.
