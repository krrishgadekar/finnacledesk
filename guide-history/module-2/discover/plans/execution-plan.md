# Module 2 Execution Plan

## Files to Change

### 1. build_index.py
**Function:** `split_into_rules(text: str) -> list[dict]`  
**Change:** Implement the rule-splitting logic.
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings
- Extract rule_id (group 1) and title (group 2) from each match
- Slice text between consecutive headings to get each rule's content
- Trim whitespace from each rule's text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with rule_id, title, text, full_content

**Why:** This is the foundation - without proper rule splitting, the entire RAG system fails.

### 2. handbook_search.py
**Function:** `search(question: str) -> List[dict]`  
**Change:** Implement semantic search over the handbook.
- Call `embed_question(question)` to get the query vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract results: ids, distances, metadatas
- Calculate scores as `max(0, min(1, 1 - distance))`
- Build result dicts with rule_id, title, text, source (from metadata) and score
- Return list in best-first order (Chroma already orders by distance)

**Why:** This connects the user's question to relevant handbook passages using embeddings.

**Function:** `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`  
**Change:** Implement ID filtering.
- Extract passage rule IDs into a set for fast lookup
- Use `RULE_ID.findall(reply)` to find all IDs mentioned in the reply
- Keep only IDs present in the passages set
- Preserve first-mention order and remove duplicates (using dict.fromkeys() trick or manual tracking)
- Return the filtered, ordered list

**Why:** This prevents made-up rule IDs from appearing as sources, maintaining answer verifiability.

## Files Not Changed

- `build_index.py`: download_handbook(), clean_markdown(), embed_passages(), build_index(), main()
- `handbook_search.py`: open_collection(), embed_question()
- `handler.py`: entire file (already calls our functions correctly)
- `tests/test_module2.py`: locked test file
- `main.py`, `ui/`, `gemini_client.py`: no changes needed

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py` - verifies the three functions work correctly with fake data
2. **Index building:** `uv run build_index.py` - should report "Rules indexed: 12"
3. **End-to-end with real data:** `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
4. **Made-up rule test:** `uv run ask.py "What does rule FIN-099 say?" --as E012` - should show no citation for FIN-099
5. **Code quality:** `uv run check.py` - all checks must pass

## What We Won't Do

- Change the embedding model or task types (already correctly configured as RETRIEVAL_DOCUMENT and RETRIEVAL_QUERY)
- Add caching or performance optimization (12 rules is small enough)
- Create a new test file (the locked tests are comprehensive)
- Add logging beyond what exists (the existing logging is sufficient)
- Change Chroma settings or collection configuration (already uses cosine distance correctly)

