# No-cut follow-up, J-4962 (2026-11-29)

Author: Claude. Read while Du was running (booted 2026-11-28 22:15 NZ). No model calls were made. Scripts and the two
site lists are in `docs/lab/J-4962_data/`. Nothing here is a founder ruling.

## 1. Result in short

1. Over-budget warnings have stopped. `data/nascence.log` holds 42 `PROMPT OVER BUDGET` lines, all between 2026-11-24
   18:23 and 2026-11-26 20:27. There are none after the restarts of 11-27 08:20, 11-27 12:15 and 11-28 22:15.
2. The background lane on Ramses (:11441) really has a 4,096-token window, not 8,192 as the job briefing said. Five
   prompts of 19,907 to 21,076 characters were refused by the hub in under 1.3 seconds on 11-25, and two calls ended
   exactly at 4,096 tokens (4,010 prompt + 86 reply, 3,913 prompt + 183 reply), so those two replies were ended by the
   window. Since the fixes of 11-26 the largest prompt on that lane is 2,533 tokens (62% of the window).
3. The warning threshold is cautious. It assumes 3.0 characters per token. The 45 over-budget calls that have a token
   count measured 3.55 to 4.82 characters per token (most near 4.4). The warning also looks only at the user message, not
   the system prompt. The token counts in `data/llm_latency.jsonl` are the better instrument.
4. The 11460 and 11470 lanes are retired. Nothing in `core/` or `nodes/` routes to them (only comments mention them), so
   `_MAX_PROMPT_CHARS_CPU = 12000` in `core/model_client.py` is a dead branch and no window needs to be raised.
5. One live prompt cut was found and fixed: `core/closure.py` `_dream_prompts` passed only the last 600 characters of
   the last dream scene to the "what was faced" memory prompt (P-0062). 440 of 1,157 logged dream narratives (38%) are
   longer than 600 characters, so the text began mid-word for those. It now goes in whole (longest logged: 2,836
   characters). Takes effect at the next restart.
6. List-length limits: 541 constant list limits in `core/` and `nodes/`; 81 sit in or next to a function that calls a
   model, and reading those 81 gives about 40 sites in 33 groups where a prompt is shown the first or last N items and
   the rest are dropped (table in section 4). None was changed. They need a founder rule (section 5).
7. The E1, E2, E6 and E14 reruns were not run. They need several hundred calls on the hot lane seat, which is not
   allowed while Du is live. A lab job is queued for the next time Du is down.

## 2. Prompt sizes since the no-cut change (`data/llm_latency.jsonl`, rows since 2026-11-24)

Prompt tokens as counted by the model server. "Since boot" is since 2026-11-28 22:15 NZ.

| Lane | Window | Calls with a count | p50 | p95 | p99 | max | max since boot | Largest caller |
|---|---|---|---|---|---|---|---|---|
| :11433 hot (qwen3.5:9b) | 24,576 | 5,629 | 2,571 | 5,198 | 7,361 | 11,188 | 6,981 | RecallNode (max 11,115), then the idle thought (max 8,388) |
| :11441 Ramses background | 4,096 | 2,489 | 858 | 2,308 | 3,146 | 4,010 | 2,533 | self-relate check (4,010), Follow Line `_gen_json` (3,913) |
| :11442 dreamer | 8,192 | 59 | 558 | 6,548 | 7,679 | 7,679 | 999 | old dream episode prompt (7,679, before the collision dream) |
| :11439 judge 1 | 8,192 | 52 | 756 | 1,343 | 4,698 | 4,698 | 824 | one old dream episode (4,698) |
| :11440 judge 2 | 8,192 | 1,181 | 263 | 724 | 1,565 | 2,419 | 765 | stand-deed judge (2,419) |

Limits of this table: 14,852 of 16,033 rows on :11440 and 533 of 585 on :11439 carry no token count (calls made through
the judge panel), so the judge hubs are only partly measured. The hot lane window was confirmed live from the server
(`/api/ps` reports `context_length` 24576, 6.3 GB).

Over-budget warnings by caller (42): Follow Line `_gen_json` 13, `SubconsciousNode._self_relate_check` 13,
`NodeBase.run` (Curiosity) 9, `DreamNode._gen_episode` 5, `SubconsciousNode._t5_compile` 1,
`InnerMonologueNode._author` 1. Outcome of those 42 calls: 35 answered, 5 refused at once by the hub (4 Curiosity, 1
self-relate), 2 dream calls with no latency row.

The briefing's three worries: essays stored whole and Follow Line returns show up above as the Follow Line and
self-relate rows on :11441, already reduced by the 11-26 fixes (commits bc6fb35e and 30167849); long user messages to
`core/left_lane.py` do not appear among the large callers on any lane.

## 3. Text slices the census could not classify (the "OTHER" group)

`scripts/cut_census.py` counts 981 OTHER slices (N from 20 to 4000, first-N only). The new script also counts last-N
slices and finds 1,010. Of these, 259 sit in a function that calls a model or in a builder-named function of such a
module. 118 of the 259 are plainly log rows, ids or comparisons. I read the other 141 lines. Result:

| Site | What it is | Reaches a model? | Done |
|---|---|---|---|
| `core/closure.py:249` | last 600 characters of the last dream scene | yes, prompt P-0062 | fixed, whole text |
| `nodes/dream_node.py:621` | last 200 characters of the previous scene in the old dream episode prompt | yes, but the path is off while `DREAM_COLLISION_ON = True` | not changed; that prompt ran at 7,679 of 8,192 tokens, so it is a design item if the old path returns |
| `nodes/dream_node.py:1167` | last 300 characters of a carried dream narrative when `final_narrative` is missing | feeds the same old path | not changed |
| `nodes/consolidation_node.py:356` | last 20 held cycles when the batch flag is off | yes (a list limit, not a text cut) | in the table below |
| `nodes/dream_node.py:452`, `:1025`, `core/follow_line.py:1126`, `nodes/inner_monologue_node.py:6278`, `core/dream_met.py:269` | first 400 to 1,500 or last 260 characters before an embedding call | an embedding model, not a prompt | left; noted for the founder question |
| the other 130 or so | log rows, shadow rows, error strings, stored record fields | no | left |

Not read: 751 slices in functions that neither call a model nor have a builder-like name (21 of them have a
builder-like name in a module with no model call). A slice there can still reach a prompt through another module. The
list is `docs/lab/J-4962_data/text_slices_other.csv`, tier C.

## 4. List-length limits that feed a prompt (read from the code line, not traced end to end)

"First N" means the first N in the order the list arrives; "last N" the most recent N. Recall calls (`k=`) pick by
relevance; the rest pick by position.

| # | Site | Prompt it feeds | Limit |
|---|---|---|---|
| 1 | `core/commitment_ledger.py:763` | defeater judge | first 5 deeds |
| 2 | `core/curator.py:74` | character voice render | first 6 commitments |
| 3 | `core/curiosity_worth.py:77` | curiosity worth grade | first 6 recent questions |
| 4 | `core/follow_line.py:933` | stop-consequences | first 3 consequences |
| 5 | `core/follow_line.py:1430-1434` | Follow Line render | first sentence of each snippet; first 1 can-do |
| 6 | `core/journal.py:365` | journal entry | first 12 deeds |
| 7 | `core/lane2.py:2323` | coherence check | last 6 factual notes |
| 8 | `core/left_lane.py:951` | self-revision grade | first 8 pieces of evidence |
| 9 | `core/left_lane.py:1383` | additive-or-replacing judge | last 6 samples |
| 10 | `core/left_lane.py:1475` | claim test | first 12 sample thoughts |
| 11 | `core/left_lane.py:1551` | render | first 3 facts |
| 12 | `core/closure.py:614` | line-settled prompt | first 3 grounds |
| 13 | `core/pursuits.py:1028`, `:1048` | pursuit return seed | recall k=3, then first 2 bits |
| 14 | `core/reentry_p2.py:575` | scene re-entry | first 3 dissonances |
| 15 | `core/peer_model.py:258` | (model output kept) | first 3 topics |
| 16 | `nodes/dream_node.py:381` | dream recall | k=6 |
| 17 | `nodes/dream_node.py:626` | old dream episode | first 3 symbols |
| 18 | `nodes/dream_episode/attempt_collision_scene.py:56`, `:139` | collision dream | 3 tensions; first 2 judged |
| 19 | `nodes/dream_episode/seed_part_scene_prompt.py:39-57` | collision scene prompt | 2 loose thoughts, then one per later scene |
| 20 | `nodes/inner_monologue_node.py:3716` | idle thought, curiosity recall | k=5 |
| 21 | `nodes/inner_monologue_node.py:3790`, `:3810` | idle thought, founder recall | top 10, then first 2 above the floor |
| 22 | `nodes/inner_monologue_node.py:4441` | idle thought, knowledge line | k=1 |
| 23 | `nodes/inner_monologue_node.py:5295` | peer thread context | last 2 |
| 24 | `nodes/inner_monologue_node.py:5360` | reading excerpts | first 4 |
| 25 | `nodes/inner_monologue_node.py:6936`, `:6968` | essay author | recall k=5; first 4 outline parts |
| 26 | `nodes/subconscious_node.py:1543-1552` | T2 synthesis | 6 pieces of world material |
| 27 | `nodes/subconscious_node.py:1574` | T2 synthesis | 2 shadow event texts |
| 28 | `nodes/subconscious_node.py:1633` | T2 synthesis | last 3 resolution attempts |
| 29 | `nodes/subconscious_node.py:3054` | T4 deliberation | 6 pieces of world material |
| 30 | `nodes/subconscious_node.py:2595` | T4 self-authoring | first 14 pieces of evidence |
| 31 | `nodes/subconscious_node.py:3527` | T5 compile | first 6 of the cluster |
| 32 | `nodes/subconscious_node.py:3891` (and `:3810`, 200 themes) | theme synthesis | first 6 of the cluster |
| 33 | `nodes/consolidation_node.py:356` | consolidation (batch flag off) | last 20 cycles |

Limits of this table: the script only sees a constant bound, and it ranks a site by whether its own function calls a
model. 460 further list limits sit in functions that do not (recall services, seed-part helpers, stores). Some of those
feed prompts too. The full list is `docs/lab/J-4962_data/list_limits.csv` (tier C).

### 4b. Tier C: limits and cuts in helpers (J-5153, 2026-12-08)

Read from the code line and, for the text cuts, the consumer. Rerun with `docs/lab/J-5153_data/list_limit_census.py`
(470 list limits and 675 text slices in tier C today). Log rows, status fields, ids, dedupe keys and embedding queries
were set aside by pattern or by eye; the sweep is a reading, not a proof that nothing else reaches a model.

Group letters are D-1103's: (a) recall k=, (b) most recent N of a running history, (c) first N of the things the
prompt is about. No list limit was changed.

| # | Site | Prompt it feeds | Limit | Group |
|---|---|---|---|---|
| 34 | `nodes/executive_node.py:80`, `:104` | executive | last 5 and last 4 exchanges | b |
| 35 | `nodes/executive_node.py:95`, `nodes/reflection_node.py:186` | executive, reflection | first 3 founder recalls | a |
| 36 | `nodes/executive_node.py:363` | executive | first 6 memory fragments | a |
| 37 | `nodes/reflection_node.py:171`, `:204`, `:229` | reflection | last 5, last 3 intentions, last 2 thoughts | b |
| 38 | `nodes/reflection_node.py:195` | reflection | first 2 recent dreams (newest first) | b |
| 39 | `nodes/recall_node.py:185`, `nodes/episodic_buffer_node.py:146`, `nodes/voice_node.py:344` | recall, scene, voice | last 4, 2 and 2 exchanges | b |
| 40 | `nodes/recall_node.py:252`, `nodes/episodic_buffer_node.py:197` | later nodes read the output | first 3 tensions, 3 dissonances | c |
| 41 | `nodes/curiosity_node.py:261` | curiosity | last 10 themes | b |
| 42 | `nodes/curiosity_node.py:490` | later readers of the output | first 3 questions | c |
| 43 | `nodes/dream_node.py:993`, `:843` | dream materials, bridge | first 6 curiosities, 3 symbols | c |
| 44 | `core/night.py:439`, `:448` | night material | first 6 world rows, 3 open intentions | c |
| 45 | `core/essay_lesson.py:528`, `:532` | essay author | first 80 notes, 15 prior notes | c |
| 46 | `core/orchestrator.py:1838` | every node that reads history | last 6 exchanges | b |
| 47 | `core/orchestrator.py:3347`, `:3355` | stored memory of the cycle | first 2 tensions, 2 dissonances | c |
| 48 | `core/study_note.py:115`; `core/left_lane.py:272` | stored study note; left-lane take | first 20 and 3 key facts | c |
| 49 | `core/affections.py:86`, `core/peers.py:984` | affection note, peer buffer | first 3 loves | c |
| 50 | `core/wandering.py:554` | wandering render | last 4 items | b |
| 51 | world renderers (`core/spatial.py:523`, `core/garden.py:1006`, `:1737`, `core/study_life.py:1745`, `core/wood_life.py:415`, `core/garden_knowledge.py:193`) | what a look or scene line says | first 2 to 3 things | c (world wording) |

Text cuts that a model reads, now whole behind switch `tier_c_whole` (default off, Travis flips):
`core/night.py` waking dream line (last 260 characters), `core/source_sight.py` code line shown to the grounding
step (200), `core/goals.py` goal text offered back in the idle thought (400), `core/study_note.py` note body fields
(300 to 6,000).

Left as they are: `core/condensed_thought.py:219` keeps the last 1,500 characters of a seed in a shadow row that only
an offline judge reads; short labels (`about`, titles, subjects, keywords).

## 5. What needs the founder

One question, opened in the decision ledger: what rule separates a list limit that is part of a prompt's job from one
that is a cut to fit. A proposal to react to, not a ruling:

- A recall call with `k=` picks the most relevant few out of thousands. No prompt can take them all, so the number is
  part of the prompt's design. Rows 13, 16, 20, 21, 22, 25.
- "The most recent N" of a running history (rows 7, 9, 23, 28, 33) is a choice of how far back the prompt looks.
- "The first N of the things this prompt is about" (rows 1 to 4, 6, 8, 10 to 12, 14, 24, 26, 27, 29 to 32) is the kind
  the 2026-11-24 ruling describes: the prompt is about the deeds, the evidence or the cluster, and it is shown only part.
  These are the ones to go through prompt by prompt.

## 6. How to rerun

```
python docs/lab/J-4962_data/list_limit_census.py      # the two site lists
python docs/lab/J-4962_data/prompt_window_read.py     # section 2 table (reads data/llm_latency.jsonl, read-only)
python docs/lab/J-4962_data/over_budget_outcomes.py   # the 42 warnings joined to their call outcome
```
