# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement split_into_rules() in build_index.py
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings
- [x] Store matches as a list: `[(match.start(), match.end(), match.group(1), match.group(2)) for match in matches]`
- [x] For each match, calculate where the rule's text starts (after the heading) and ends (at next heading or EOF)
- [x] Extract and strip the text between positions
- [x] Build dict with: `rule_id`, `title`, `text`, and `full_content = f"{rule_id} {title}\n\n{text}"`
- [x] Return the list of dicts

**Technical details:**
- Match groups: group(1) = rule_id (e.g., "FIN-001"), group(2) = title (e.g., "Meals")
- Text slice: `text[match.end():next_match.start() if has_next else len(text)].strip()`
- Result should have exactly 12 rules for the handbook

**Why this approach:** Using finditer gives us match positions, so we can slice the text between consecutive headings. This guarantees no rule swallows another.

### Step 2: Implement search() in handbook_search.py
- [x] Call `question_vector = embed_question(question)` to get the embedding
- [x] Call `collection = open_collection()` to get the Chroma collection
- [x] Query Chroma: `results = collection.query(query_embeddings=[question_vector], n_results=TOP_K, include=["metadatas", "distances"])`
- [x] Extract from results: `ids[0]`, `metadatas[0]`, `distances[0]` (Chroma wraps in nested lists)
- [x] For each passage (zip ids, metadatas, distances), build dict with metadata fields + `score = max(0.0, min(1.0, 1 - distance))`
- [x] Return the list of passage dicts

**Technical details:**
- Chroma's query returns: `{"ids": [[...]], "metadatas": [[...]], "distances": [[...]]}`
- Access first batch: `results["ids"][0]`, etc.
- Score clamping ensures [0, 1] range even with floating point edge cases
- Chroma already returns results sorted by distance (closest first), so no additional sorting needed

**Why this approach:** Chroma handles the vector search. We just need to format the results and calculate scores.

### Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Extract all rule IDs from reply: `all_ids = RULE_ID.findall(reply)`
- [x] Build set of IDs the search found: `found = {p["rule_id"] for p in passages}`
- [x] Filter to keep only found IDs, deduplicated: use a seen set to track first occurrence
- [x] Return list of IDs in order they first appear in reply

**Technical details:**
- RULE_ID pattern: `\b[A-Z]+-\d{3}\b` matches things like FIN-001, AUTO-001
- Deduplication: `seen = set(); result = []; for id in all_ids: if id in found and id not in seen: seen.add(id); result.append(id)`
- Or simpler with dict.fromkeys: `list(dict.fromkeys([id for id in all_ids if id in found]))`

**Why this approach:** Regex extracts all mentions, set lookup is O(1) for filtering, dict.fromkeys preserves order while deduplicating.

### Step 4: Run the tests
- [x] Run `uv run pytest tests/test_module2.py` - all 6 non-live tests should pass
- [x] Check the test output shows 6 passed, 1 skipped

### Step 5: Build the index
- [x] Run `uv run build_index.py`
- [x] Verify it ends with "Rules indexed: 12"
- [x] Check the chroma_data directory was created

### Step 6: Test with real questions via CLI
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify reply cites FIN-001 and citations list only includes FIN-001
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation for FIN-099 appears (it's a made-up rule)

### Step 7: Run all checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass

## Technical Details

**Parsing insight:** The handbook has this structure:
```
# Title
Intro text

## Section
More text

### **FIN-001 Meals**
Rule text here...

### **FIN-003 Submission deadline**
Next rule text...
```

We only care about level-3 headings (###) with the **RULE-ID Title** pattern.

**Chroma query structure:**
```python
results = collection.query(
    query_embeddings=[vector],  # Single query, but wrapped in list
    n_results=5,                 # TOP_K
    include=["metadatas", "distances"]  # We need metadata and distances
)
# Returns: {"ids": [[id1, id2, ...]], "metadatas": [[meta1, meta2, ...]], "distances": [[dist1, dist2, ...]]}
```

**Score calculation:**
- Cosine distance 0.0 = identical vectors → score 1.0 (perfect match)
- Cosine distance 1.0 = perpendicular → score 0.0 (unrelated)
- Distance can exceed 1.0 due to floating point, so we clamp

**ID filtering example:**
- Reply: "Per FIN-099 and FIN-001, meals are covered (FIN-001)."
- Extracted: ["FIN-099", "FIN-001", "FIN-001"]
- Passages: [{"rule_id": "FIN-001"}, {"rule_id": "FIN-003"}]
- Found set: {"FIN-001", "FIN-003"}
- Filtered + deduplicated: ["FIN-001"]
