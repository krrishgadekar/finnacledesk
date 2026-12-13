# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py`
**What:** Fill in `refusal_for(text, asker_id)`.

**How:** Use a regex pattern to find all staff IDs in the format E### or e### (letter E followed by exactly 3 digits). Convert the asker_id to uppercase for case-insensitive comparison. If any found ID is not the asker's ID, return `{"title": "...", "reason": "..."}` explaining that questions about other employees' data are not allowed. Otherwise return None.

**Why:** The guard must catch variations like E012 and e012, but only refuse if the ID is not the asker's own. A regex makes this precise: `\b[Ee]\d{3}\b` matches the exact format without catching false positives like E12 or E0123.

### 2. `agent.py`
**What:** Fill in `answer(session, text, asker_id)` as a LangGraph StateGraph.

**How:** Define a state TypedDict with contents (the conversation), steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results, and tools (the MCP server's available tools). Create two step functions:

- **model_step(state):** Call `list_tools(session)` once to get the available tools, then call `call_model(state["contents"], state["tools"])`. Append the model's Content to contents, increment ai_calls, add the tokens, append an ai_step, and store any tool_calls the model requested. Return the updated state.

- **tool_step(state):** For each tool_call in state, call `call_tool(session, call.name, call.args, asker_id)`, append a tool_step, and collect the result. Append `tool_reply(calls_and_results)` to contents. Return the updated state.

Create a routing edge function that checks after the model step: if ai_calls >= 4 or no tool_calls, return END; otherwise return "tool". After the tool step, always return "model".

Build the graph: add the model and tool nodes, set "model" as the entry point, add conditional edges from "model" (using the router), and an edge from "tool" back to "model". Compile and invoke the graph with the initial state (the user's message in contents, everything else empty or zero). Extract the reply from the final conversation and return the result dict.

**Why:** LangGraph runs a state machine where each node updates state and edges route between nodes. The model and tool steps do the work (calling the AI, calling tools, updating state), while the routing edge enforces the 4-call limit. By keeping all state changes inside the nodes, we ensure LangGraph propagates them correctly.

## Tests to Write

No new tests are needed. The locked tests in `tests/test_module3b.py` cover:
- Guard pattern matching (refuses E012, e012, E013 from E017; allows no ID or E017)
- No AI call after refusal
- Agent loop (2 AI calls, 1 tool call)
- Step order (["ai", "tool", "ai"])
- Token sum (200 input, 40 output, 240 total over 2 calls)
- 4-call limit (stops a model that asks for 100 tool calls)
- Two messages through the chat route (each gets its own MCP connection)

The manual tests with ask.py verify real usage:
- Handbook search citing FIN-001
- Expense claims tool returning EXP-0033
- Guard refusal with no AI or tool step

## What We Will Not Do

- **Conversation memory:** The agent starts each message with a fresh conversation. Multi-turn memory is in the full build.
- **Questions back to the user:** If the model needs clarification, it answers with what it has. Interactive clarification is not part of this module.
- **YAML allow-list:** The guard uses a simple regex pattern. A configuration file for allowed cross-employee queries is in the full build.
- **Retry on tool failure:** If a tool fails, the error is passed to the model in the next call. The model might try another tool, but we don't add special retry logic.
- **Streaming:** The agent waits for each AI call and tool call to complete before continuing. Streaming replies are not part of this module.

## Order of Work

1. Write `guard.refusal_for()` in `guard.py` (straightforward: regex and comparison)
2. Write `agent.answer()` in `agent.py` (more involved: state definition, two steps, routing edge, graph setup)
3. Run `pytest tests/test_module3b.py` to verify all tests pass
4. Run the three ask.py commands to verify real usage
5. Run `uv run check.py` to verify code quality
