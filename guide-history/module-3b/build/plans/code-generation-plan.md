# Module 3b: Code Generation Plan

## Steps

### 1. Implement guard.refusal_for() in guard.py
- [x] Import `re` module for regular expressions
- [x] Compile regex pattern `\bE\d{3}\b` with `re.IGNORECASE` flag
- [x] Use `findall()` to get all staff IDs in the message text
- [x] Normalize the asker_id to uppercase for comparison
- [x] Check if any found ID (uppercased) differs from the asker's ID
- [x] If yes, return dict with title "Cannot access other employees' data" and reason "You can only view your own expense claims."
- [x] If no, return `None`

**Why each part:**
- **Regex pattern `\bE\d{3}\b`:** The `\b` word boundaries ensure we match complete IDs, not substrings. `E` matches the letter, `\d{3}` matches exactly three digits. This catches E012, e012, E999, etc.
- **IGNORECASE flag:** Employees might type lowercase (e012), so we match case-insensitively.
- **Uppercase normalization:** Python's `re.IGNORECASE` finds matches regardless of case, but to compare the found IDs with the asker's ID, we normalize both to uppercase (E012 == e012 after uppercasing).
- **Return dict vs None:** Handler.py checks `if refusal:` so returning None means "allow this message through."

### 2. Import required modules in agent.py
- [x] Import from `langgraph.graph`: `StateGraph`, `START`, `END`
- [x] Import from `typing`: `TypedDict`
- [x] Import from `google.genai`: `types`
- [x] Import `time` for timing tool calls
- [x] Import from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`

**Why:** These are the building blocks for the LangGraph agent. We need LangGraph to build the state machine, TypedDict to define the state structure, types for Gemini's Content objects, and the helpers from model_tools.

### 3. Define the State TypedDict in agent.py
- [x] Create class `State(TypedDict)` with fields:
  - [x] `conversation: list[types.Content]`
  - [x] `steps: list[dict]`
  - [x] `ai_calls: int`
  - [x] `tokens: dict`
  - [x] `tool_results: list[dict]`

**Why:** LangGraph requires a typed state. Each field has a purpose:
- `conversation`: the messages Gemini sees (user, model, tool results)
- `steps`: the "What I did" timeline for the UI
- `ai_calls`: counter to enforce the 4-call limit
- `tokens`: summed token usage across all AI calls
- `tool_results`: data for handler.py to extract citations

### 4. Implement model_step(state: State) in agent.py
- [x] Make it an async function that takes `state: State` and returns `State`
- [x] Get the session from somewhere (passed through state or as a closure)
- [x] Call `await list_tools(session)` to get available tools
- [x] Call `await call_model(state["conversation"], tools)` to get the model's response
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Create an ai_step and append to `state["steps"]`
- [x] Add `result["usage_metadata"]` tokens to `state["tokens"]`
- [x] Return the updated state

**Why each part:**
- **Async:** call_model() is async, so this must be too
- **list_tools():** The model needs to know what tools are available
- **Append result["content"]:** Gemini needs its own reply back unchanged (preserves internal signatures)
- **Increment ai_calls:** Used by the routing edge to enforce the limit
- **ai_step():** Records what happened for the UI
- **Sum tokens:** Total cost tracking across the conversation

**Note on session:** The session needs to be accessible in the step. We'll pass it through the state or create a closure.

### 5. Implement tool_step(state: State) in agent.py
- [x] Make it an async function that takes `state: State` and returns `State`
- [x] Get the last message from `state["conversation"]` (the model's reply)
- [x] Extract `tool_calls` from that message's parts
- [x] For each tool call:
  - [x] Record start time with `time.time()`
  - [x] Try to call `await call_tool(session, call.name, call.args, asker_id)` and catch exceptions
  - [x] Record elapsed time
  - [x] Append `{"name": call.name, "data": result_or_error}` to `state["tool_results"]`
  - [x] Create a tool_step() and append to `state["steps"]`
- [x] Create the tool results message with `tool_reply(calls_and_results)`
- [x] Append it to `state["conversation"]`
- [x] Return the updated state

**Why each part:**
- **Get last message:** The most recent Content has the tool_calls we need to execute
- **Loop through tool_calls:** Execute each tool the model requested
- **Try/catch:** A tool might fail; we catch it and pass the error to the model
- **tool_reply():** Converts results into the format Gemini expects
- **Sequential execution:** Simpler than parallel, and steps stay in order

### 6. Implement should_continue(state: State) routing function in agent.py
- [x] Make it a regular (not async) function that takes `state: State` and returns `str`
- [x] Get the last message from `state["conversation"]`
- [x] Check if it has any tool_calls in its parts
- [x] Check if `state["ai_calls"] < MAX_AI_CALLS`
- [x] If both conditions are true, return `"tool_step"`
- [x] Otherwise return `"END"`

**Why:**
- **Not async:** Routing functions must be synchronous in LangGraph
- **Two conditions:** Only continue if the model asked for tools AND we haven't hit the limit
- **Return string:** LangGraph uses the returned string to pick the next node

### 7. Build and compile the StateGraph in agent.answer()
- [x] Create initial state with user's message in conversation
- [x] Create a closure or pass session and asker_id through state
- [x] Create `graph = StateGraph(State)`
- [x] Add nodes: `graph.add_node("model_step", model_step_closure)`
- [x] Add nodes: `graph.add_node("tool_step", tool_step_closure)`
- [x] Add conditional edge: `graph.add_conditional_edges("model_step", should_continue_closure, {"tool_step": "tool_step", "END": END})`
- [x] Add edge: `graph.add_edge("tool_step", "model_step")`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Extract reply from the last model message in conversation
- [x] Return dict with reply, steps, ai_calls, tokens, tool_results

**Why each part:**
- **Closure or state:** The step functions need access to `session` and `asker_id`. We can create closures that capture these or add them to state.
- **Conditional edge:** Routes based on should_continue's return value
- **Edge from tool to model:** After calling tools, always go back to the model
- **Entry point:** Start at the model step
- **ainvoke:** Runs the graph asynchronously with the initial state
- **Extract reply:** Get the final text from the last model message

### 8. Handle the session and asker_id scope
- [x] Decide: add `session` and `asker_id` to State, or create closures
- [x] If using closures: define model_step, tool_step, should_continue inside answer() so they can access session and asker_id
- [x] If using state: add `session` and `asker_id` fields to State TypedDict (but they're not simple JSON types, so closure is cleaner)

**Recommendation: Use closures** — Define the three functions inside `answer()` so they close over `session` and `asker_id`. This is cleaner than passing the session through state (session is an MCP ClientSession object, not a simple type).

## Verification After Code

After writing the code:
1. Run `uv run pytest tests/test_module3b.py` - all tests should pass
2. Run `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
3. Run `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
4. Run `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI/tool calls
5. Run `uv run check.py` - all checks should pass

## Code Location

- `guard.py`: Fill in the `refusal_for()` function (around line 4)
- `agent.py`: Fill in the `answer()` function (around line 15), keeping MAX_AI_CALLS = 4 unchanged
