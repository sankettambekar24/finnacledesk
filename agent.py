"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state as it moves through the graph."""
    conversation: list[types.Content]
    steps: list[dict]
    ai_calls: int
    tokens: dict
    tool_results: list[dict]


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Define the model step as a closure so it can access session
    async def model_step_node(state: State) -> State:
        """Call the AI model with the current conversation and available tools."""
        tools = await list_tools(session)
        result = await call_model(state["conversation"], tools)
        
        # Append the model's reply to the conversation (unchanged, preserves Gemini signatures)
        state["conversation"].append(result["content"])
        
        # Increment the AI call counter
        state["ai_calls"] += 1
        
        # Add the AI step to the timeline
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # Sum the tokens
        usage = result["usage_metadata"]
        state["tokens"]["input_tokens"] += usage["input_tokens"]
        state["tokens"]["output_tokens"] += usage["output_tokens"]
        state["tokens"]["total_tokens"] += usage["total_tokens"]
        
        return state
    
    # Define the tool step as a closure so it can access session and asker_id
    async def tool_step_node(state: State) -> State:
        """Execute the tools the model requested."""
        # Get the last message (the model's reply with tool calls)
        last_message = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_message.parts if part.function_call]
        
        calls_and_results = []
        
        # Execute each tool call
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
                error = None
            except Exception as e:
                result = e
                error = e
            
            elapsed = round(time.time() - start, 2)
            
            # Record the tool result for citation extraction
            state["tool_results"].append({
                "name": call.name,
                "data": result if error is None else None
            })
            
            # Add the tool step to the timeline
            state["steps"].append(tool_step(call.name, result, elapsed))
            
            # Keep track for tool_reply
            calls_and_results.append((call, result))
        
        # Create the tool results message for Gemini
        tool_results_content = tool_reply(calls_and_results)
        state["conversation"].append(tool_results_content)
        
        return state
    
    # Define the routing function
    def should_continue(state: State) -> str:
        """Decide whether to call tools or end."""
        # Get the last message (the model's reply)
        last_message = state["conversation"][-1]
        
        # Check if it has tool calls
        has_tool_calls = any(part.function_call for part in last_message.parts if hasattr(part, 'function_call'))
        
        # Check if we're under the call limit
        under_limit = state["ai_calls"] < MAX_AI_CALLS
        
        # Continue to tool step only if both conditions are true
        if has_tool_calls and under_limit:
            return "tool_step"
        else:
            return "END"
    
    # Build the graph
    graph = StateGraph(State)
    
    # Add the nodes
    graph.add_node("model_step", model_step_node)
    graph.add_node("tool_step", tool_step_node)
    
    # Add edges
    graph.add_conditional_edges(
        "model_step",
        should_continue,
        {
            "tool_step": "tool_step",
            "END": END
        }
    )
    graph.add_edge("tool_step", "model_step")
    
    # Set the entry point
    graph.set_entry_point("model_step")
    
    # Compile the graph
    app = graph.compile()
    
    # Initialize the state with the user's message
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "tokens": {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0},
        "tool_results": []
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Extract the reply from the last model message
    reply = ""
    for message in reversed(final_state["conversation"]):
        if message.role == "model":
            reply = "".join(part.text for part in message.parts if hasattr(part, 'text') and part.text).strip()
            break
    
    # Return the result in the format handler.py expects
    return {
        "reply": reply,
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["tokens"]["input_tokens"],
        "output_tokens": final_state["tokens"]["output_tokens"],
        "total_tokens": final_state["tokens"]["total_tokens"],
        "tool_results": final_state["tool_results"]
    }
