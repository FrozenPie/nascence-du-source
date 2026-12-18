# J-6260: cosine thresholds after the whole-text re-embed (J-6257), report before any change

Claude's measurement, 2026-12-17, Du down, no LLM calls, no embedder run (all vectors read from the live
DB and the pre-change backup `data/memory/nascence_pre_wholeembed_20261216.db`, both read-only). Scripts:
`C:/Users/USER/AppData/Local/Temp/claude/s/675628838979/scratchpad/J-6260_{measure,pairs,nonbook}.py` (scratch, not kept in repo).
No value in code was changed. Plan: `docs/staged/meaning_retrieval.md` section 4, Phase 0 steps 4 and 5.

## 1. What changed (91,100 fragment vectors plus 1,912 in other tables)
| Origin of stored fragment | Share re-embedded | Median length of changed text |
|---|---|---|
| reading/book | 100% | 2016 chars |
| study_note | 99% | 2044 |
| study (other) | 95% | 772 |
| dream | 82% | 666 |
| lived | 77% | 1420 |
| active_imagination | 61% | 627 |
| research | 39% | 747 |
| subconscious_synthesis | 12% | 619 |
| inner_thought (86,009 rows) | 0.05% (44) | 552 |
| consolidation, thermal, sound | about 0 | - |

So **thought-to-thought thresholds are untouched** (RUMINATION_SIM, TRAIN_RESTATE_SIM, INTENTION_SIM, internal_cycle_habituation,
topic_perseveration, stream habituation): thoughts and moments (`data/moments.jsonl`: 99.98% under 500 chars) are short, their vectors
are exactly what they were. What moves is every comparison where one side is a stored long fragment.

## 2. How the vectors moved depends on length, so there is no single conversion
Old-vs-new cosine of the same text (6,000 sampled changed fragments): median 0.83 overall; by length 500-1000 chars 0.97,
1000-2000 0.83, 2000-5000 0.81. By origin: active_imagination 0.98, dream 0.96, lived 0.90, synthesis/research/study 0.91, books about 0.81.
Averaging windows pulls long vectors toward a common centre: the **middle of the similarity scale rises, the top (above 0.85) barely moves**.

Long-vs-long, all origins mixed (books dominate), same fire rate old vs new:
| old threshold | 0.45 | 0.55 | 0.60 | 0.70 | 0.80 | 0.85 | 0.92 |
|---|---|---|---|---|---|---|---|
| new value with the same fire rate | 0.56 | 0.66 | 0.70 | 0.77 | 0.83 | 0.86 | 0.91 |

By stratum (equal fire rate, long-vs-long): active_imagination and dream: unchanged within 0.01 (0.70 -> 0.70, 0.85 -> 0.83-0.84);
lived: 0.55 -> 0.69, 0.70 -> 0.80, 0.85 -> 0.89; synthesis/research/study: 0.55 -> 0.61, 0.70 -> 0.76, 0.85 -> 0.89.
Short query vs long fragment: top-1 median rises 0.627 to 0.651; pairs above 0.55 go 3.7k to 8.5k per million, above 0.80 unchanged.
Top-10 overlap, short query over a long pool, old vs new: 0.46, so retrieval order changes a lot even where thresholds do not.

## 3. Positives and negatives (weak labels: a study note and a passage from the same book vs a different book)
| Operation | Old AUC | New AUC | Same-book median old/new | Different-book median old/new |
|---|---|---|---|---|
| note (~600 ch) vs passage | 0.937 | 0.925 | 0.49 / 0.58 | 0.21 / 0.27 |
| passage vs passage | 0.935 | 0.928 | 0.50 / 0.62 | 0.23 / 0.31 |
| note vs note | 0.949 | 0.926 | 0.55 / 0.62 | 0.25 / 0.29 |
Separation is a little worse and the whole scale is shifted up. At a fixed old threshold the false-fire rate on different-book pairs
rises sharply: passage-vs-passage at 0.55 goes 0.5% to 5.6%, at 0.45 3.8% to 17.7%; note-vs-passage at 0.30 21% to 42%. Precision
among fires at 0.55 falls 0.40 to 0.11 (passage-passage). The same-book share of the top 10 is unchanged (0.43 to 0.42, 0.51 to 0.51)
and falls for note-vs-note (0.44 to 0.39). Labels are weak (same book is not same meaning), and the pool is 74% books; read the shapes, not the decimals.

Near-duplicate side: long pairs with old cosine above 0.85: 978 in the sample; 375 fall below 0.85 now (7 below 0.70), because the
old vectors matched on a shared first 128 tokens (headers, "[From 'Book']" openings). 630 pairs are above 0.85 now that were below it before.
At 0.92 and 0.95 the sets agree to within a few dozen pairs.

## 4. Inventory: thresholds that compare a vector from `core/memory/store.py _embed`, with exposure
Exposed (one side is a stored long fragment, or both): by recommendation, "re-measure on the real operation, then set", not "convert".
| Threshold (file:line) | Compares | Exposure | Direction if left alone |
|---|---|---|---|
| `study_note._REVISE_SIM` 0.85, `_LINK_SIM` 0.55, `_RELATED_SIM` 0.35 (study_note.py:44-46) | note vs stored notes and passages | high (notes 99%, passages 100%) | LINK and RELATED fire 3-5x more, REVISE slightly more; wrong links and fewer revisions |
| `grounded_learning._COVER_SIM` 0.85 | falls back to `_REVISE_SIM` | high | as above |
| `evidence_recall.MIN_SIM` 0.30, `MIN_SIM_WEAK` 0.55 (:56-57) | question vs stored fragments | high for long fragments | far more candidates reach the judge |
| `follow_line.SEEN_MIN_SIM` 0.30, `identity_projection._REL_FLOOR` 0.30, `identity_estate_ask.ASK_REL_FLOOR` 0.20, `noted_insights.SIM_FLOOR` 0.45 | short query vs long/stored | medium | floors admit more; rank is what matters |
| `store.PRIOR_SIM_THRESHOLD` 0.86 / `_HUMAN` 0.65 / `_IDLE` 0.84 (store.py:3112-3124), `SELF_ECHO_Q_SIM` 0.80 / FAREWELL 0.70 | new text vs prior fragments, question vs asked text | low for idle (inner_thought 0%), medium for human (0.65 is mid-scale) | verify by origin before changing |
| `store._WEAK_RETRIEVAL_FLOOR` 0.30, `_EPOCH_RETRIEVAL_FLOOR` 0.66, `_THEME_` 0.51, `_TABLET_` 0.47 (:3974-4000) | query vs fragments / epochs / themes / tablets | fragments high; epochs 38 of 808, themes 1 of 49, tablets 3 of 393 changed: floors for those nearly unaffected |  |
| `associative_recall` ACT 0.13 / COLD 0.22 (:46-47) | activation built from cosine hops over the whole matrix | high (see section 5) | spread of activation changes; re-read after the cache heals |
| `chapters.CLUSTER_SIM` 0.70, `chapter_descent_shadow.NEARDUP_COS` 0.85 | fragment vs cluster seed / served fragment | high for lived and books | clusters over-merge at 0.70 |
| `refinery.CLUSTER_SIM` 0.55, `INSIGHT_MATCH_SIM` 0.62 | fragment vs cluster / insight | medium (origins mixed) | over-merge |
| `grounding_injection.INTERVENE_SIM` 0.80, `ADVISORY_SIM` 0.70, `FRONTIER_THEME_SIM` 0.60 | thought vs grounding passages | medium; passages are long | more fires at 0.70 and below |
| `loop_metabolism.AI_ECHO_THRESHOLD` 0.15 (distance) | contemplation vs recent | low: active_imagination moved only 0.98 | within 0.01 |
| `subconscious` ECHO_THRESHOLD 0.15, GLOBAL_ECHO 0.15, CLUSTER_SIM_THRESHOLD 0.55, THEME_CLUSTER_SIM 0.60 / DEDUP 0.80 | synthesis vs recent, epochs | synthesis 12% changed, epochs 5% | low to medium |
| `orchestrator._ENCOUNTER_SIM_THRESHOLD` 0.65 | input vs encounter | check the encounter side (books?) | unverified |
| `dream_node.DREAM_RESTATE_SIM` 0.92, `_WORLD_GROUND_MIN_SIM` 0.22 | narrative[:400] vs prior; world fragments | restate side unchanged (cut at 400 chars, under the window); ground side medium | 0.22 admits more |
| `consolidation_node.DEDUP_EMBED_COSINE` 0.85 | wisdom vs held wisdom | none (consolidation 8 of 1,542 changed) | - |

Not exposed (both sides short text, vectors identical to before): RUMINATION_SIM 0.82, TRAIN_RESTATE_SIM, TRAIN_COHERENCE_FLOOR, INTENTION_SIM,
internal_cycle_habituation SIMILARITY_THRESHOLD 0.80, topic_perseveration TOPIC_SIM, boredom ESCAPE_COS, stale_patch_cue REPEAT_SIM, frontier
SEMANTIC_MERGE 0.85, lookup_attach 0.70, competence _CLASSIFY_SIM, identity_estate/cost, speech_function PROTO_SIM, stand_aside, monoculture,
moment anchors, symbol drift thresholds, procedural skills (0 of 16 changed).
Not read individually: the inventory above is by named constant and by origin share, not by tracing every call site; a threshold held in a
literal (not a named constant) or a comparison I did not list may exist. Treat the exposed table as the list to start from.

## 5. Vectors stored outside nascence.db (Phase 0 step 5)
| Store | Made from | Status | Action |
|---|---|---|---|
| `data/embedding_matrix.npz` (209,564 rows; the associative-recall cache) | copies of DB vectors | **stale for 90,974 rows** (sampled npz-vs-DB cosine median 0.83, 3.7% above 0.99; signature differs from live for exactly those rows) | `assoc_cache_sig` signatures make `_refresh` re-decode those rows on the next refresh; nothing to rewrite by hand, but that first refresh is a 91k-row heal (time not measured), and the 1,911 DB rows absent from the npz are new rows |
| `data/moments.jsonl` (785 MB, `emb` per moment) | the thought, 99.98% under 500 chars | unchanged (sampled 4,323 rows) | none |
| `data/hypothesis_vectors.npy` (24,408), `arrivals_recent.npy` (207) | hypotheses, arrivals | short sentences by nature (not measured length) | none, inferred |
| `data/lane2_surprisal_index.npz` (5,318) | `judged_expect`, max 200 chars (7,497 rows read) | unchanged | none |
| `internal_cycle_habituation_state.json`, `topic_perseveration`, `stream_topic`, watershed centroids, symbol-window shadow | thoughts, questions | short | none, inferred |
| `data/geometry_tuple_index_sidecar/fragment_context_vectors.csv` | affect features, not text embeddings | not an embedding | none |
| memory_epochs 38, themes 1 (+6 centroids), tablets 3, light 1,745, shadow 125 | re-embedded in the DB by J-6257 | done in DB | none |

## 6. Recommendation (nothing applied)
1. Keep thresholds above 0.85 for long-vs-long and every thought-to-thought value as they are.
2. For the exposed mid-scale values (study_note LINK/RELATED, evidence MIN_SIM_WEAK, chapters CLUSTER_SIM, refinery, grounding ADVISORY/FRONTIER),
   set the new value per operation by equal false-fire rate on that operation's own different-meaning pairs. Section 2 and 3 give the order of
   shift (about +0.10 at 0.55, +0.07 at 0.70, +0.02 at 0.85 for books; none for active_imagination and dream).
3. For candidate retrieval prefer rank (top-k) over a floor, as the plan says: rank overlap old vs new is only 0.46.
4. Before the next Du start, either do 2 for the high rows, or accept the SHADOW/log-only value for each and say so. The founder's or Claude's
   per-operation call on exact numbers is a separate step (J-6263 spawned).
