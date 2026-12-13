# Requirement Verification Questions: Module 3b

## Questions

### 1. Staff ID format and case handling
**Question:** Staff IDs follow the pattern E### (for example E012, E017). Should the guard catch variations like "E12" (without leading zero) or "employee 012"?

**Options:**
- A. Only the exact format E### or e### (case-insensitive)
- B. Also catch E12, E017's, "employee 012" and similar variations
- C. Use a looser pattern that might catch false positives
- D. Other (please describe)

**Recommended:** A  
**Why:** The tests show E012 and e012, suggesting exact format only. This is simpler and reduces false positives.

[Answer]:

---

### 2. What counts as "naming" an ID?
**Question:** Should "Show me E012's claims" and "What about E012?" both be caught, or only when the message is clearly asking about that employee's data?

**Options:**
- A. Any mention of another employee's ID, regardless of context
- B. Only when the message asks about claims or personal data
- C. Only specific phrases like "show" or "get"
- D. Other (please describe)

**Recommended:** A  
**Why:** The module's guardrail says "names a staff ID" without qualification. Simpler and safer: refuse any mention.

[Answer]:

---

### 3. LangGraph state structure
**Question:** What should the state dictionary hold? The conversation history, the accumulated steps, the token counts, and the tool results?

**Options:**
- A. All of those: contents (conversation), steps, ai_calls, tokens, tool_results
- B. Only the conversation; compute everything else at the end
- C. Only the conversation and steps; derive the rest
- D. Other (please describe)

**Recommended:** A  
**Why:** The agent must return all of those fields. Keeping them in state makes it easier to accumulate across multiple AI and tool calls.

[Answer]:

---

### 4. When to stop the agent
**Question:** The agent stops after 4 AI calls or when the model gives a text reply (not a tool request). Should it also stop if a tool fails?

**Options:**
- A. Stop on tool failure; pass the error to the model and let it reply
- B. Continue after tool failure; the model might try another tool
- C. Stop only on 4 AI calls or a text reply; ignore tool failures
- D. Other (please describe)

**Recommended:** A  
**Why:** A tool failure means the model can't complete its plan. Passing the error lets it explain what went wrong, which is better than looping.

[Answer]:

---

### 5. The routing edge logic
**Question:** After a model call, the edge checks whether to call tools or finish. Should it check ai_calls >= 4 in the edge or in the model step?

**Options:**
- A. In the edge: if ai_calls >= 4, go to END regardless of tool_calls
- B. In the model step: refuse to call the model if ai_calls >= 4
- C. Both: the step stops early and the edge also checks
- D. Other (please describe)

**Recommended:** A  
**Why:** The edge decides where to go next. If the limit is reached, the edge sends the graph to END. The step doesn't need to know about the limit.

[Answer]:

---

### 6. Empty reply handling
**Question:** If the agent stops at the 4-call limit without a text reply, what should the reply field contain?

**Options:**
- A. Empty string "", as the task says
- B. A fallback message like "I couldn't complete that request"
- C. The last model output, even if it's empty
- D. Other (please describe)

**Recommended:** A  
**Why:** The task explicitly says `reply: the model's final text ("" if it stopped at the limit without one)`. The handler already has a fallback for empty replies.

[Answer]:

---

## Assumptions

1. **The conversation starts with the user's message.** The task says to start with `[types.Content(role="user", parts=[types.Part(text=text)])]`, so there is no system message or history in the conversation passed to the model. The system instruction is in the config, handled by `call_model()`.

2. **State changes only in steps.** The task and the test both emphasize this: LangGraph ignores state changes in an edge. All updates to steps, ai_calls, tokens and tool_results happen inside the model step or the tool step.

3. **The model step calls `call_model()` and updates state.** It appends the model's Content to the conversation, increments ai_calls, adds tokens, and appends an ai_step. If the model asked for tools, it stores them in state so the tool step can run them.

4. **The tool step calls each tool and updates state.** It calls `call_tool()` for each tool request, appends a tool_step for each, collects the results, and appends `tool_reply()` to the conversation.

5. **The edge routes based on tool_calls and ai_calls.** After the model step: if there are tool_calls and ai_calls < 4, go to the tool step; otherwise go to END. After the tool step: always go back to the model step.

6. **The final reply is extracted at the end.** After the graph finishes, the agent looks at the last model Content in the conversation and extracts its text as the reply.

7. **Tools run with the asker's ID in _meta.** The task says `call_tool(session, name, arguments, asker_id)` passes the asker in the metadata, not in the tool arguments. This is already handled by the given `call_tool()` function.
