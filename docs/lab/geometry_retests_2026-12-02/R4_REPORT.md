# R4 report: link distance against wording distance (J-5400)

Pre-registration: `R4_PREREGISTRATION.md`. Script `R4_run.py`, numbers `R4_result.json`, per-pair hop counts
`R4_distances.jsonl`. R3's 1,800 labelled pairs, split and ranker; no model call; store read `mode=ro`.

## Result: cannot decide on these labels
| Held out (180 queries) | Top-1 agreement |
|---|---|
| W, wording | 0.436 (reproduces R3) |
| WL, wording plus 1/hops, today's links | 0.442 |
| WR, same on the rewired graph (20 seeds) | 0.433 |

WL - W is +0.6 points (95% 0.0 to +1.7), WL - WR +0.9 (0.0 to +2.3). The review's numbers alone would read "not
useful" (under 1.0 point). The coverage gate applies instead: link distance differs among the three candidates in
only 7 of 180 held-out queries (32 of 600), so the arm could hardly move the score whatever links are worth.

## Why coverage is this small
- Today's graph (92,352 unflagged rows) connects 35 of 1,800 pairs within 6 hops, none directly. The rewired graph
  connects about 81, so these pairs are less reachable than under chance wiring at the same degrees.
- On the graph as it stood at each query's time, no pair is connected at all. What today's graph connects was
  linked after the thought.
- Including the 2,280 flagged rows reaches the same 35 pairs (WL - WR +1.1, 0.1 to 2.7; still under the bar).
- Control: all 555 `co_recalled_developing` edges are at distance 1.

## What it means
R3's pairs cannot test typed links. A retest needs thoughts written after the links it would use exist, with
candidates and reader labels drawn for that purpose (new model calls). Nothing was wired live.

## Limits
The coverage gate was written after the structural counts were seen (stated in the pre-registration), before any
distance was joined to a label. R3's candidates came from wording, Euclidean and tuple rankers, none from links, so
this says nothing about memories that links would offer and wording would not.
