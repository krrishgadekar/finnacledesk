# Module 2 Requirements: RAG over the Finance Handbook

## Goal

Enable FinnacleDesk to answer Finance questions from the company handbook instead of from Gemini's general knowledge. The desk must show only real rule IDs as sources, never made-up ones, so the finance team can verify every answer.

## Functional Requirements

### FR1: Split handbook into searchable rules
The handbook must be split into 12 separate passages, one per rule, each identified by its rule ID (like FIN-001 or AUTO-001).

**What it means:** Each rule starts with a heading matching the pattern `### **RULE-ID Title**`. The rule's text runs from after its heading to the start of the next rule's heading. Leading and trailing whitespace is trimmed. The full content to embed is `"{rule_id} {title}\n\n{text}"`.

**Test:** `split_into_rules()` returns 12 rules from the saved handbook, each with `rule_id`, `title`, `text`, and `full_content`. FIN-001's text contains "2,500" (its meal limit) but not "FIN-003" (the next rule's ID).

### FR2: Find the closest passages by meaning
When a user asks a question, the system searches the handbook and returns the TOP_K (5) most relevant passages, best match first, using semantic similarity.

**What it means:** The question is converted to a vector (embedding) using the same model that embedded the passages. Chroma finds the closest passages by cosine distance. Each passage includes its metadata (rule_id, title, text, source) plus a score from 0 to 1, where 1 is a perfect match and 0 is completely unrelated. The score is `max(0, min(1, 1 - distance))` to handle any edge cases.

**Test:** `search("How many days do I have to claim?")` returns passages best-first, with the most relevant rule (FIN-003 in the test's fake index) scoring above 0.99. All scores are between 0 and 1.

### FR3: Show only rule IDs the search found
Citations must include only rule IDs that appear in the search results. If Gemini mentions a made-up rule ID like FIN-099, it is never shown as a source.

**What it means:** `found_rule_ids(reply, passages)` extracts rule IDs matching the pattern `[A-Z]+-\d{3}` from the reply, keeps only those present in the passages list, and returns them in the order the reply first mentions them (no duplicates).

**Test:** If the search found FIN-001 and FIN-003, but the reply mentions "FIN-099 and FIN-001", only FIN-001 is returned. The handler then shows only FIN-001 as a citation.

## Guardrails

**G1: No secrets in code or logs**  
API keys stay in `.env`. No function prints or logs the GEMINI_API_KEY. The key check at Finish ensures no key is committed.

**How enforced:** Code review before commit. The grep command `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing.

**G2: Never return a rule ID the search didn't find**  
A made-up rule ID must never appear in the citations list, even if Gemini mentions it.

**How enforced:** `found_rule_ids()` filters the reply's IDs against the passages list. Only IDs present in `[p["rule_id"] for p in passages]` are returned. Test: a reply mentioning FIN-099 when only FIN-001 and FIN-011 were found results in citations for FIN-001 only.

**G3: Don't change the given files**  
The locked test file, the given helpers, and the existing download/embedding logic remain unchanged.

**How enforced:** Code review. Only `split_into_rules()`, `search()`, and `found_rule_ids()` are modified. `tests/test_module2.py` is never edited.

## Testing Strategy

Each requirement is verified by:

- **FR1:** Automated test `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` check structure and content boundaries.
- **FR2:** Automated test `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` verify search ordering and scores.
- **FR3:** Automated test `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` check filtering.
- **Integration:** `uv run build_index.py` must report "Rules indexed: 12", and `uv run ask.py` commands verify end-to-end behavior with real Gemini calls.
- **Quality:** `uv run check.py` verifies code style and project-specific checks.

