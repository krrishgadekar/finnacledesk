# Code Generation Plan: Module 3b

## Steps

### 1. Write `guard.refusal_for()` in `guard.py`
- [x] Import `re` at the top
- [x] Define the regex pattern `r'\b[Ee]\d{3}\b'` to match staff IDs like E012 or e012
- [x] Use `re.findall()` to find all matches in the text
- [x] Convert asker_id to uppercase for case-insensitive comparison
- [x] Loop through found IDs: if any ID (uppercased) is not the asker's ID, return a refusal dict
- [x] Return None if no other employee's ID was found

### 2. Import dependencies in `agent.py`
- [x] Import `time` for timing tool calls
- [x] Import `TypedDict` from `typing` for the state definition
- [x] Import `StateGraph, END` from `langgraph.graph`
- [x] Import `Content, Part, FunctionCall` from `google.genai.types`
- [x] Import the helpers from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`

### 3. Define the state TypedDict
- [x] Create `class AgentState(TypedDict)` with fields:
  - `contents: list` (the conversation: list of Content objects)
  - `steps: list` (the "What I did" lines shown to the user)
  - `ai_calls: int` (how many times we've called the model)
  - `input_tokens: int` (total input tokens across all AI calls)
  - `output_tokens: int` (total output tokens across all AI calls)
  - `total_tokens: int` (total tokens across all AI calls)
  - `tool_results: list` (each tool's name and returned data)
  - `tools: list` (the MCP server's available tools, fetched once)
  - `tool_calls: list` (the tool calls the model asked for in the last AI call)

### 4. Write the model_step function
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] If `state["tools"]` is empty, call `await list_tools(session)` and store it
- [x] Call `await call_model(state["contents"], state["tools"])`
- [x] Append the model's `content` (the Content object) to `state["contents"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add `result["usage_metadata"]["input_tokens"]` to `state["input_tokens"]`
- [x] Add `result["usage_metadata"]["output_tokens"]` to `state["output_tokens"]`
- [x] Add `result["usage_metadata"]["total_tokens"]` to `state["total_tokens"]`
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Store `result["tool_calls"]` in `state["tool_calls"]`
- [x] Return the updated state

### 5. Write the tool_step function
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Create an empty list `calls_and_results = []`
- [x] For each `call` in `state["tool_calls"]`:
  - [x] Record `start = time.time()`
  - [x] Try to call `await call_tool(session, call.name, call.args, asker_id)`, catching exceptions
  - [x] Record `seconds = round(time.time() - start, 2)`
  - [x] Append `tool_step(call.name, result_or_error, seconds)` to `state["steps"]`
  - [x] Append `{"name": call.name, "data": result_or_error}` to `state["tool_results"]`
  - [x] Append `(call, result_or_error)` to `calls_and_results`
- [x] Append `tool_reply(calls_and_results)` to `state["contents"]`
- [x] Clear `state["tool_calls"]` to empty list
- [x] Return the updated state

### 6. Write the routing edge function
- [x] Define `def route_after_model(state: AgentState) -> str`
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
- [x] If `state["tool_calls"]` is not empty, return `"tool"`
- [x] Otherwise return `END`

### 7. Build the graph in `answer()`
- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict`
- [x] Create the initial state dict with the user's message: `contents=[Content(role="user", parts=[Part(text=text)])]`, and all other fields empty or zero
- [x] Define the step functions inside `answer()` so they can access `session` and `asker_id` from the closure
- [x] Create `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tool", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge from "model": `graph.add_conditional_edges("model", route_after_model)`
- [x] Add edge from "tool" back to "model": `graph.add_edge("tool", "model")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Extract the reply: find the last "model" Content in `final_state["contents"]` and get its text
- [x] Return the result dict with reply, steps, ai_calls, tokens, and tool_results

### 8. Run tests
- [x] Run `uv run pytest tests/test_module3b.py` and verify all tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI or tool step
- [x] Run `uv run check.py` and verify every line passes
