# Module 3b: Requirements Verification Questions

## Questions

### 1. How should the guard detect staff IDs in the message text?
**A.** Use a regular expression to find patterns like E012 (letter E followed by 3 digits), case-insensitive (Recommended)  
**B.** Check if the message contains any employee ID from the employees.csv file  
**C.** Use an AI model to understand if the message is asking about another employee  
**D.** Look for the exact strings "E012", "E013", etc. with exact case matching  
**E.** Other (please describe)

**Recommendation: A** — A regex pattern `\bE\d{3}\b` (case-insensitive) catches staff IDs like E012 or e012. This is fast, runs before any AI call, and doesn't need to load the CSV. It may catch false positives (like "E999" which doesn't exist), but refusing an impossible ID is harmless and safer than missing a real one.

[Answer]: 

---

### 2. When the guard refuses a message, what should the refusal title and reason say?
**A.** Title: "Cannot access other employees' data", Reason: "You can only view your own expense claims." (Recommended)  
**B.** Title: "Security violation", Reason: "Unauthorized access attempt detected."  
**C.** Title: "Invalid request", Reason: "The employee ID in your message is not allowed."  
**D.** Title: "Access denied", Reason: "You mentioned another employee's ID: {id}"  
**E.** Other (please describe)

**Recommendation: A** — Friendly and clear without sounding alarming. The employee might have typed E012 innocently, not trying to break security. The test checks that refusal has both "title" and "reason" but doesn't specify the exact text.

[Answer]: 

---

### 3. In the LangGraph StateGraph, what should the state TypedDict contain?
**A.** conversation (list of Content), steps (list of dicts), ai_calls (int), tokens (dict with input/output/total), tool_results (list) (Recommended)  
**B.** Only conversation (list of Content) and reply (str)  
**C.** message (str), reply (str), and tool_calls (list)  
**D.** state (dict) containing everything as a nested structure  
**E.** Other (please describe)

**Recommendation: A** — The state needs:
- `conversation`: the list of `types.Content` messages (user, model, tool results) that Gemini sees
- `steps`: the "What I did" list that grows with each AI call and tool call
- `ai_calls`: counter to enforce the 4-call limit
- `tokens`: dict with `input_tokens`, `output_tokens`, `total_tokens` summed across calls
- `tool_results`: list of `{"name": tool_name, "data": result}` for handler.py to add citations

[Answer]: 

---

### 4. How should the routing edge decide where to go after the model step?
**A.** If model asked for tools AND ai_calls < MAX_AI_CALLS: go to tool step; else END (Recommended)  
**B.** If model asked for tools: go to tool step; else END (no call limit check)  
**C.** Always go to tool step (let the tool step decide what to do)  
**D.** If ai_calls < MAX_AI_CALLS: go to tool step; else END (no tool request check)  
**E.** Other (please describe)

**Recommendation: A** — Both conditions must be true to continue:
1. The model asked for tools (there's work to do)
2. We haven't hit the limit yet

If either is false, we end. When we hit the limit, the reply might be empty (the model never got to give a final text answer), which handler.py turns into "I couldn't answer that here. Please contact the Finance team."

[Answer]: 

---

### 5. Should the tool step call tools in parallel or one at a time?
**A.** One at a time, in a simple loop (Recommended)  
**B.** All in parallel using asyncio.gather()  
**C.** In parallel, but only the same tool type together  
**D.** Let LangGraph handle the parallelization  
**E.** Other (please describe)

**Recommendation: A** — For this module, a simple loop calling each tool is enough. The model rarely asks for more than one tool in a single call. Parallel tool calls add complexity and the speed gain is small (the tools are fast CSV reads). The test expects steps in order, which is clearer with sequential calls.

[Answer]: 

---

### 6. What should happen if a tool call fails (raises an exception)?
**A.** Catch it, record the error in tool_results and tool_step(), pass the error to the model in tool_reply(), let the model try again or give up (Recommended)  
**B.** Let the exception propagate up, failing the whole message  
**C.** Catch it and silently skip that tool call  
**D.** Catch it and return a generic "tool failed" message immediately, ending the agent  
**E.** Other (please describe)

**Recommendation: A** — The model might recover by trying a different tool or rephrasing. `tool_reply()` already handles exceptions: it puts `{"error": str(result)}` instead of `{"result": result}` in the function response. The model sees the error and can adapt.

[Answer]: 

---

## Assumptions

1. **Employee ID format**: Staff IDs are always one letter E followed by exactly three digits (E012, E017, etc.). The pattern is consistent in the data files.

2. **Case insensitivity**: Employees might type "e012" or "E012"; both should be caught by the guard and both should match the asker's own ID.

3. **LangGraph version**: We use `langgraph` 1.2.16 as pinned. The API in this version uses `StateGraph`, `add_node`, `add_edge`, `add_conditional_edges`, and `compile()`.

4. **State updates**: Only nodes (steps) can update state. Edges only return strings to choose the next node. This is a LangGraph rule, not a choice.

5. **Tool results format**: Each tool result in the state's `tool_results` list is `{"name": str, "data": any}` where `data` is what the tool returned (a list of dicts for both tools in this project).

6. **Model replies**: After calling tools, the model's next reply is appended to the conversation as a `Content` object (from `call_model()`'s returned `content`), not as raw text. This preserves Gemini 3's internal signatures.

7. **Initial conversation**: The conversation starts with one `Content` from the user: `types.Content(role="user", parts=[types.Part(text=text)])`.

8. **No streaming**: The model and tools are called with `await`, not streamed. Each call completes before the next one starts.

9. **ask.py**: This command-line tool already exists and works. We don't need to change it; it calls `handler.handle()` just like the chat page does.

10. **Handler integration**: `handler.py` doesn't change. It calls `guard.refusal_for()` first, then `agent.answer()`. The agent's returned dict has the keys handler.py expects: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`.
