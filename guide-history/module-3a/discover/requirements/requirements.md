# Module 3a: Requirements

## Goal

Add a tool to the MCP server that lets an AI model retrieve an employee's own expense claims. The tool enforces data privacy: an employee sees only their own claims, with no way for the model to request another employee's data.

## Functional Requirements

**FR1: Personal claims retrieval**  
The tool returns all expense claims for the requesting employee, sorted newest first by submission date (`submitted_on` field, descending).

**FR2: No input parameters**  
The tool accepts zero inputs. The model cannot specify which employee's claims to retrieve. This is enforced with a Pydantic model that has no fields.

**FR3: Asker identification from metadata**  
The tool reads who is asking from `ctx.request_context.meta.asker_id` (an object attribute, not a dictionary key). The desk's runtime puts this value in the metadata when calling the tool.

**FR4: Complete claim data**  
Each claim in the response includes all CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are in YYYY-MM-DD format, amounts are in rupees.

**FR5: Empty result handling**  
If the requesting employee has no claims (or the employee ID doesn't exist), the tool returns an empty JSON list `[]`.

**FR6: JSON response format**  
The tool returns a JSON array of claim objects. Example:
```json
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": "1840",
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  }
]
```

## Guardrails

**GR1: Privacy enforcement through design**  
The tool has no parameter that accepts an employee ID. The AI model writes the tool's arguments, so giving it no way to name an employee means it cannot request another employee's data, no matter how the user phrases the question.

**GR2: Server-side identity verification**  
The asker ID comes from the request metadata, which the desk's runtime sets. The model never sees or controls this value. This prevents prompt injection attacks where a user might try to trick the model into requesting someone else's claims.

**GR3: Missing asker rejection**  
If `asker_id` is not present in the request metadata, the tool raises an error with a message containing the word "asker". The tool never attempts to guess who is asking or return unfiltered data.

**GR4: Standard error logging only**  
All logging goes to `stderr`. The MCP server communicates over `stdout`, so any print to `stdout` would corrupt the protocol and break the connection.

## Testing

**T1: Tool existence** (test_the_tool_exists)  
Verify `get_my_expense_claims` appears in the MCP server's tool list.

**T2: Privacy filter** (test_an_employee_sees_only_their_own_claims)  
Call as E017, verify only claim EXP-0033 returns (no other employee's claims).

**T3: Sorting** (test_claims_come_newest_first)  
Call as E012, verify claims come back as [EXP-0031, EXP-0027] (submitted 2026-12-02 and 2026-11-21 respectively).

**T4: Field completeness** (test_each_claim_has_the_described_fields)  
Verify each claim has all eight fields with correct date format.

**T5: Zero inputs** (test_the_tool_takes_no_inputs)  
Verify the tool's input schema has no properties.

**T6: Missing asker** (test_a_call_with_no_asker_is_refused)  
Call without metadata, verify it returns an error containing "asker".

**T7: Unknown employee** (test_an_unknown_employee_gets_no_claims)  
Call as E999 (not in data), verify empty list returns.

**T8: Integration check**  
Run `uv run tools_check.py --as E017` and verify it lists EXP-0033 only.

**T9: Integration check**  
Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027 only.

**T10: System check**  
Run `uv run check.py` and verify all checks pass (this confirms the tool doesn't break existing functionality).
