# DuX1 merged job J-5209: D-1145 carriers built, and the one held-out retest on the fixed conversion (lab, 2026-11-30)

Labels: **V** verified (measured or read this session), **I** inferred, **G** guessing. Author of every design choice, truth rule and reading: Claude (Sonnet 5.5). No founder label and no human label is used anywhere. The truth is the J-5178 truth (Claude's rules over stored edges), unchanged.
Du was stopped throughout (log ends `Nascence shutting down.` 12:43, re-checked before the read and after). Pre-registration: `docs/lab/J-5209_data/PREREG.md`, written before any retest metric was computed. Code: `scripts/dux1/carriers.py`, `j5209_*.py`, `tests/test_carriers.py`. Data: `docs/lab/J-5209_data/`.

## Part 1. The D-1145 carriers (V)
`carriers.py` is additive on top of `convert_fixes.py` (no `core/` or `nodes/` change, no live write). Built from a full DB copy (200,715 fragments) into seven volumes in the scratchpad.

| Family | Source rows | Carried | How |
|---|---|---|---|
| fragment_context | 141,646 | 141,646 CONTEXT/1 blocks (all 34 columns, nulls stay null) | 1:1, id `ctx:<fragment_id>`; 2 rows have no fragment: block kept, lab, no rel |
| at_moment rels | moment_ts 28,947 + own_moment_ts 16,207; 112,698 rows with no key | 45,154 AT_MOMENT rels to 16,222 moment stubs | exact float key only; both keys on 16,206 rows, never equal; NULL makes no rel |
| derived_from | 82,804 id refs (12,400 fragments, 69,726 shadow events, 678 unresolved) | 82,804 DERIVED_FROM rels | 7,883 dict entries have no id, stay in the row body only |
| chapter_id | 84,221 | 84,221 MEMBER_OF_CHAPTER rels | all 1,961 chapters are fragments |
| encounter_id | 68,476 in 21,457 groups | 68,476 IN_ENCOUNTER rels + 21,457 ENCOUNTER blocks | |
| memory_edge_flags | 2,280 | 2,280 attached as a `flag` attribute on the edge rel | edge body unchanged |
| co_recall_ledger | 197,585 parsable rows + blank line 184,858 | 197,585 SERVING/1 blocks (lab), 356,888 SERVED_IN rels, 44,565 shadow rows kept and marked `shadow: true` | no pair edges; 10 served ids (3 distinct) are not fragments, stubbed |

Counts equal J-5201's source counts. Carried records in total: 1,318,924 new lines; 34,437 id-only stubs.
- **Validator: 0 errors. Round trip: 0 mismatches in every family** (fragments, edges, links, dream_log, fragment_context, at_moment, edge flags, derived rels per fragment, ledger rows with ids in order and shadow mark). Volume sizes: memory 1.22 GB, context 196 MB, serving 244 MB, derived 148 MB.
- Suite: `run_phase0_tests.py` 95/95 (unchanged baseline; includes `test_fixes.py`); new `tests/test_carriers.py` 12/12 via `j5209_tests.py` (the suite runner file is not edited, so the new test is not in its list: a one-line addition would fix that).
- Fragments with any relation: 24.45% (after fixes 1-3) to **76.89%** (154,320), mostly from chapter and derived rels.
- Visibility is my reading, not a ruling: CONTEXT `du` (the experienced layer; hidden fragments `lab`), everything else `lab`.

## Moment key (I for the reading, V for the counts; for D-1138, D-1139, J-5204)
`moments.jsonl` 82,630 rows, **82,630 distinct ts, all on the 0.1 s grid, no two moments share a ts** (V), so the 0.1 s rounding at `core/moment.py:126` has caused no collision in this data. `own_moment_ts`: 16,207 values, all exact and unique keys to a moments row, and in all 16,207 the fragment text equals or starts with the moment's thought (V; the J-5201 note that it is "the same thought for 32%" is not reproduced by this text test, I guess it counted bit-identical embeddings, not checked). `moment_ts`: 16,216 distinct values, all exact and unique keys, joined fragments 28,947, but the fragment text is the moment's thought in only 9 rows (V): it is the moment the fragment was stored during, not the moment of its own thought; where both keys exist (16,206 rows) they are never equal (V; I infer moment_ts is the then-current, earlier moment). **moment_ts joins only 15 moments beyond the 16,207 own_moment_ts ones; together 16,222 of 82,630 moments (19.6%) carry an exact fragment key; 66,408 have none** (V). The J-5203 prefix join (rerun here) matches 77,799 moments, 16,134 already exact, giving 61,665 candidate pairs (V, equals J-5203's 77,799). So yes, moment_ts is an exact key to a moments row (I: and it is a second key, not a substitute for own_moment_ts), but it adds almost no moments; the older ~66k moments can only be reached by the labelled candidate layer.

## Part 2. The retest (V unless marked)
Design as pre-registered: the 54 frozen questions (sha256 checked by the run, file hash unchanged), methods A (BM25), B (cosine), D (time ±3600 s + diffusion + bridge), E (RRF), J-5178 code and settings, candidates the same 4,000 + 1,587 + 9 pool, graph = the full validated conversion (471,583 nodes, up to 713,090 edges), D_hold (answer-family edges removed) is the headline.
**Harness check: arm R0 (the unchanged lab graph) reproduces J-5178's `results.json`: 0 differing metric cells over all 11 methods.**
**Embedding source:** the 4,000 stored fragment vectors from the lab volumes (checked bit-identical to the DB copy; 0 of 4,000 differ, content and timestamps identical) and local MiniLM CPU for the 1,596 observation and hypothesis texts. **No arm read `data/embedding_matrix.npz`** (J-5207 is not touched). No model call besides that embedder.

R@10 (hit@10 is in `retest_tables.md`), mean over questions, class i n=27 / class ii n=19:

| arm | A | B | T only | G diff | G bridge | D_hold | E_hold |
|---|---|---|---|---|---|---|---|
| R0 i / ii | .58/.18 | .47/.24 | .36/.40 | .15/.11 | .15/.05 | .50/.39 | .62/.46 |
| a fixed baseline | .58/.18 | .47/.24 | .36/.40 | .13/.11 | .15/.05 | .48/.39 | .62/.46 |
| b +CONTEXT (moments exact) | | | | .42/.11 | .45/.05 | .50/.39 | .64/.46 |
| b_in +candidate moment layer | | | | .42/.11 | .45/.05 | .50/.39 | .64/.46 |
| c +SERVING (all rows) | | | | .39/.42 | .40/.37 | .61/.70 | .63/.46 |
| c_ns no shadow rows | | | | .32/.42 | .28/.37 | .65/.70 | .69/.46 |
| c_nd no source=dream rows | | | | .27/.14 | .29/.09 | .51/.42 | .61/.46 |
| c_nsnd neither | | | | .17/.14 | .17/.09 | .51/.42 | .62/.46 |
| e +chapter/derived/encounter | | | | .14/.11 | .16/.05 | .48/.39 | .62/.46 |
| f everything | | | | .57/.42 | .53/.37 | .61/.70 | .62/.46 |
| d: links off, each family alone, duplicate_of dropped | identical to a (all methods, all classes, 0 changed questions) | | | | | | |
(A, B, T are the same in every arm by construction: they use no edge. T_time is the temporal-only control; it beats D_hold in class ii in arms a, b, d, e: D_hold minus T is -0.018 [-0.053, +0.000].)
Same-origin null (oracle-informed base rate, analytic): R@10 0.28 class i, 0.15 class ii. By family (R@10, null / A / B / T / D_hold in a): H .02/.00/.11/.78/.74; DR .37/.37/.34/.05/.21; DP .08/.89/.60/1.00/1.00; OB .27/.54/.54/.15/.15; DAN .00/.33/.28/.22/.22. So in DR word match and embeddings sit at the origin base rate, D_hold is below it, and in H and DP the temporal control alone equals D_hold. The J-5178 conclusion stands on the fixed conversion.

### Per arm
- **(a) fixed baseline vs a0 (no fixes) and R0:** D_hold, E_hold identical to the pre-fix graph in class ii; class i D_hold .48 vs .50 in R0 (full-graph scope dilutes diffusion; the sample-closed arm a0_sc gives .50 exactly). Adding memory_links, the part_of backfill and dream bodies changed no question (paired differences 0 in all 46). **No gain.**
- **(d) memory_links on/off, three families split:** every arm identical to a. Reason (V): 0 of the 37 fragment questions have a query fragment with a link (707 of the 4,000 pool fragments have one, none is a query); observation and hypothesis questions cannot have links. 0 query-truth pairs are directly linked, 0 of 29 fragment questions have an identical-text truth. So **the frozen questions cannot test links at all**: null result, and also no leakage from the leakage-prone families.
- **(b) CONTEXT:** the CONTEXT blocks are leaf attributes; the graph change is AT_MOMENT. Class i D_hold +0.023 [+0.002, +0.053] over a (4 questions better, 0 worse), class ii 0; family DR .21 to .24 (4 of 20 questions, +0.03, interval excludes zero, beats T .05; below A, B and the null .37). Graph-only routes rise (G diffusion .13 to .42 in class i) because moment stubs connect fragments. The attribute route X_ctx (equal felt coordinates) adds nothing: D_hold_X minus D_hold -0.003 [-0.022, +0.009] (b_X). **Moments in or out: b and b_in are identical in every metric** (the 61,665 candidate rels are leaves; moments carry no text or sequence in this graph, so the layer can only bridge). Leakage check (post hoc, `leakage_moment.json`): the exact moment key is shared by all 24 of 24 query-truth pairs in DP and by 4 of 275 in DR, against 0 of 984 and 0 of 151 for same-origin random pairs, so a shared moment re-encodes "same dream sitting" in DP; DP is already at 1.00 from time alone.
- **(c) SERVING: the only large gain, and it is answer leakage.** All rows: D_hold class ii .39 to .70 (+0.316 [+0.158, +0.526]), DR .21 to .69, beats T by +0.298 [+0.105, +0.526]. Dropping the shadow rows changes class ii nothing (c_ns). **Dropping source=dream rows removes it: class ii .42 (+0.038 [+0.015, +0.068]), DR .28; D_hold minus T +0.020 [-0.030, +0.060], so it no longer beats the temporal control by interval.** Leakage (V, `leakage.json`): 275 of 275 DR query-truth pairs are co-served in a source=dream ledger row (0 of 151 for same-origin random pairs); 563 of 570 dream rows have exactly the id set of one dream's DREAMT_FROM edges (my set test), so these rows copy the answer relation the DR truth is made of. Without dream and shadow rows 50 of 275 pairs are co-served (18%) against 5 of 151 (3%). The SERVING route alone scores R@10 .69 in DR on all rows and .16 on clean rows; its top-10 overlaps B's top-10 by 51% (all rows) and 80% (clean rows): I read the clean part as mostly an embedding neighbour list (I, as F-3369/J-5201 said). Gain in class i: c .131 [+.048, +.233], c_nd +.027 [+.004, +.062], c_nsnd +.034 [+.010, +.069], and E_hold does not move (-0.014 to +0.063).
- **(e) derived rels (exploratory):** no change; 0 DR, DP or DAN query fragments have a chapter (3 of 8 controls do).
- **Controls:** the D graph abstains on 8 of 8 unlinked controls in R0 and a; once AT_MOMENT or SERVING or derived rels exist it fires on 8/8 (b, f) or 3/8 (c, e), so the one thing D could do that A and B could not (abstain on unlinked records, J-5178) is lost: the controls are "no stored edge", and now they have edges (they are not proven unrelated). 17 flagged transformed_into edges touch the pool; flags are not an arm.
- **Pre-registered gain rule:** declared for b (family DR only), c, c_nd, c_nsnd, f; not for d, e. Reading it honestly: c and f gain because of leaked dream rows; c_nd and c_nsnd gain +0.04 (class ii) with D_hold minus T inside zero; b gains +0.03 in one family from 4 questions. **There is no held-out gain from a carried relation that survives the leakage checks and beats time alone.** The headline of J-5178 (graph helps only through time proximity) is unchanged.

## What this does not show (G or I)
- The frozen questions barely touch the new relations (no link, no chapter on any fragment query), so "no gain" for d and e is partly "not tested", not "tested and failed". A question set built from the new relations would be a new, separately frozen test (job spawned).
- Same 54 questions, truth by Claude's rule from stored edges; class ii is n=19; intervals over questions, not corrected for 20 arms and 11 methods; the leakage checks that found the dream-row copy and the shared moment were added after seeing the SERVING and CONTEXT results (post hoc, stated).
- The same-origin null uses the truth's origin (oracle-informed). The 3,600 s window, 0.7/0.3 diffusion and 6.0 bridge limit were not tuned; no hub cap anywhere.
- D_hold removes the answer-family edges by J-5178's rules; it does not remove a relation that re-encodes them (the dream rows, the shared moment). I found those two; others may exist.
- Du-visibility of the carriers is not decided. Moments were not folded (D-1137). Identity estate, use logs, world_context, memory_pool_changes, recovered_fragments, shadow/light payloads: out of scope per D-1145.
- J-5207 untouched: whether the npz differs from the DB vectors is not tested here; the arms used DB vectors only.

## Data unchanged (V)
sha256, size and mtime_ns before and after (`guard_before.json`, `guard_after.json`): `nascence.db` a488483c..., `-wal` d93372ba..., `-shm` d694d858..., `moments.jsonl` 7433a799..., `world_substrate.json` 154bc598..., `dream_log.jsonl` 2659e09d..., `co_recall_ledger.jsonl` a5e320c0..., the frozen questions file, and the three lab volume files read: all identical. Work was done on a DB copy in the scratchpad; the lab volumes under `docs/lab/dux1_phase0` and `docs/lab/jsondu_phase0` were not written. Nothing staged or committed, no `.jsonl` ledger hand-edited.
