# J-6263: mid-scale cosine thresholds set after the whole-text re-embed (follows J-6260 / F-7334)

Claude's measurement, 2026-12-17, Du down, no model call, no embedder run. Vectors read read-only from the live DB and
`data/memory/nascence_pre_wholeembed_20261216.db`. Method: for each operation, take its own population (stored vectors,
old vs new), find the fire rate at today's value on old vectors, and set the new value that fires at the same rate on new
vectors. Where the decision persists (a link, a revision) the value is rounded up (precision). Scratch scripts
`J-6263_load.py`, `J-6263_ops.py`, `J-6263_ops2.py`, `J-6263_heal.py` live in the session scratchpad, not the repo.
Code change is on branch `jobrun/J-6263` commit eb3a6a01 (worktree, not merged).

Caveat for every row: no labels, so "equal fire rate" is the standard, not "correct". Queries that the code embeds fresh at
run time (a new note, a human input) are proxied by stored vectors of the same kind, because no embedder was run.

| Threshold | Population measured | Old rate -> same value on new | Decision |
|---|---|---|---|
| study_note `_REVISE_SIM` 0.85 | per-query best match, 7,218 study rows vs latest 400 study rows (all changed) | 1.18% -> 3.34% | **0.90** (equal rate 0.894, rounded up: revision persists) |
| study_note `_LINK_SIM` 0.55 | same; mean links per note (cap 3) | 1.52 old; 0.55 on new gives 2.39 | **0.63** (equal mean links at 0.62; 1.39 at 0.63) |
| study_note `_RELATED_SIM` 0.35 | 1,500 book passages vs 800 study/essay rows, pair rate | 8.1% -> 23.2% | **0.45** (equal rate; lexical gate still applies) |
| grounded_learning `_COVER_SIM` 0.85 | fallback of `_REVISE_SIM` | - | **0.90**, kept equal |
| evidence_recall `MIN_SIM_WEAK` 0.55 | top-6 candidates per ask, 1,200 short queries (inner thoughts as proxy) vs 96,399 world fragments (85% changed) | 95.2% -> 98.5% (top-1..6 means rise 0.025) | **0.58** (equal rate 0.579) |
| evidence_recall `MIN_SIM` 0.30 | same | 100% both | stay: the floor never binds, rank (top-12) decides |
| chapters `CLUSTER_SIM` 0.70 | 3,000 unchaptered synthesis/inner/active_imagination rows, pairs | x1.03; neighbours per row 2.3 -> 2.4 | stay: sources are thoughts and syntheses (inner_thought 0.05% changed, synthesis 12%, active_imagination moved 0.98) |
| refinery `CLUSTER_SIM` 0.55 | 4,000 synthesis rows, pairs | 12.2% -> 12.5% | stay |
| refinery `INSIGHT_MATCH_SIM` 0.62 | synthesis vs 470 standing insights (6% changed), member level | x1.05 | stay (centroid level not measured; member level is a lower bound) |
| grounding_injection `ADVISORY_SIM` 0.70, `INTERVENE_SIM` 0.80 | thought vs recent thoughts (`_buf`, `redundancy`) | both sides short thoughts, vectors identical | stay, not exposed |
| grounding_injection `FRONTIER_THEME_SIM` 0.60 | reading excerpt vs 12 short curiosity themes (THEME_ALL_POOLS is True) | pair rate 0.01% -> 0.05%; recurring (>=2 of 12) 0.00% -> 0.03% | stay: SHADOW (log only), negligible, equal-rate 0.64 if ever wanted |
| orchestrator `_ENCOUNTER_SIM_THRESHOLD` 0.65 | input vs `get_active_shadow_embeddings` (latest 200 unresolved) | 1 of 200 changed; 125 of 62,591 shadow rows changed in all | stay, not exposed |
| store `PRIOR_SIM_THRESHOLD_HUMAN` 0.65 | best-of-N (62,591 shadow rows + 5,529 episodic >=0.6, 75% of those changed), 1,500 short unchanged lived rows as queries | P(best>=0.65) 54.7% -> 54.6%; equal-rate value 0.650 | stay: the shadow rows dominate the best-of-N (shadow alone 51.5%) and did not move |

Also not changed: `MIN_SIM` floors, `_REVISE_SIM` consumers other than grounded_learning (none found by Grep of core/nodes/scripts).

## associative_recall first `_refresh` heal (90,974 changed rows)
Timed on a scratch copy of `data/embedding_matrix.npz` (429 MB) and a read-only open of the live DB, using the real
`assoc_cache_sig` functions: read_signatures 1.7 s, changed_ids 0.1 s (90,974 found, matches J-6260), decode 91,112 rows
(90,974 plus new) 3.7 s, vstack 0.3 s, savez 0.5 s. Whole heal 8.2 s with a warm file cache (the DB read could be several times
longer cold, still well under a minute). Cheap enough: no need to delete the npz or heal ahead of the start. It runs once, in
the background build thread, not on the event loop.
