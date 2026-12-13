"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """The state that flows through the LangGraph."""
    contents: list  # The conversation: list of Content objects
    steps: list  # The "What I did" lines shown to the user
    ai_calls: int  # How many times we've called the model
    input_tokens: int  # Total input tokens across all AI calls
    output_tokens: int  # Total output tokens across all AI calls
    total_tokens: int  # Total tokens across all AI calls
    tool_results: list  # Each tool's name and returned data
    tools: list  # The MCP server's available tools (fetched once)
    tool_calls: list  # The tool calls the model asked for in the last AI call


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
    
    # Define the model step inside answer() so it can access session
    async def model_step(state: AgentState) -> AgentState:
        """Call the AI model and update state."""
        # Fetch tools once if not already done
        if not state["tools"]:
            state["tools"] = await list_tools(session)
        
        # Call the model
        result = await call_model(state["contents"], state["tools"])
        
        # Append the model's Content to the conversation
        state["contents"].append(result["content"])
        
        # Increment AI call count
        state["ai_calls"] += 1
        
        # Add tokens
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        # Append the AI step
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # Store tool calls for the routing edge
        state["tool_calls"] = result["tool_calls"]
        
        return state
    
    # Define the tool step inside answer() so it can access session and asker_id
    async def tool_step_node(state: AgentState) -> AgentState:
        """Call each requested tool and update state."""
        calls_and_results = []
        
        for call in state["tool_calls"]:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
            except Exception as e:
                result = e
            
            seconds = round(time.time() - start, 2)
            
            # Append the tool step
            state["steps"].append(tool_step(call.name, result, seconds))
            
            # Store the tool result
            state["tool_results"].append({"name": call.name, "data": result})
            
            # Collect for tool_reply
            calls_and_results.append((call, result))
        
        # Append the tool reply to the conversation
        state["contents"].append(tool_reply(calls_and_results))
        
        # Clear tool_calls
        state["tool_calls"] = []
        
        return state
    
    # Define the routing edge
    def route_after_model(state: AgentState) -> str:
        """Route after a model call: to tool, or to END."""
        # Stop if we've reached the limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Go to tool step if the model asked for tools
        if state["tool_calls"]:
            return "tool"
        
        # Otherwise we're done
        return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tool", tool_step_node)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add edges
    graph.add_conditional_edges("model", route_after_model)
    graph.add_edge("tool", "model")
    
    # Compile the graph
    app = graph.compile()
    
    # Create initial state
    initial_state: AgentState = {
        "contents": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "tools": [],
        "tool_calls": [],
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Extract the reply from the last model Content
    reply = ""
    for content in reversed(final_state["contents"]):
        if content.role == "model" and content.parts:
            for part in content.parts:
                if part.text and not (hasattr(part, "thought") and part.thought):
                    reply = part.text
                    break
            if reply:
                break
    
    # Return the result
    return {
        "reply": reply,
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
