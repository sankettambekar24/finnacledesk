# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` (modify)
Fill in `split_into_rules(text)`:
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings (positions and groups)
- For each match, extract rule_id (group 1) and title (group 2)
- Slice text from end of this heading to start of next heading (or end of text)
- Strip whitespace and build the dict with rule_id, title, text, full_content
- Return list of 12 rule dicts in handbook order

**Why this file:** This is where the handbook gets parsed before embedding. The function is called once during index building, not at runtime.

### 2. `handbook_search.py` (modify)
Fill in two functions:

**`search(question)`:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Query with `collection.query(query_embeddings=[question_vector], n_results=TOP_K, include=["metadatas", "distances"])`
- Build result list: for each passage, create dict with metadata fields plus score = `max(0, min(1, 1 - distance))`
- Return the list (already sorted by Chroma, best first)

**`found_rule_ids(reply, passages)`:**
- Extract all rule IDs from reply using `RULE_ID.findall(reply)`
- Build set of found IDs: `{p["rule_id"] for p in passages}`
- Filter and deduplicate: iterate through reply IDs, keep first occurrence of each ID that's in found set
- Return list of kept IDs in order

**Why these functions:** These are the runtime RAG operations called on every question. Handler calls search(), passes results to Gemini, then calls found_rule_ids() to filter citations.

## Tests to Write

No new test files needed - all tests exist in the locked `tests/test_module2.py`. We will run:
1. `uv run pytest tests/test_module2.py` - all 6 tests (5 with fakes, 1 live skipped)
2. `uv run build_index.py` - should end with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - should NOT cite FIN-099
5. `uv run check.py` - all validation checks

## What We Will NOT Do

- Change the given helpers (`download_handbook`, `clean_markdown`, `embed_passages`, `build_index`, `open_collection`, `embed_question`)
- Modify handler.py, tests, or the handbook file
- Change chromadb version (pinned at 1.5.9)
- Add keyword search or other ranking algorithms (semantic search only)
- Build a UI for browsing rules (scope is RAG functions only)
- Add caching for search results (keep it simple)

## Implementation Order

1. Implement `split_into_rules()` - parse the handbook
2. Implement `search()` - query the index
3. Implement `found_rule_ids()` - filter citations
4. Run all tests to verify
5. Build the index and test through CLI

## Deliverable

Three function implementations that enable RAG:
- One in `build_index.py` for parsing
- Two in `handbook_search.py` for searching and filtering

Total: about 50-60 lines of code across three functions.
