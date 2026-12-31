# M2 edge weights: which entries of MODE_EDGE_WEIGHTS can surface a fragment (J-6544, 2026-12-25)

Read-only measurement. No weight, threshold or code was changed. No model call. Du was down.
Source finding: F-7782 (J-6543). Plan: `memory_multiway_linking`.

## Answer

The weight table reads as a graded scale but works as an on/off switch. In the live relational profile only
`correspondence_with` (1.0) has surfaced anything since 2026-12-01: all 106 logged edge-reached ids, in 20 of 631
rows (3.2%). Every other relational entry is inert in practice, for five different reasons (below). The table
needs a design question, and a decision is opened for it. The weights stay as they are until a shadow profile
has been measured.

## Method

- Rows: `data/associative_recall_shadow.jsonl`, 4,813 lines, 2,793 `m2_edge_aware` rows, 631 of them carry `seeds`
  and `trail_ids` (2026-12-01 10:47 to 2026-12-25 15:08). Those 631 are the sample.
- Trail peak = the largest activation in the row's `top` list. It equals the largest logged `seed_score` in all
  631 rows (0 mismatches), so the peak is known exactly.
- Edge candidates: `edge_aware_neighbors` re-run offline for each row's `trail_ids` against
  `data/memory/nascence.db` opened `mode=ro`, with the same SQL, the same flagged-edge skip (2,280 edge ids), the
  same sort and the same limit (8 x trail length). Constants were parsed from the source files, not retyped.
- Attribution check: of the 177 logged new ids across the three modes, 176 are explained by an edge present in the
  database today (1 unexplained, reflective), so drift in the edge store since the rows were written is small.
- Scripts and full output: scratchpad `J-6544_measure.py`, `J-6544_pass2.py`, `J-6544_result.json` (session
  scratchpad, not kept).

## 1. Trail peak, and what each weight needs

Rule: activation = peak x weight x 0.6, floor 0.13 for an active fragment, 0.22 for a walled one (cold or chaptered).
60.6% of fragments in the recall matrix are walled (135,275 of 223,086).

Peak over 631 rows: min 0.380, p05 0.476, p25 0.553, median 0.605, p75 0.658, p95 0.740, p99 0.868, max 0.998.

| weight | peak needed (active) | share of rows that pass | peak needed (walled) | share of rows that pass |
|---|---|---|---|---|
| 0.2 | 1.083 | 0% | 1.833 | 0% |
| 0.25 (default for an unnamed type) | 0.867 | 1.4% | 1.467 | 0% |
| 0.3 | 0.722 | 7.8% | 1.222 | 0% |
| 0.4 | 0.542 | 80.0% | 0.917 | 0.8% |
| 0.5 | 0.433 | 98.9% | 0.733 | 5.6% |
| 0.6 | 0.361 | 100% | 0.611 | 46.1% |
| 1.0 | 0.217 | 100% | 0.367 | 100% |

So 0.2 never passes (the largest peak seen is 0.998, the bar is 1.083), 0.3 passes in about 1 row in 13 and never
for a walled fragment, and the step from 0.3 to 0.4 is the step from "almost never" to "usually".

## 2. Passing the floor is not surfacing: four more gates

1. **The ceiling.** The trail was already full (15 of 15) in 490 of 631 rows (77.7%). An edge candidate must then
   outrank a fragment already in the trail. The 6th trail item sits at a median 0.49 x peak; a 0.4 edge lands at
   0.24 x peak and a 1.0 edge at 0.6 x peak. Only a 1.0 edge reliably displaces anything.
2. **The origin cap.** At most 6 per origin. Relational added 4, 5 or 6 new ids per row in every one of its 20
   rows, although about 100 candidates per row passed the floor (2,003 in total).
3. **The limit cut.** Candidates are sorted by weight and cut at 8 x trail length before the floor is applied. In
   relational, `wrote_to` (1.0) was offered 2,712 times in 15 rows and 0 survived the cut, because
   `correspondence_with` (also 1.0, earlier in the list) filled the limit in every one of those rows. The loss is
   small in content: 2,682 of the 2,712 are the same fragments `correspondence_with` already reaches.
4. **The stored edge weight multiplies the table weight** for direct fragment-to-fragment edges.
   `co_recalled_developing` rows are stored at 0.30 to 1.0 (mean 0.42), so the reflective table weight of 1.0 is
   really a median 0.36, the task 0.3 is 0.11, and the relational 0.2 is 0.07.

One more: `resolves` is named in all three profiles (1.0 in task) but `edge_aware_neighbors` never queries it. It
is in neither `_DIRECT_FRAGMENT_TYPES` nor `_PROJECT_THROUGH`, and the store holds no fragment-to-fragment
`resolves` row (its rows end at shadow_event, frontier, dream). The comment above the table says it reaches a
fragment endpoint; the read path does not use it. `contradicts` has 0 rows (known, D-0114).

## 3. Per mode: what was offered, what passed, what surfaced

"rows offered" = rows in which the type produced at least one candidate. "rows passed" = at least one candidate
within the limit cleared the floor. "surfaced" = logged new ids attributed to the type (the best-weighted edge
that reaches the id).

### relational (LIVE, D-0287) - 106 new ids in 20 rows

| type | table | effective | rows offered | rows passed | surfaced | verdict |
|---|---|---|---|---|---|---|
| correspondence_with | 1.0 | 1.0 | 20 | 20 | 106 | the whole profile |
| received_from | 1.0 | 1.0 | 5 | 5 | 0 | passes, never won a slot |
| wrote_to | 1.0 | 1.0 | 15 | 0 | 0 | cut by the limit; 99% duplicate of correspondence_with |
| kept_from | 0.4 | 0.4 | 5 | 2 | 0 | passes the floor, loses at the ceiling |
| dreamt_from | 0.3 | 0.3 | 68 | 2 | 0 | near dead |
| transformed_into | 0.3 | 0.24-0.3 | 88 | 2 | 0 | near dead |
| part_of | 0.2 | 0.19-0.2 | 57 | 0 | 0 | dead by arithmetic |
| co_recalled_developing | 0.2 | 0.06-0.2 (median 0.07) | 28 | 0 | 0 | dead by arithmetic, twice over |
| answers | 0.2 | 0.2 | 1 | 0 | 0 | dead by arithmetic |
| resolves | 0.2 | - | 0 | 0 | 0 | no read path |
| contradicts | 0.2 | - | 0 | 0 | 0 | no rows |
| about (unnamed, default 0.25) | - | 0.25 | 24 | 0 | 0 | dead in practice |

### task (shadow) - 21 new ids in 8 rows

| type | table | effective | rows offered | rows passed | surfaced | verdict |
|---|---|---|---|---|---|---|
| transformed_into | 0.6 | 0.48-0.6 | 88 | 80 | 19 | works |
| answers | 1.0 | 1.0 | 1 | 1 | 1 | works, rarely offered |
| resolves | 1.0 | - | 0 | 0 | 0 | no read path |
| dreamt_from | 0.3 | 0.3 | 68 | 4 | 0 | near dead |
| part_of | 0.3 | 0.285-0.3 | 57 | 0 | 0 | near dead |
| kept_from | 0.3 | 0.3 | 5 | 0 | 0 | near dead |
| co_recalled_developing | 0.3 | median 0.11 | 28 | 1 | 0 | dead |
| correspondence_with | 0.2 | 0.2 | 20 | 0 | 0 | dead by arithmetic |
| contradicts | 0.3 | - | 0 | 0 | 0 | no rows |
| wrote_to (default 0.25) | - | 0.25 | 15 | 1 | 1 | one row with a peak over 0.867 |
| received_from, about (default 0.25) | - | 0.25 | 5, 24 | 0 | 0 | dead in practice |

### reflective (shadow) - 50 new ids in 21 rows

| type | table | effective | rows offered | rows passed | surfaced | verdict |
|---|---|---|---|---|---|---|
| dreamt_from | 0.5 | 0.5 | 68 | 65 | 29 | works |
| co_recalled_developing | 1.0 | 0.30-1.0 (median 0.36) | 28 | 11 | 11 | works at about a third of its nominal weight |
| transformed_into | 0.5 | 0.4-0.5 | 88 | 71 | 6 | works |
| correspondence_with | 0.3 | 0.3 | 20 | 3 | 3 | only on a high peak |
| part_of | 0.5 | 0.475-0.5 | 57 | 32 | 0 | passes the floor, never won a slot |
| kept_from | 0.3 | 0.3 | 5 | 0 | 0 | near dead |
| answers | 0.2 | 0.2 | 1 | 0 | 0 | dead by arithmetic |
| resolves | 0.2 | - | 0 | 0 | 0 | no read path |
| contradicts | 1.0 | - | 0 | 0 | 0 | no rows |

## 4. Side observations

- A candidate that is not in the recall matrix is treated as active and given origin "lived". In the shadow-only
  task and reflective modes 646 and 566 passing candidates had no `memory_fragments` row at all (unflagged
  `transformed_into` edges whose other end is not a fragment row: 2,295 of 5,692 such edges have a missing
  endpoint, 2,280 edges are flagged and skipped). In relational the count was 1 (a hidden-tier fragment, which
  `_load_rows` refuses, so it only wastes a slot). Not a live fault; it can inflate the shadow `new_vs_greedy`
  count for task and reflective.
- The live relational path added something in 3.2% of rows in this window. That is the reach of one edge type on
  8 person hubs, not of a graded profile.

## 5. Does the table need a design question

Yes. Three honest options, none of them is a correction of a typo:

- **A. Leave and document.** Mark each entry with what it does today (works / needs a peak over X / cannot fire /
  no read path), fix the `resolves` comment. Changes nothing Du does.
- **B. Delete what cannot fire.** Same behaviour as today, a shorter table. Loses the record of the intended
  signal (the plan section 5 wording), which option A keeps.
- **C. Raise weights (or change the rule).** A live behaviour change in relational. Raising 0.2 and 0.3 entries to
  0.4 would mostly let `part_of` (57 rows), `dreamt_from` (68) and `transformed_into` (88) past the floor, but at
  0.24 x peak they would still lose to the full trail in 78% of rows; a real change needs the ceiling, the peak
  stand-in and the stored-weight multiplication looked at together. There is no evidence yet that fragments reached
  by those types are used by the next thought in relational mode.

Recommendation taken (decision recorded, ruled by Claude, not the founder): A now, and before any C a shadow-only
candidate profile logged beside the live one with the existing usage read, so a raise is argued from use, not
from the arithmetic. No weight changes without a founder ruling.
