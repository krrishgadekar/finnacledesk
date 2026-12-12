# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. **Module 1:** So far I've built the foundation layer where the chat page sends messages to `handler.py`, which calls my `call_gemini()` function in `gemini_client.py` to talk to Google's Gemini API. The architecture keeps these pieces separate on purpose—the handler doesn't know how to call Gemini, and the Gemini client doesn't know anything about employees or the web server. This separation means if we needed to swap out Gemini for a different model later, I'd only touch `gemini_client.py`, and everything else would keep working exactly the same way.

2.

3.

4. **Module 1:** When Gemini's API hits an error, my implementation in `gemini_client.py` automatically retries the request up to three times total, with exponential backoff that waits 1 second, then 2, then 4 seconds between attempts. I tested this by running the unit tests that simulate API failures, and after all three attempts fail, the system raises a GeminiAPIError that handler.py converts into a friendly message like "I'm having trouble connecting right now." During my live testing with the Wi-Fi done check, a real question took about 3.45 seconds and returned 82 tokens, showing the system handles both successes and recovers gracefully from temporary network issues.

5. **Module 1:** Only the employee's question text and a system instruction go to Gemini—no sensitive data like API keys or internal employee records are ever sent. The GEMINI_API_KEY lives in the `.env` file and gets passed directly to the API client without being logged or stored anywhere else, which I verified by running the key-check command before committing. The asker's identity comes from a trusted source (the server's employee list in `data/employees.csv`), not from the message itself, so someone can't pretend to be another employee just by typing a different ID.

6.

7. **Module 1:** When I asked "What is FinnacleDesk?" through the CLI, Gemini used 44 input tokens and 38 output tokens for a total of 82 tokens, and the whole thing took 3.45 seconds. Looking at the LangSmith trace, I can see the exact token counts and calculate the cost per request, which helps track how expensive each conversation becomes. The retry logic means that if the first attempt fails, the total time goes up because we're waiting between tries, but it's worth it since most temporary errors clear up within those few seconds.

8. **Module 1:** I built the entire `call_gemini()` function body in `gemini_client.py` from scratch—the given code only had the imports, the decorator, and a NotImplementedError placeholder. I followed the G.U.I.D.E. workflow documented in `guide-docs/`, writing requirements first, then an execution plan, then the code generation plan with 17 checkboxes that I ticked off as I went. Looking back at the requirements stage, I answered four design questions about retry behavior and logging, and I'm glad I went with option A for all of them (retry all exceptions, log every attempt) because it makes debugging so much easier when something actually goes wrong in production.
