# Module 2: Requirements Verification Questions

## Question 1: Rule text boundaries
When splitting the handbook, should a rule's text include everything between its heading and the next rule's heading, or should we stop at any heading (including potential sub-headings)?

A. Stop at the next `###` heading that matches RULE_ID_PATTERN (recommended - ensures clean rule boundaries)  
B. Stop at any heading level  
C. Include everything until the next rule, even if there are intermediate headings  
D. Other (please describe)

**Why I recommend A:** The handbook format shows rules as `### **RULE-ID Title**`. Stopping at the next matching pattern ensures each rule owns only its content, preventing FIN-001 from swallowing FIN-003's text.

[Answer]: A

## Question 2: Rule text whitespace
Should we preserve all whitespace in a rule's text, or clean it up (trim leading/trailing spaces, normalize line breaks)?

A. Trim leading and trailing whitespace only (recommended - clean but preserves structure)  
B. Preserve all whitespace exactly as in the handbook  
C. Normalize all whitespace (collapse multiple spaces, standardize line breaks)  
D. Other (please describe)

**Why I recommend A:** This keeps the text clean for embedding while preserving the paragraph structure that helps Gemini understand the rule.

[Answer]: A

## Question 3: Score range when distance is negative or >1
Chroma's cosine distance should be 0 to 2, but what if we get unexpected values due to floating point or edge cases?

A. Clamp to [0, 1] range: max(0, min(1, 1 - distance)) (recommended - defensive programming)  
B. Trust Chroma's output and just do 1 - distance  
C. Raise an error if the distance is out of range  
D. Other (please describe)

**Why I recommend A:** This handles any edge cases gracefully and ensures scores are always in the promised 0-1 range.

[Answer]: A

## Question 4: found_rule_ids matching strategy
When finding rule IDs in the reply, should we match case-sensitively or case-insensitively?

A. Case-sensitive only: exactly "FIN-001" (recommended - matches the handbook format)  
B. Case-insensitive: match "fin-001" or "FIN-001"  
C. Flexible: match variations like "fin 001" or "FIN001"  
D. Other (please describe)

**Why I recommend A:** The handbook and RULE_ID pattern use uppercase consistently. Gemini should return the same format, and this prevents false matches.

[Answer]: A

## Question 5: found_rule_ids order preservation
When a reply mentions the same rule ID multiple times, should we list it once or multiple times?

A. List each ID once only, in order of first mention (recommended - clean citation list)  
B. List each mention, allowing duplicates  
C. List once, ordered by relevance score instead of mention order  
D. Other (please describe)

**Why I recommend A:** The docstring says "in the order the reply first names them" - this means first mention, no duplicates. This gives a clean, ordered source list.

[Answer]: A

## Question 6: Empty search results
If `search()` finds no passages (empty collection or no matches above a threshold), what should we return?

A. Empty list `[]` (recommended - handler.py already handles this)  
B. Return all passages with low scores  
C. Raise an exception  
D. Other (please describe)

**Why I recommend A:** Looking at handler.py, it checks `if passages:` and handles empty lists gracefully. Returning `[]` is the simplest contract.

[Answer]: A

---

## Assumptions

1. **The handbook format is stable**: Rules always start with `### **RULE-ID Title**` and the RULE_ID_PATTERN matches this exactly.

2. **Chroma is configured correctly**: The collection already uses cosine distance (set in build_index.py), so we just subtract from 1.

3. **TOP_K is sufficient**: The constant TOP_K=5 in handbook_search.py gives enough context. We don't need to make it configurable.

4. **No pagination needed**: All 12 rules fit in one search with TOP_K=5 returning the best matches.

5. **Gemini returns well-formed rule IDs**: The HANDBOOK_SYSTEM_INSTRUCTION in handler.py tells Gemini to cite rule IDs like "FIN-001", so our regex `\b[A-Z]+-\d{3}\b` should match them.

6. **Test coverage is complete**: The locked tests verify the core functionality; we don't need additional test files unless we find gaps during implementation.

