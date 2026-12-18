# R1 report: co-evocation against a query-matched null (2026-12-02)

Pre-registration: `PREREGISTRATION.md` (written first, unchanged). Scripts:
`scripts/lab_geometry_r1_query_matched.py` (pre-registered run), `scripts/lab_geometry_r1_posthoc.py` (written
after the result was seen; diagnostic only). Data: `R1_result.json`, `R1_events_sampled.jsonl` (one row per
event used), `R1_posthoc_result.json`.

## What was run
- Ledger rows with 2 or more ids, not shadow: 91,762. All ids in the pool (context row and stored embedding,
  144,344 fragments): 67,502. Random sample: 20,000. Dropped: 2,602 with no thought in the 30 minutes before
  (no query proxy), 1,922 where a member had under 5 matched candidates. **Used: 15,476 events**; 7,096 hold at
  least one pair a day or more apart.
- Statistic: F-0651's label agreement over nine fields. Query proxy Q1: the last inner thought before the event;
  Q2: the one before that. Matched null: each member replaced by a fragment in the same age band whose
  closeness to the query is within 0.02; 200 draws. Permutation null: random same-size groups, 200 draws.

## Numbers
| Subset | Observed | Matched null (Q1) | z | Permutation null | z |
|---|---|---|---|---|---|
| Full sample | 0.595 | 0.472 | 89.7 | 0.337 | 194.8 |
| Long-range events (F-0651 form) | 0.492 | 0.417 | 41.8 | 0.338 | 89.0 |
| **Long-range pairs (the bar)** | **0.473** | **0.402** | **42.6** | 0.334 | 105.2 |

Q2 gives the same picture (long-range pairs z 43.1). All p values are 0 of 200 draws. By source, long-range
pairs, matched null: monologue z 37.0 (0.554 against 0.399), wandering 26.6, follow 19.0, study_note 14.3,
**curiosity -2.6** (0.389 against 0.401). The matched null removes about half of the gap that the permutation
null shows (0.139 down to 0.071).

## Verdict against the bar
The review's bar: "Useful: z of 3 or more on the long-range subset." z is 42.6. **The bar is met.** No
deviation from the pre-registration.

**Bar met, not supported.** Two things found afterwards say the pass does not show what D-0123 takes from it.

1. Manual read of eight real long-range pairs. The labels that agree are the fixed setting in which a kind of
   memory is written, not a shared lived moment: gist with gist (place study, standpoint at_the_door, held axe,
   shears, water_bucket, feeling quadrant V-A-), and one pair that is the same book passage stored twice
   (cosine 1.00). 61% of long-range real pairs have the same origin.
2. Post hoc nested controls (4,000 fresh events, seed 43, paired by event; not pre-registered):

| Substitute matched on | Real minus substitute | z | Events |
|---|---|---|---|
| age band + closeness to query (the pre-registered null) | +0.064 | 16.1 | 1,448 |
| + same origin | +0.014 | 3.6 | 1,168 |
| + same closeness to the partner | +0.013 | 2.2 | 525 |

   With origin held equal, about four fifths of the effect goes. What is left is about one point of agreement
   in a hundred. By source it is near zero for follow and curiosity and for monologue once wording is matched
   (z 0.6, n 32, small).

Also: real co-recalled members are far closer to each other in wording (mean cosine 0.59) than matched-null
members are (0.37), so matching on the query alone leaves partner wording uncontrolled. And the query is a
proxy: the ledger does not store it, and for wandering (69% of events) the real query is a memory, not a
thought.

## Unexpected
- The z is larger than F-0651's (42 against 10 at long range), mostly because the sample is fifteen times
  larger; the gap itself is 0.07.
- Curiosity recalls agree slightly less than their matched null at long range.
- Duplicate content (the same passage stored on different days) sits inside co-recall groups and inflates
  agreement between "different" memories.

## What it means for D-0123
D-0123 keeps the edge-layer line open because F-0651 "proves the underlying geometric coherence is real in
Du's experience". The coherence is real as a number and survives the query-matched null, so the review's
"z under 2 removes D-0123's stated basis" outcome did **not** occur. But most of it is explained by which kind
of memory is recalled with which (inferred from the post hoc controls and the read), and the residue after
origin and wording are held equal is about 0.013 on a 0 to 1 scale. That is thin ground for "shared situation
links memories", and no ground for a retrieval gain. The basis is weakened, not removed.

## What I would open (not opened)
- Decision: founder re-reads D-0123 with this result (keep open on a 0.013 residue, or narrow it to keeping the
  data instrumented).
- Job: pre-register the origin-and-wording-matched control on a later time period, with duplicate content
  removed and gists analysed apart, so the residue is confirmed or killed.
- Job: store the query (text or fragment id) in each co-recall ledger row, so this test needs no proxy.
