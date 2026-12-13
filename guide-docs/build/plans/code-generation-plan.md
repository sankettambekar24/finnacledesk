# Module 3a: Code Generation Plan

## Steps

### 1. Create the empty input model
- [x] Add a Pydantic `BaseModel` class named `GetMyExpenseClaimsInput` with no fields
- [x] Add a docstring explaining this enforces zero parameters
- [x] Place it after the `SearchHandbookInput` class in `server.py`

**Why:** A Pydantic model with no fields makes the tool's input schema have no properties, which the test `test_the_tool_takes_no_inputs` verifies. This is how we prevent the AI model from being able to name an employee.

### 2. Create the claims reader helper function
- [x] Add function `_get_expense_claims_for(employee_id: str) -> list[dict]`
- [x] Read `data/expense_claims.csv` using Python's `csv.DictReader`
- [x] Filter rows where `employee_id` matches the parameter
- [x] Sort the filtered claims by `submitted_on` descending (newest first)
- [x] Return the list of claim dictionaries

**Why:** This separates the CSV reading logic from the MCP tool function, making each piece simple to understand. The function does one job: get claims for one employee, sorted correctly.

**Note on sorting:** Python's `sorted()` with `reverse=True` on the `submitted_on` string field works because the dates are in YYYY-MM-DD format, which sorts correctly as strings.

### 3. Add the MCP tool function
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str`
- [x] Write docstring for the AI model describing:
  - What it returns (JSON array of expense claims)
  - Each field and its format (dates YYYY-MM-DD, amounts in rupees)
  - That it takes no input
  - That it returns only the requesting employee's claims
- [x] Inside the function:
  - [x] Get asker_id with `getattr(ctx.request_context.meta, "asker_id", None)`
  - [x] If asker_id is None, raise `ValueError("Missing asker_id in request metadata")`
  - [x] Log to stderr: `logger.info("get_my_expense_claims called by %s", asker_id)`
  - [x] Call `_get_expense_claims_for(asker_id)` to get the claims list
  - [x] Return `json.dumps(claims, ensure_ascii=False)`

**Why each part:**
- **Docstring:** The AI model reads this to understand when to call the tool and what it returns
- **getattr with None default:** The meta is an object, not a dict, so we use getattr. If asker_id is missing, we get None instead of an AttributeError
- **ValueError for missing asker:** The test expects an error with "asker" in the message
- **logger.info to stderr:** Following the pattern from `search_handbook`. Logs go to stderr, never stdout
- **ensure_ascii=False:** Matches the existing tool's pattern, allows Unicode in names/vendors

### 4. Add the import for Path if needed
- [x] Check if `from pathlib import Path` is already imported
- [x] If not, add it to the imports section

**Why:** We'll use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` to find the CSV file relative to the server file's location, making it work regardless of where the server runs from.

### 5. Add csv import
- [x] Add `import csv` to the imports section

**Why:** We use Python's built-in `csv.DictReader` to read the claims file.

## Verification After Each Step

After writing the code:
1. Run `uv run pytest tests/test_module3a.py` - all 7 tests should pass
2. Run `uv run tools_check.py --as E017` - should list only EXP-0033
3. Run `uv run tools_check.py --as E012` - should list EXP-0031 and EXP-0027
4. Run `uv run check.py` - all checks should pass

## Code Location

All code goes in `finnacle_mcp_server/server.py`, after the existing `search_handbook` tool (around line 50, after the comment "# Module 3a: add the get_my_expense_claims tool below this line").
