# J-5200: memory_links as a second adjacency for M2 edge-aware recall and memory_knowledge Improvement 2

Date 2026-11-30. Offline only. Du not touched. Labels: [V] verified (measured here), [I] inferred, [G] guessing.
Scripts and pre-registration: `docs/lab/J-5200_data/` (`PREREG.md` was written before any link-arm outcome was computed). Large intermediates sit in the session scratchpad, not the repo.

## Headline

1. [V] A faithful replay of the `m2_edge_aware` shadow rows is not possible from what the log holds. The row stores no seed ids and no importance snapshot. My rebuild of the greedy trail reproduces the logged top-6 origin sequence in only 113 of 1,565 events at best, and reproduces any logged edge-reached id in 8 of 65 relational events (const-importance regime). The pre-registered "faithful events only" gate therefore selects zero events. I fell back to the pre-registered "all events" analysis under three importance regimes and treat every replay number as approximate.
2. [V, replay-conditional] Adding `memory_links` raises reach a lot but does not raise the usage proxy. Relational mode, distilled_from (hub-capped) arm: events with an added memory go from 50 (edges alone) to 308, while the added memories score cos >= 0.4 against the next thought only 31.7% of the time (regimes: 17.1% / 26.1% / 31.7%). That is below the 0.40 bar and below the 39% live baseline. It is, however, above its shuffled null (23.0%, p = 0.005). Result: NOT SUPPORTED against the pre-registered bar.
3. [V] `relates_to` at the pre-registered weight (0.6 x link weight) is inert: 5 to 14 added memories in relational mode. At type weight 1.0 it adds 1,141 to 1,488 occurrences (375 to 599 events) with 23.9% to 26.4% >= 0.4, about four times its null (6.0%), but still below the bar.
4. [V] The 39% shadow baseline is mostly an origin base rate. On the real logged relational rows (304 scored edge-reached fragments, thought vector recovered), 39.8% score >= 0.4; random same-origin fragments score 34.2% (p = 0.008). 271 of 304 are letter/peer. Edges add about 5.6 points over the origin rate, not 39 points.
5. Leakage-prone families change nothing here. Raw vs clean (drop target, shared-neighbour-of-target, near-duplicate-of-trail) shares are 31.2% vs 31.7% (distilled_from), 25.6% vs 26.4% (relates_to tw1). `duplicate_of` adds 5 to 13 memories and 0% reach the bar. Link `created` time filter is a no-op because endpoint timestamps already enforce availability.

Bottom line for the plan: memory_links does not clear the bar to join M2's adjacency, and it does not make the case for Improvement 2's PPR on usage grounds. It is a valid answer that this does not change the usage proxy for the better; reach changes, quality does not.

## Method (what was actually done)

- Data: read-only snapshot of `data/memory/nascence.db` (opened `mode=ro`) into scratchpad npz/json, plus `data/associative_recall_shadow.jsonl` (2,130 m2 events, 1,583 with an `m2_usage` row; 1,565 with a recoverable next-thought vector). Canary (size + mtime of DB, WAL, shadow log, embedding cache) unchanged before and after.
- Next-thought vector [V]: the `inner_thought` fragment stored in [usage_ts - 0.05 s, usage_ts + 3 s]. It reproduces the logged `cos_sim` within 0.002 for 878 of 944 scored entries (187 of 187 in the first probe, error 4e-5).
- Trail rebuild: `recall_trail` and `recall_trail_edge_aware` re-implemented from `core/associative_recall.py:157-300`, using the live cached matrix `data/embedding_matrix.npz` (38,265 of its 199,037 vectors, mostly `reading`, differ from the DB embedding with cos < 0.99; see finding), time-masked to each event, query = local sentence-transformers MiniLM CPU embedding (no LLM lane) of the full question recovered from the stored Q/A fragment (1,510 of 2,130) else the 90-character logged prefix. `edge_aware_neighbors` re-implemented from `core/memory_edges.py:1058-1116`, with `created <= ts` and `flagged_at <= ts` filters.
- Why fidelity fails [V/I]: stored `importance` today is not what it was then (a fresh lived Q/A fragment now at 0.24 would need about 0.6 to give the logged seed scores). Importance at event time is not stored anywhere I could find [I]. Three regimes tried: current importance (`stage1b`), constant 0.5 (`const`), recent-age boost (`boost`).
- Distribution check [V]: const regime A0 (edges only) relational scores 31.5% >= 0.4, mean 0.351, n 267; live logged relational 39.8%, mean 0.369, n 304. Task 6.2% vs 14.8%, reflective 27.6% vs 22.3%. So the proxy distribution is roughly right even though per-event ids are not.
- Arms (pre-registered): A1 relates_to; A2 distilled_from both directions; A2b with parents of degree > 25 not expanded; A3 = relates_to + A2b; A4 duplicate_of (diagnostic only). Sensitivity S1/S2 = A1/A2b at type weight 1.0. Same activation rule (peak x w x 0.6, thresholds 0.13/0.22, origin cap 6, ceiling 15). Null: replace each added memory with a random same-origin fragment available at that event time, 200 draws.

## Results, relational mode, clean variant (n = added-memory occurrences; ev = events with an addition)

| Arm | regime | n | ev | share >= 0.4 | null share | mean cos | top-2 hub share |
|---|---|---|---|---|---|---|---|
| A0 edges only | const | 267 | 50 | 0.315 | 0.357 (p 0.995) | 0.351 | 0.225 |
| A1 relates_to tw0.6 | const | 8 | 7 | 0.250 | 0.048 | 0.247 | 0.38 |
| A2b distilled_from capped | const | 543 | 308 | 0.317 | 0.230 (p 0.005) | 0.333 | 0.04 |
| A2b | current-imp | 293 | 163 | 0.171 | 0.127 | 0.293 | 0.04 |
| A2b | boost | 591 | 281 | 0.261 | 0.205 | 0.319 | 0.04 |
| A3 rel + dist capped | const | 548 | 312 | 0.316 | 0.229 | 0.333 | 0.04 |
| S1 relates_to tw1 | const / cur / boost | 1141 / 1463 / 1488 | 375 / 599 / 544 | 0.264 / 0.227 / 0.239 | 0.060 | 0.31 / 0.30 / 0.30 | 0.02 |
| S2 dist capped tw1 | const / cur / boost | 4202 / 10346 / 7421 | 964 / 1418 / 1263 | 0.273 / 0.186 / 0.216 | 0.164 / 0.120 / 0.132 | 0.32 / 0.29 / 0.30 | 0.01 |
| A4 duplicate_of (diag) | const | 6 | 5 | 0.000 | 0.024 | 0.229 | 0.33 |

Other modes (A3, const): task 524 additions in 299 events, 32.6% (null 23.7%); reflective 561 in 321 events, 31.6% (null 23.3%). Added memories are gist / inner_thought / standing_insight (distilled_from) and study (relates_to). A0 hub concentration in replay is top-2 22.5% relational; live logged relational top-2 is 18.8% (D-0215's 63% was a different, earlier window; not re-derived here).

Bar check (relational, all must hold: n >= 30, share >= 0.40, null p < 0.01, top-2 <= 50%, events >= 1.25x A0): every arm fails the share >= 0.40 test in every regime. A2/A2b/A3 pass the reach, hub and null tests.

## PPR adjacency feasibility (memory_knowledge Improvement 2) [V, full DB snapshot; 200,715 fragments, 199,039 matrix-eligible]

| Adjacency | fragments with an edge | edges | components (>=2 nodes) | largest | deg p50/p99/max | mean 2-hop size (in-graph nodes) |
|---|---|---|---|---|---|---|
| memory_edges direct, flagged excluded (live) | 1,369 (0.68%) | 1,457 | 137 | 142 | 1 / 21 / 42 | 16 |
| memory_edges direct, flagged included | 2,723 (1.36%) | 3,737 | 47 | 2,273 | 1 / 38 / 76 | 50 |
| + hub projection (answers/part_of/dreamt_from..., groups <= 200) | 5,087 (2.5%) / 6,422 (3.2%) | 25,971 / 28,251 | 731 / 643 | 1,718 / 3,944 | 3 / 174 / 208 | 48 / 56 |
| memory_links relates_to | 4,716 (2.35%) | 10,212 | 96 | 4,369 | 4 / 15 / 29 | 20 |
| memory_links distilled_from | 28,801 (14.4%) | 26,321 | 2,520 | 1,597 (hub a76255d2, deg 1,596) | 1 / 10 / 1,596 | 144 |
| distilled_from, parent deg <= 25 | 24,090 (12.0%) | 21,636 | 2,494 | 222 | 1 / 10 / 26 | 11 |
| memory_edges direct (live) + relates_to + distilled_from | 33,301 (16.6%) | 37,940 | 2,184 | 8,306 | 1 / 12 / 1,596 | 129 |
| union of everything incl. hub projection and duplicate_of | 47,266 (23.6%) | 68,543 | 7,050 | 14,861 | 1 / 17 / 1,596 | 99 |

The edges-only graph covers under 1% of fragments (the 2,280 flagged transformed_into edges account for about half of the nodes and most of the largest component). Seed coverage in the replay (const regime): 4.1% of trail members have a direct memory_edge neighbour, 22.7% have a memory_links neighbour, so for roughly 77% of events some trail member has a link neighbour versus 27% for edges. Coverage depends strongly on the seed regime (current-importance regime: 44% of trail members have a link). distilled_from components are small and star-shaped (a gist and its children), so a 2-hop PPR over links mostly spreads within one gist's cluster; the one 1,596-degree hub must be capped or removed.

## Caveats (what this cannot show)

- Trail fidelity is poor (headline 1). Absolute reach and share numbers move across regimes (A2b share 17% to 32%); the direction (reach up, share below 0.40, above null) held in all three.
- Truth is a cosine usage proxy against the next stored thought, not a human label; "used" is not established. The proxy rewards same-origin/same-topic similarity, so it favours letters/peers over distilled memories by construction [I].
- Displacement not measured: an added link memory can push out a greedy or edge memory under the ceiling of 15; I did not score what was displaced.
- Query text is the 90-char prefix for about 29% of events (620 of 2,130) where no full question could be recovered; the query may not be what the live path embedded.
- Event-time importance, cold/chapter state and layer are today's values.
- 0 `contradicts` rows, and `co_recalled_developing` only writes since 09-25, are unchanged by this work.

## Proposals only (no code changed)

1. Do not add `memory_links` to `edge_aware_neighbors` or to the Improvement 2 adjacency on usage grounds; the data here does not support it. If wanted for reach, `relates_to` (study-only) at type weight about 1.0 is the family with the best lift over its null, still below the bar.
2. Make future shadow rows replayable: log seed ids with their seed scores and a per-seed importance in `shadow_compare` (additive, shadow-only). Needs a founder ruling before any change to `core/`.
3. Investigate why the persisted embedding cache and the DB embedding disagree for 38k fragments before trusting any recall replay against the DB.
