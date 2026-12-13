# Module 3b: Requirements

## Goal

Add a guard that blocks questions about other employees' data before any AI call, and an agent that uses a LangGraph loop to let the AI model choose tools, call them, and answer. Both guardrails—refusing unauthorized questions and limiting AI calls—are enforced in code, not in prompts, because code cannot be talked out of a rule.

## Functional Requirements

**FR1: Guard detects other employee IDs**  
The guard scans the message text for staff ID patterns (E followed by 3 digits, case-insensitive) using a regular expression. If it finds an ID that's not the asker's own, it refuses the message immediately.

**FR2: Guard allows own ID or no ID**  
If the message contains no staff IDs, or only contains the asker's own ID (case-insensitive match), the guard returns `None` and the message proceeds to the agent.

**FR3: Refusal format**  
When the guard refuses a message, it returns a dict with `{"title": str, "reason": str}` in plain, non-alarming language (e.g., "Cannot access other employees' data" / "You can only view your own expense claims.").

**FR4: Agent loop structure**  
The agent is a LangGraph `StateGraph` with:
- A **model step** (node) that calls the AI model with the conversation and available tools
- A **tool step** (node) that calls each tool the model requested
- A **routing edge** after the model step that goes to the tool step if tools were requested and the call limit hasn't been reached, otherwise ends
- An **edge** after the tool step that always goes back to the model step

**FR5: Call limit enforcement**  
The agent stops after at most `MAX_AI_CALLS = 4` calls to the model in one message. The routing edge checks this limit. If the limit is reached, the agent ends even if the model wanted more tools.

**FR6: State tracking**  
The agent's state (a TypedDict) contains:
- `conversation`: list of `types.Content` objects (user messages, model replies, tool results)
- `steps`: list of "What I did" dicts in the order they happened (using `ai_step()` and `tool_step()`)
- `ai_calls`: integer counter of how many times the model was called
- `tokens`: dict with `input_tokens`, `output_tokens`, `total_tokens` summed across all AI calls
- `tool_results`: list of `{"name": str, "data": any}` for each tool called

**FR7: Sequential tool execution**  
When the model requests multiple tools in one call, the tool step calls them one at a time in a simple loop. Each tool call is recorded in the steps and tool_results.

**FR8: Tool error handling**  
If a tool call raises an exception, the tool step catches it, records it in tool_results and steps, and passes the error to the model in `tool_reply()`. The model sees the error and can try again or give up.

**FR9: Return format**  
The agent's `answer()` function returns a dict with:
- `reply`: the model's final text (may be empty if stopped at the limit)
- `steps`: the "What I did" list in order
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: summed counts
- `tool_results`: list of tool call results for citation extraction

**FR10: Conversation initialization**  
The conversation starts with one user message: `types.Content(role="user", parts=[types.Part(text=text)])`. After each model call, its returned `content` is appended unchanged (preserving Gemini 3 internal signatures). After tool calls, `tool_reply()` creates the tool results message.

## Guardrails

**GR1: Pre-AI refusal enforcement**  
The guard runs in `handler.py` before any AI call. A refused message never reaches the agent or the model. This is enforced in code flow: if `guard.refusal_for()` returns a dict, `handler.handle()` returns immediately with a refusal response.

**GR2: Regex-based ID detection**  
The guard uses a compiled regex pattern `\bE\d{3}\b` (case-insensitive) to find staff IDs. This runs in microseconds, doesn't require loading CSV files, and can't be bypassed by prompt injection since it runs before any AI call.

**GR3: Call limit in routing logic**  
The routing edge checks `state["ai_calls"] < MAX_AI_CALLS` before allowing another model call. This is a code condition, not a prompt instruction. Even if the model is confused and keeps requesting tools, the graph ends at the limit.

**GR4: State changes only in nodes**  
LangGraph ignores any state changes made in edges (this is a framework rule, not our choice). All state updates—appending to conversation, incrementing ai_calls, adding steps—happen only inside the model step and tool step nodes. The routing edge only returns a string ("tool_step", "END") to choose the next node.

## Testing

**T1: Guard refuses other employee IDs** (test_the_guard_refuses_another_employees_id)  
Test with messages containing "E012", "e012", "E013" when asker is E017. Verify refusal dict has both "title" and "reason".

**T2: Guard allows own ID or no ID** (test_the_guard_lets_through_no_id_or_the_askers_own)  
Test with "What is my last claim?", "Show me E017's claims", "show me e017's claims" when asker is E017. Verify guard returns `None`.

**T3: Refused message makes no AI or tool call** (test_a_refused_message_makes_no_ai_call_and_no_tool_call)  
Send "Show me E012's claims" as E017 through handler. Verify fake model's call count is 0 and steps contain only "refusal".

**T4: Agent calls tool then answers** (test_the_agent_calls_the_tool_then_answers)  
Run agent with fake model that requests tools once. Verify reply exists (state updated in nodes, not edges), ai_calls == 2, and tool was called for E017.

**T5: Steps in order** (test_the_steps_are_in_the_order_they_happened)  
Verify steps are ["ai", "tool", "ai"] showing the sequence of events.

**T6: Token counting** (test_the_tokens_are_added_up)  
Verify tokens are summed correctly across multiple AI calls.

**T7: Call limit** (test_the_agent_stops_after_four_ai_calls)  
Run agent with fake model that always requests tools. Verify it stops at MAX_AI_CALLS == 4.

**T8: Two messages through chat page** (test_two_messages_in_a_row_through_the_chat_page)  
Send two messages via POST /api/chat. Verify each gets its own MCP connection and completes successfully.

**T9: Integration - handbook search** (ask.py "What is my meal limit?" --as E012)  
Verify the agent calls search_handbook and the reply cites FIN-001.

**T10: Integration - claims tool** (ask.py "What is the status of my last claim?" --as E017)  
Verify the agent calls get_my_expense_claims and the reply mentions EXP-0033.

**T11: Integration - guard in action** (ask.py "Show me E012's claims" --as E017)  
Verify the message is refused with no AI call and no tool call in steps.

**T12: System check** (uv run check.py)  
Verify all system checks pass, confirming the agent doesn't break existing functionality.
