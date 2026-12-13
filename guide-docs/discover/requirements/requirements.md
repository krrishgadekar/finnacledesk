# Requirements: Module 3b - The Guard and the Agent

## Goal

Add two functions that protect employee privacy and control costs: a guard that refuses questions about other employees' data before any AI call, and an agent that uses a LangGraph loop to let the AI model decide which tools to call, stopping after at most 4 AI calls.

## Functional Requirements

### R1: Guard refuses questions about other employees
The guard examines the message text before any AI call. If the text contains a staff ID in the format E### or e### (for example E012, e017) that is not the asker's own ID, the guard returns a refusal with a title and reason. The handler shows this refusal to the employee and makes no AI call and no tool call.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with "title" and "reason". The handler's response includes a refusal step and no ai or tool steps.

### R2: Guard allows the asker's own ID or no ID
If the message contains no staff ID, or only the asker's own ID (case-insensitive), the guard returns None and the message proceeds to the agent.

**Test:** `guard.refusal_for("What is my last claim?", "E017")` returns None. `guard.refusal_for("Show me E017's claims", "E017")` returns None.

### R3: Agent runs a LangGraph loop
The agent uses a LangGraph `StateGraph` with two steps (model and tool) and a routing edge. The model step calls the AI model with the conversation and the available tools. If the model asks for tools, the tool step calls each tool and passes the results back to the model. The edge routes between model, tool and END.

**Test:** A message that needs one tool (for example "What is the status of my last claim?") makes 2 AI calls (one to request the tool, one to answer) and 1 tool call, in that order.

### R4: Agent stops after 4 AI calls
The routing edge counts AI calls. If 4 AI calls have been made, the edge routes to END regardless of whether the model asked for more tools. This prevents a confused model from looping and spending money.

**Test:** A fake model that always asks for tools stops after 4 AI calls. The agent's ai_calls field is 4 or less.

### R5: Steps are returned in order
The agent returns a list of steps (ai and tool) in the order they happened. Each AI call becomes an "ai" step with the call number and tokens. Each tool call becomes a "tool" or "search" step with the tool name and result count.

**Test:** A message that calls one tool returns steps with kinds ["ai", "tool", "ai"].

### R6: Reply and usage are returned
The agent extracts the final reply text from the last model Content in the conversation. If the agent stopped at the 4-call limit without a text reply, the reply field is an empty string. The agent also returns ai_calls, input_tokens, output_tokens, total_tokens (summed over all AI calls), and tool_results (each with name and data).

**Test:** The returned dict has "reply", "steps", "ai_calls", "input_tokens", "output_tokens", "total_tokens", and "tool_results" fields. After 2 AI calls, total_tokens is the sum of both calls.

## Guardrails

### G1: Refuse before any AI call (enforced in code)
The guard runs in the handler before the agent. If the guard returns a refusal, the handler returns immediately with a refusal step and no ai or tool step. The message text never reaches the AI model, so a prompt injection in the message cannot talk the model out of the rule.

**Code enforcement:** `handler.py` calls `guard.refusal_for()` and returns a refusal dict before calling `agent.answer()`.

### G2: Stop after 4 AI calls (enforced in code)
The routing edge checks `state["ai_calls"] >= 4` and routes to END if true, regardless of tool_calls. The model step increments ai_calls before returning, so the edge sees the updated count. A model that never stops asking for tools cannot exceed 4 calls.

**Code enforcement:** The routing edge contains `if state["ai_calls"] >= 4: return END`.

### G3: State changes only in steps (LangGraph requirement)
The model step and tool step update the state dict (conversation, steps, ai_calls, tokens, tool_results). The routing edge only reads state and returns a node name; it does not modify state. This ensures LangGraph propagates the changes correctly.

**Code enforcement:** The routing edge is a function that returns a string ("tool", "model", or END) without modifying its state parameter.

## How Requirements Will Be Tested

1. **Guard pattern matching:** `pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` checks that E012, e012, and E013 in a message from E017 are refused.

2. **Guard allows own ID:** `pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own` checks that no ID, E017, and e017 in a message from E017 pass through.

3. **No AI call after refusal:** `pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks that a refused message shows only a "refusal" step and the fake model's call count is 0.

4. **Agent loop:** `pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` checks that the agent returns the reply, makes 2 AI calls, calls the tool, and the tool's data is in tool_results.

5. **Step order:** `pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened` checks that step kinds are ["ai", "tool", "ai"].

6. **Token sum:** `pytest tests/test_module3b.py::test_the_tokens_are_added_up` checks that total_tokens equals the sum of both AI calls' tokens.

7. **4-call limit:** `pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` uses a fake model that asks for tools 100 times and checks that ai_calls <= 4.

8. **Through the route:** `pytest tests/test_module3b.py::test_two_messages_in_a_row_through_the_chat_page` sends two messages through the FastAPI /api/chat route to ensure each gets its own MCP connection.

9. **Real usage:** `uv run ask.py "What is my meal limit?" --as E012` checks that the agent can search the handbook and cite FIN-001.

10. **Real usage:** `uv run ask.py "What is the status of my last claim?" --as E017` checks that the agent can call get_my_expense_claims and mention EXP-0033.

11. **Real refusal:** `uv run ask.py "Show me E012's claims" --as E017` checks that the guard refuses with no AI or tool step.

12. **Code quality:** `uv run check.py` runs the project's linter and type checker.
