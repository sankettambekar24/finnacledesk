# Requirements - Module 2: RAG over the Handbook

## Goal
Implement three functions so FinnacleDesk answers Finance questions from the company handbook instead of Gemini's general knowledge. The desk must show only real rule IDs as sources, never made-up ones like FIN-099.

## Functional Requirements

### FR1: Parse handbook into 12 rule passages
`split_into_rules()` takes the cleaned handbook text and returns a list of 12 dicts, one per rule, in handbook order. Each dict has:
- `rule_id`: the ID matched by RULE_ID_PATTERN (e.g., "FIN-001")
- `title`: the rule's title (e.g., "Meals")
- `text`: the rule's content from end of heading to start of next heading, with leading/trailing whitespace trimmed
- `full_content`: f"{rule_id} {title}\n\n{text}" (the text that gets embedded)

A rule starts with "### **RULE-ID Title**". Its text runs until the next rule's heading or end of file. Text before the first rule or after the last rule is ignored.

**How it's tested:** `test_the_handbook_splits_into_its_12_rules()` checks we get exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 (Meals) contains "2,500" but not "FIN-003" (proving text stops at the next rule).

### FR2: Search returns TOP_K closest passages with scores
`search()` takes a question string and returns up to TOP_K=5 handbook passages, sorted best-match-first. Each passage is a dict with:
- `rule_id`, `title`, `text`, `source`: from Chroma metadata
- `score`: similarity from 0 to 1, calculated as `max(0, min(1, 1 - distance))` where distance is Chroma's cosine distance

The function uses `embed_question()` to convert the question to a vector, `open_collection()` to get the Chroma collection, then queries with `n_results=TOP_K`. If query fails, returns empty list [].

**Why scores matter:** Handler uses the top score to decide confidence level (verified if ≥0.7, partial if lower).

**How it's tested:** `test_the_closest_rule_comes_first()` with fake embeddings checks FIN-003 comes first with score >0.99 when the question vector matches FIN-003's vector. `test_passages_are_best_first_with_all_their_fields()` verifies descending score order, scores in [0,1], and all required fields present.

### FR3: Filter out made-up rule IDs from citations
`found_rule_ids()` takes Gemini's reply text and the passages list, and returns the rule IDs that:
1. The reply mentions (matched by RULE_ID regex: `\b[A-Z]+-\d{3}\b`)
2. The search actually found (present in passages)
3. In the order the reply first mentions them (deduplicated - each ID once)

If the reply says "Per FIN-099 and FIN-001, meals are covered (FIN-001)" but passages only contains FIN-001 and FIN-003, return ["FIN-001"]. FIN-099 is never returned because it wasn't in passages.

**Why this matters:** The finance team needs to verify every answer. A made-up rule ID like FIN-099 would mislead them and break trust.

**How it's tested:** `test_only_rule_ids_the_search_found_are_kept()` gives a reply mentioning FIN-099, FIN-001 (twice), with passages containing only FIN-001 and FIN-003. Result must be ["FIN-001"]. `test_a_made_up_rule_is_never_shown_as_a_source()` runs the full handler flow where Gemini cites FIN-001 and FIN-099, but only FIN-001 appears in citations.

## Guardrails

### G1: No rule swallows another
When parsing rules, each rule's text must stop at the next rule's heading. The regex matches "### **RULE-ID Title**", so we find all heading positions first, then slice text between them. This prevents FIN-001's text from accidentally including FIN-003's content.

**How it's enforced:** Use `RULE_ID_PATTERN.finditer()` to find all matches and their positions. For each rule, text is `handbook[end_of_heading:start_of_next_heading].strip()`.

### G2: Score range is [0, 1]
Chroma returns cosine distance (0 = identical, larger = more different). We convert to similarity: `score = 1 - distance`. Due to floating point precision, distance can slightly exceed 1, giving negative scores. We clamp: `score = max(0, min(1, 1 - distance))`.

**How it's enforced:** The score calculation in `search()` uses `max(0, min(1, ...))` to guarantee the range.

### G3: Only real IDs are cited
`found_rule_ids()` is pure Python - no AI call. It extracts all IDs from the reply using the RULE_ID regex, then filters to keep only IDs present in `[p["rule_id"] for p in passages]`. Made-up IDs are never returned.

**How it's enforced:** Use a set of found IDs for O(1) lookup: `found = {p["rule_id"] for p in passages}`. Filter: `[id for id in reply_ids if id in found]`.

## Summary of Tests

| Test | Verifies |
|------|----------|
| `test_the_handbook_splits_into_its_12_rules` | FR1: 12 rules with valid IDs |
| `test_each_rule_has_its_id_title_and_text` | FR1 + G1: rule text stops at next rule |
| `test_the_closest_rule_comes_first` | FR2: best match first, score >0.99 |
| `test_passages_are_best_first_with_all_their_fields` | FR2: sorted descending, scores [0,1], all fields |
| `test_only_rule_ids_the_search_found_are_kept` | FR3 + G3: filters out made-up IDs |
| `test_a_made_up_rule_is_never_shown_as_a_source` | FR3 + G3: end-to-end with handler |
| `test_live_the_meal_question_finds_fin_001` | FR2: real search finds FIN-001 for meal question |

All tests except the live one use fake embeddings and a throwaway Chroma collection, so no API key needed during development.

## How RAG Works Here

**The flow:**
1. Employee asks: "What is my meal limit?"
2. `search()` embeds the question and finds top 5 handbook rules (finds FIN-001: Meals)
3. Handler gives those passages to Gemini as context
4. Gemini replies: "Your limit is ₹2,500 per FIN-001"
5. `found_rule_ids()` extracts FIN-001, checks it was in passages, keeps it
6. Employee sees the answer with FIN-001 cited as a source they can verify

**Why not just search keywords?** Semantic search with embeddings finds "meal limit" matches "FIN-001 Meals" even though the words differ. It also ranks "FIN-003 Submission deadline" lower because it's less relevant, even though it mentions "claim" like the question might.
