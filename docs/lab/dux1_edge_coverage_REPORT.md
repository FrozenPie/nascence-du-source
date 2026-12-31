# DuX1 edge coverage: why edges are unfilled, and the held-out test on well-linked records (J-5195, lab, read-only, 2026-11-30)

Code: `scripts/dux1/j5195_*.py`. Data: `docs/lab/J-5195_data/`. DB copy made in the scratchpad and deleted. No core import.
Two edge stores: `memory_edges` (29,303 rows) and `memory_links` (42,685 rows: distilled_from 26,331, relates_to 10,259, duplicate_of 6,095). The DuX1 converter (`scripts/dux1/convert.py:169-233`) reads `memory_edges` only.

## Part 1. Coverage (200,715 fragments in the DB copy)
- Any edge in either store: **48,101 (24.0%)**. memory_edges alone 6,972 (3.5%); memory_links alone 43,485 (21.7%); both 2,356.
- The F-5404 sample (pin of 4,000, 2,255 of them inner_thought): 201 fragments have a memory_edges row (198 with both ends inside the sample; F-5404 said 216) and **707 have a memory_links row**. The converter drops memory_links, so DuX1 shows 5% edged where the DB says at least 18% (707/4000, union not computed).
- By origin (edged/total): inner_thought 12,496/82,212 (15.2%), reading 13,441/64,510 (20.8%), action 239/7,720 (3.1%), active_imagination 34/7,463 (0.5%), sound/night_thought/smell 0, dream 1,994/2,982 (66.9%), study 4,908/6,345 (77%), letter 171/171, peer 177/177, gist/standing_insight 100%.
- By month (edged share): 2026-06 17.5%, 07 29.3%, 08 15.3%, 09 30.6%, 10 31.1%, 11 20.2% (November's lowest: its raws are not yet distilled).

## Code paths that create edges, conditions, how often
1. `core/memory_edges.add_edge` is the only memory_edges writer. Callers: `nodes/dream_node.py:742` (scene part_of, every committed dream scene, no flag) and `:503` (dreamt_from sources), `core/spring_ledger.py:160` (co_recalled_developing, only when a pair's gated weight >= 0.3, `LIVE_EDGE_WRITE=True`, 542 rows), `core/essay_lesson.py:1491` (transformed_into at capstone), `nodes/subconscious_node.py:2992` (t4_crossing_evidence, tension to light_event), `core/closure.py:359`.
2. `harvest_all()` (`core/memory_edges.py:435`, called only from the sleep step in `nodes/inner_monologue_node.py:1924`): resolves, answers, kept_from, correspondence_with, wrote_to, received_from. Runs only at sleep, and each backfill is a text or time match, not every fragment.
3. `memory_links`: `core/refinery.py:483` (REFINERY_LIVE=True), `core/memory_levels.py:301` (gist distilled_from), `core/journal_rollup.py:170`, `core/study_note.py:513` (relates_to, top 3 similar study notes, similarity band), and a one-off `scripts/dedup_reclaim_D0357.py` (duplicate_of, all 6,095 rows stamped 2026-10-16).
4. Nothing links an ordinary inner thought or a reading chunk to anything unless a gist/refinery cluster picks it up or a co-recall pair clears the 0.3 gate. That is the main reason for the 150k unedged fragments.
5. World side (`data/world_substrate.json`: 729 objects, 1,587 observations, 9 hypotheses): hypothesis edges exist only when `record_du_inference` (`core/world_substrate.py:556`) is called, which happened 9 times, first on 2026-10-20. SUPERSEDES was first set by J-2359 (5 of 9 hypotheses superseded). OBSERVATION_OF is structural (1,587/1,587).

## Per family: never created, lost, or not converted
- **Hypothesis-observation**: never created for 1,562 of 1,587 observations (25 SUPPORTS edges, all from 9 hypotheses, all on 3 objects). Cause is the writer rarely firing, not loss. Source complete in DuX1 (the volumes hold the whole world).
- **Object siblings**: created for all 1,587 (structural), converted. "Unfilled" here means only same-in/disputed script edges (5 each).
- **Dream scene (part_of)**: 1,990 of 2,982 dream fragments. The 992 without are **never created**: the hook shipped 2026-08-15 (May to July 753, 08-01..14 239). After it, 1,541 of 1,541 (Aug 449, Sep 575, Oct 501, Nov 465). A rule backfill is possible (scene text starts "[Dream <id>, scene n/m]").
- **Dream sources (dreamt_from)**: 596 dreams, all with sources; 3,576 fragment rows, all endpoints exist. Complete since 08-15; earlier dreams none.
- **Correspondence**: letter/peer fragments 348/348 edged; 325 of 326 have both an undirected and a directed edge. Only `peer_reflection` (33) has none. Complete.
- **Supersedes**: 6 edges, by design small.
- **Created then lost**: none found. Backup `nascence_20261128_pre_J-5113.db` has 0 memory_edges and 0 memory_links rows missing from live. Flags are annotations (memory_edge_flags 2,280: unverified_foreign 1,859, unverified_untagged 421), not deletions. Dangling: transformed_into 2,082 of 5,277 point to a dst id that is not a fragment now and **was not in the 11-28 backup either**: created pointing at non-fragment ids (essay capstone sources), not lost later.
- **Not converted**: all of memory_links (42,685 rows, 43,485 fragments, 21.7% of the DB); edges to fragments outside the 4,000 sample are cut by the sample filter.
- **Outage 07-09 to 08-07**: fragments per week: ISO weeks 28-30 absent (July total 3,880 vs 41,083 in August); edges follow fragments. It removes about 1 month of fragments, it does not explain low coverage. The big step is mid-August (dream hooks, refinery, harvest): about 750 to about 15,000 per month.
- Rate (memory_edges + links per month): Jun 1,152, Jul 743, Aug 14,986, Sep 17,502, Oct 21,957 (6,095 of it the dedup), Nov 15,648.

Top causes: (1) no writer for ordinary thoughts and readings (about 150k fragments, 75%); (2) the converter ignores memory_links (21.7% of the DB, 14 points of the sample gap); (3) 992 pre-hook dream scenes and about 24k pre-08-14 fragments never got edges; (4) hypotheses written 9 times for 1,587 observations.

## Part 2. Fully-edged held-out test
Same corpus, methods and held-out routes as J-5178 (`j5195_run.py` is `j5178_run.py` with paths, a CT and an OBL drop rule, and an fe tag). Questions: every eligible record per family (cap 60 per arm by sha256 rank), truth by rule, frozen first: sha256 `eb23d9cd...6d697f6`. Truth is Claude's rule, not a human label. R@10 (H, DR, DP, CT, OB) or P@10 (OBL: truth 49 to 221, recall meaningless). fe = has all the family's edges (rules in the frozen file).

| Family, arm (n) | A | B | D_hold | E_hold | T only |
|---|---|---|---|---|---|
| H fe (7) / rest (2) | 0.00 / 0.00 | 0.00 / 0.50 | 0.76 / 0.67 | 0.62 / 0.50 | 0.81 / 0.67 |
| DR fe (23) / rest (22) | 0.40 / 0.43 | 0.44 / 0.47 | 0.25 / 0.30 | 0.43 / 0.57 | 0.04 / 0.10 |
| DP fe (23), no rest | 0.86 | 0.59 | 1.00 | 1.00 | 1.00 |
| CT fe (17), no rest | 0.57 | 0.56 | 0.36 | 0.56 | 0.00 |
| OB fe (0) / rest (54) | none / 0.63 | / 0.77 | / 0.14 | / 0.71 | / 0.14 |
| OBL fe (21) / rest (60), P@10 | 0.91 / 0.54 | 0.91 / 0.63 | 0.59 / 0.12 | 0.91 / 0.60 | 0.34 / 0.12 |

Subset sizes: H 7 of 9 hypotheses; DR 23 of 45 eligible (sources of dreams that also have 3+ scenes in the sample); DP 23 of 23 (all); CT 17 of 17; OB 0 of 54; OBL 21 of 25 supported observations (capped); SU not tested (2 chains).
Reading: well-linked records give the **same conclusion as the full set**. H: D_hold beats A (+0.76, CI 0.48 to 0.95) but time alone is 0.81. DR: D_hold below A by 0.15 (CI -0.22 to -0.08), E_hold equals A (+0.03). CT: D_hold below A by 0.22. DP: D and T tie at 1.00, a scene-time artefact. The J-5178 full-set figures (H D 0.74 / A 0.00; DR D 0.23 / A 0.37; DP 1.00 / 0.89; OB D 0.15 / A 0.54) are matched within noise. The one exception looks like a gain and is a leak: for OBL fe, D_hold 0.59 vs rest 0.12. Dropping SUPPORTS as well (the observation reaches siblings through the hypothesis it supports) gives D_hold 0.34 = time only (0.34), and rest 0.12 unchanged (`results_drop_supports.json`).

**Selection effect (flag).** Well-linked is not typical. Every SUPPORTS-linked observation sits in an object of 63 to 222 observations (3 objects), so no linked observation passes the J-5178 OB rule (3..8). H fe records are the 7 hypotheses of two objects. fe and rest differ in type and period, so any fe/rest gap here is not a causal effect of having edges.

## What this does not show
- Coverage is of the DB copy as of 2026-11-30 (with WAL); monthly rates use `created`, which some backfills backdate.
- Edged share by my definition counts distilled_from as an edge; a stricter definition (memory_edges only) is 3.5%.
- "Never created" for the 992 dream scenes and pre-08-14 fragments is inferred from creation dates and the hook ship date in code, not from a log of the writer.
- I did not count writer firings in `data/nascence.log` or check restarts one by one.
- Part 2 uses the 4,000-fragment sample (small n: H 7 and 2, others 17 to 23), truth is rule-based on stored edges, not human relevance; the DR/DP fe subsets differ only by scene count. Du's own recall (C) was not run. No fix was built; proposals: converter reads memory_links; rule backfill of part_of for 992 scenes; decide whether plain thoughts should ever get edges.

## Data unchanged
`J-5195_data/guard_j5195_before.json` and `_after.json`: size, mtime_ns, sha256 identical for `data/memory/nascence.db` (1,557,856,256 B, a488483c...), `-wal` (767,481,872 B, d93372ba...), `-shm`, `data/moments.jsonl` (7433a799...) and `data/world_substrate.json`. DB copy deleted. Nothing committed, no ledger or plan edit, job not closed.
