# Module 3a: Execution Plan

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What changes:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Why:** This is the MCP server file where tools are registered. The module prompt says to add the tool here, following the pattern of `search_handbook`.

**What will be added:**
- An empty Pydantic input model (class with no fields) to enforce zero parameters
- A helper function to read and filter the expense claims CSV
- The `@mcp.tool()` decorated function with:
  - A docstring describing what it returns (for the AI model)
  - Logic to get the asker_id from metadata
  - Error handling for missing asker_id
  - Call to the helper function to get filtered, sorted claims
  - JSON serialization of the result

**Estimated lines:** Approximately 40-50 lines total.

## Tests to Run

### 1. Module tests
**Command:** `uv run pytest tests/test_module3a.py`

**What it verifies:**
- The tool exists in the MCP server's tool list
- E017 sees only their claim (EXP-0033)
- E012's claims come newest first (EXP-0031, EXP-0027)
- Each claim has all required fields
- The tool's input schema has no properties
- Calls without asker_id fail with an error mentioning "asker"
- Unknown employees get an empty list

### 2. Integration check for E017
**Command:** `uv run tools_check.py --as E017`

**What it verifies:** The tool returns only EXP-0033 when called through the MCP runtime as E017.

### 3. Integration check for E012
**Command:** `uv run tools_check.py --as E012`

**What it verifies:** The tool returns EXP-0031 and EXP-0027 (and no other employee's claims) when called as E012.

### 4. System validation
**Command:** `uv run check.py`

**What it verifies:** The new tool doesn't break existing functionality (chat page, employees endpoint, Gemini, handbook search).

## What Will Not Be Done

1. **No changes to `mcp_runtime.py`**: It already passes `asker_id` in the metadata correctly.

2. **No changes to `tests/test_module3a.py`**: The tests are locked.

3. **No changes to the CSV files**: The data is synthetic and given.

4. **No validation of employee existence**: The tool filters claims by employee_id directly. If an employee isn't in the claims CSV, they get an empty list. We won't cross-reference with `employees.csv`.

5. **No new dependencies**: Python's built-in `csv` module handles CSV reading. We use only libraries already in `pyproject.toml`.

6. **No agent logic yet**: Module 3b will build the agent that decides when to call this tool. For now, we're just making the tool available.

7. **No chat page testing**: The module prompt says to check with the command-line tools (`tools_check.py`), not through the chat page, because the agent doesn't exist yet.

## Work Estimate

This is **one small unit of work**: add one tool function and its helper to an existing file. No new files, no architectural changes, no dependencies.

**Time to code:** 10-15 minutes  
**Time to test:** 5 minutes  
**Total:** Under 20 minutes of actual work
