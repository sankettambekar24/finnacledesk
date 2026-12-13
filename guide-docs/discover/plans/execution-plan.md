# Module 3b: Execution Plan

## Files to Change

### 1. `guard.py`
**What changes:** Fill in the `refusal_for(text, asker_id)` function.

**Why:** This file is a stub with just the function signature and a NotImplementedError. The module prompt says to fill this empty function.

**What will be added:**
- Import `re` for regular expression matching
- Compile a regex pattern to find staff IDs: `\bE\d{3}\b` (case-insensitive)
- Find all staff IDs in the message text
- Check if any found ID is different from the asker's ID (case-insensitive comparison)
- If yes, return `{"title": "Cannot access other employees' data", "reason": "You can only view your own expense claims."}`
- If no, return `None`

**Estimated lines:** About 10-15 lines of code.

### 2. `agent.py`
**What changes:** Fill in the `answer(session, text, asker_id)` function.

**Why:** This file is a stub with the function signature, the MAX_AI_CALLS constant, and a NotImplementedError. The module prompt says to fill this empty function.

**What will be added:**
- Import LangGraph components: `StateGraph`, `START`, `END` from `langgraph.graph`
- Import `TypedDict` from `typing` for the state type
- Import the helper functions from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Import `types` from `google.genai` for `Content` and `Part`
- Import `time` for timing tool calls
- Define a `State` TypedDict with: `conversation`, `steps`, `ai_calls`, `tokens`, `tool_results`
- Define `model_step(state)` async function that:
  - Gets the tools list
  - Calls the model with the conversation
  - Appends the model's content to conversation
  - Adds an ai_step to steps
  - Increments ai_calls
  - Adds tokens to the totals
  - Returns the updated state
- Define `tool_step(state)` async function that:
  - Gets the tool_calls from the last model reply
  - For each tool call:
    - Times the call
    - Calls `call_tool()` with session, name, args, asker_id
    - Adds to tool_results
    - Adds a tool_step to steps
  - Creates the tool_reply Content with all results
  - Appends it to conversation
  - Returns the updated state
- Define `should_continue(state)` function that:
  - Gets the last model reply
  - If it has tool_calls AND ai_calls < MAX_AI_CALLS, returns "tool_step"
  - Otherwise returns "END"
- Build the StateGraph:
  - Add "model_step" node
  - Add "tool_step" node
  - Add conditional edge from "model_step" using should_continue
  - Add edge from "tool_step" to "model_step"
  - Set "model_step" as entry point
  - Compile the graph
- Initialize the state with the user's message in conversation
- Invoke the graph with the initial state
- Extract and return the final result dict

**Estimated lines:** About 80-100 lines total.

## Tests to Run

### 1. Module tests
**Command:** `uv run pytest tests/test_module3b.py`

**What it verifies:**
- Guard refuses messages with other employee IDs
- Guard allows messages with no ID or the asker's own ID
- Refused messages make no AI or tool calls
- Agent calls tools and answers correctly
- Steps are in the correct order
- Token counting works
- Agent stops after 4 AI calls
- Two messages in a row work through the chat page

### 2. Integration check - handbook search
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**What it verifies:** The agent calls search_handbook and cites FIN-001 in the reply.

### 3. Integration check - claims tool
**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**What it verifies:** The agent calls get_my_expense_claims and mentions EXP-0033 in the reply.

### 4. Integration check - guard refusal
**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**What it verifies:** The message is refused with no AI call and no tool call in steps.

### 5. System validation
**Command:** `uv run check.py`

**What it verifies:** All system checks pass, confirming the new code doesn't break existing functionality.

## What Will Not Be Done

1. **No changes to given files**: `mcp_runtime.py`, `model_tools.py`, `handler.py`, and `tests/test_module3b.py` are not changed.

2. **No conversation memory**: The agent doesn't keep conversation history across messages. Each message is independent. This is in the full build only.

3. **No questions back to the user**: The agent doesn't ask clarifying questions. It either answers with the available tools or says it couldn't answer.

4. **No YAML allow-list**: There's no configuration file for allowed employee pairs. The guard uses a simple rule: only your own ID is allowed.

5. **No new tools**: We're not adding more MCP tools. The two existing tools (search_handbook, get_my_expense_claims) are enough for this module.

6. **No streaming**: The model and tools are called with `await`, not streamed. The whole response comes back at once.

7. **No retry logic for the agent**: If the agent reaches the call limit without an answer, it returns whatever state it has. Handler.py turns an empty reply into the "contact Finance team" fallback.

8. **No web search or external APIs**: The agent only uses the two MCP tools. It doesn't call external services beyond Gemini.

## Work Estimate

This is **two small units of work**:
1. Guard function (simple regex check): 10-15 lines
2. Agent function (LangGraph loop): 80-100 lines

**Time to code:** 30-40 minutes  
**Time to test:** 10-15 minutes (tests use fake model, so no API calls)  
**Total:** Under 1 hour of actual work
