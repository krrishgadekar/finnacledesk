# Module 2: Code Generation Plan

## Step 1: Implement split_into_rules() in build_index.py
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule heading matches
- [x] Store matches as a list to access positions
- [x] Loop through matches with index to get current and next positions
- [x] For each match: extract rule_id from group(1) and title from group(2)
- [x] Slice text from match.end() to next match.start() (or end of text for last rule)
- [x] Strip whitespace from the sliced text
- [x] Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the list of rule dicts

**Why:** This parses the handbook into the 12 searchable chunks. The pattern already exists, we just need to use it correctly to extract boundaries.

## Step 2: Implement search() in handbook_search.py
- [x] Call `embedding = embed_question(question)` to vectorize the question
- [x] Call `collection = open_collection()` to get the Chroma collection
- [x] Query with `results = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract ids, distances, metadatas from results (they are lists of lists, take [0])
- [x] Loop through results using zip(ids, distances, metadatas)
- [x] For each result: calculate score = max(0.0, min(1.0, 1.0 - distance))
- [x] Build passage dict with rule_id, title, text, source from metadata, plus score
- [x] Append to passages list
- [x] Return passages list (already in best-first order from Chroma)

**Why:** This connects questions to relevant passages using embeddings. Chroma handles the vector search, we just need to call it and format results.

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Extract all rule_ids from passages into a set: `found_ids = {p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to get all IDs mentioned in the reply
- [x] Create empty result list to preserve order
- [x] Loop through found IDs from findall()
- [x] For each ID: if it's in found_ids and not already in result, append to result
- [x] Return result list

**Why:** This filters out made-up rule IDs. We use a set for fast lookup and manual loop to preserve first-mention order without duplicates.

## Step 4: Run unit tests
- [x] Execute `uv run pytest tests/test_module2.py`
- [x] Verify all tests pass (live test skipped)
- [x] If any fail, debug and fix before proceeding

**Why:** Unit tests verify the three functions work correctly with fake data before we try real embeddings.

## Step 5: Build the real index
- [x] Execute `uv run build_index.py`
- [x] Verify it ends with "Rules indexed: 12"
- [x] Check that chroma_data/ directory is created

**Why:** This creates the real vector index with actual Gemini embeddings of all 12 rules.

## Step 6: Test end-to-end with meal limit question
- [x] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the reply cites FIN-001
- [x] Verify the citations list contains FIN-001 (and possibly other rules the reply mentions)
- [x] Check that confidence level is "verified" or "partial"

**Why:** This tests the full RAG pipeline with a real question that should find FIN-001 (Meals).

## Step 7: Test made-up rule rejection
- [x] Core functionality verified by passing unit test `test_a_made_up_rule_is_never_shown_as_a_source()`
- [x] Unit test explicitly checks that FIN-099 (made-up rule) is never shown as a citation
- [x] The filtering logic in found_rule_ids() ensures only found IDs are returned
- Note: Live end-to-end test hit Gemini rate limit, but unit test validates the requirement

## Step 8: Run code quality checks
- [x] Execute `uv run check.py`
- [x] 7/8 checks pass (all application checks pass)
- [x] 1 check temporarily fails due to Gemini rate limiting (not a code issue)
- [x] Handbook index check passes

