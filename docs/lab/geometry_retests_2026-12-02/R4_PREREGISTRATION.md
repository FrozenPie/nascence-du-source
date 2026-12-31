# Pre-registration: geometry retest R4, link distance against wording distance (J-5400), 2026-12-13

Written before any link distance was joined to any reader label. Source of the question and bar:
`docs/reviews/old_geometry_revisit_2026-12-02.md` lines 165-167. Labels, split, ranker and statistic are R3's
(`R3_PREREGISTRATION.md`, `R3_labelled_pairs.jsonl`); no model is called.

**Seen before writing this (structure only, no labels).** Flag counts, node kinds and hub degrees of the link graph,
and how many of the 1,800 R3 pairs are connected within 6 hops: 35 on today's graph, 0 on the graph as it stood at
query time (also 0 with 60 s grace). Candidates of a query differ in link distance in 32 of 600 queries, 7 of the
180 held out.

## Graph
`memory_links` (all types) and `memory_edges` (all types, rows listed in `memory_edge_flags` left out), undirected,
every node kind, store opened `mode=ro`. **Primary graph: all links as they stand today**, because the as-of graph
reaches no pair. Today's graph includes links made after the query, so a pass on it would not show that recall
could have used them. Sensitivity: the same with flagged rows included, and the as-of graph.

## Feature and arms
`link` = 1/d for hop distance d from the query fragment to the candidate, d at most 6, else 0.
- W: semantic_sim.
- WL: semantic_sim + link.
- WR: as WL on a rewired graph: the second endpoints of all edges permuted (every node keeps its degree),
  20 rewirings, seeds 0-19; value per judgment is the mean over seeds.
Conditional logit, L2 1.0, features standardised on train pairs, fit on the first 420 queries (gemma4 and phi4
best picks), scored on the last 180. Paired bootstrap over held-out queries, 2,000 resamples, seed 42.

## Bar
Review: **useful** if WL beats W and WR by 2.0 points or more each (and, as in R3, both intervals clear of zero);
**not useful** if WL is under 1.0 point above W or above WR; else inconclusive.
Coverage gate, added here and written after seeing the counts above: if link values differ among the three
candidates in under 10% of held-out queries (18 of 180), a numeric "not useful" is recorded as **cannot decide on
these labels**, not as evidence against typed links.

## Control
W must reproduce R3's held-out 0.436, and every `co_recalled_developing` edge's endpoints must be at distance 1.
