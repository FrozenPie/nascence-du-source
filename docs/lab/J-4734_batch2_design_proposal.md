# J-4734: design proposal for DuX1 Phase 0b batch 2 (draft, 2026-12-07)

Read-only draft under the FQ-2 ruling. Nothing is adopted or built, and the jsondu plan doc is not edited
(another window holds it). Du was up: sqlite mode=ro, jsonl reads. Lab only (D-0981).
Probes: `docs/lab/J-4734_data/J-4734_join_probe.py`, `J-4734_axes_probe.py`.
Figures are from live files at the time of the run, so counts will grow.

## 1. Fragment-to-tuple join key

F-5736 says the stores share no key. There is no id, but a composite key exists today:

- `world_context` / `fragment_context`: `fragment_id`, `tuple_ts` (the fragment's write time), `source`.
- `geometry_tuples.jsonl` rows written by that same `store_fragment` call: `stamp: true`, `source` = origin,
  `thought` = `content[:70]`, `ts` = census time.

**Rule:** same origin, `thought == content[:70]`, `stamp` true, nearest `ts` within 5 s of `tuple_ts`.

Measured:

| window (from) | fragments | joined | more than one candidate | no match |
|---|---|---|---|---|
| 11-07 | 32,552 | 19,291 | 1,843 | 13,261 (10,871 of them: a near row of the same source without the stamp flag) |
| 11-30 | 3,602 | 3,597 | 576 | 5 |

- Gap to the chosen row since 11-30: median 0.13 s, p99 1.11 s, max 4.98 s.
- Truth place on `world_context` equals the joined tuple's place in 3,597 of 3,597; with tuples shuffled, 1,993.
  Place is skewed, so this shows the join is not wrong about place, not that every row is the exact one.
- 124 tuple rows are claimed by more than one fragment (the debounce hands back the last row).

**Proposal:** the converter writes a relation fragment -> tuple with `method = "head70+origin+5s"` and the
candidate count; several candidates give the nearest one, marked ambiguous. Do not apply it to rows before the
stamp flag. For an exact key later, have `store_fragment` save the census row's own `ts` as a new column
(additive, restart-gated; separate job).

**Overlap check on top:** compare place across `world_context`, the joined tuple and the episode bracket.
The first two are copies of one snapshot, so they test the join only. The bracket comparison is the real
check. I did not inspect what the bracket records carry. `fragment_context.place` is the experienced layer and
may differ from truth by design; it must not be counted as a mismatch.

## 2. Object sections (D-0937)

World file: 729 objects, each with `object_id, name, location, object_class, causal_state, physical_state,
causal_history, observations, inferences`. Compared with the 10-18 saved file (538 objects in both):
`name` changed on 17, `location` on 3, `physical_state.fill` on 17 of 73, `vigour` on 10 of 43,
`height_cm` on 1 of 43, `object_class` on none, and the listed `causal_state` keys on none. Two snapshots miss
changes that reverted, and the fields compared were the 30 most common.

| section | members | revision behaviour | Du-side |
|---|---|---|---|
| identity | `object_id`, `object_class` | fixed | stays hidden while D-0937 has no live reader |
| semi-fixed | `causal_state.*`, material-like `physical_state` (density, wood_type) and any key not yet seen to change | new revision only on change, with the cause | hidden (world truth) |
| dynamic | `location`, `physical_state` fill, vigour, height_cm, moisture, wear | append a revision per change | hidden |
| perceived identity | the name or description as Du met it, `observations`, `inferences` | append only, history kept | the only candidate for a later Du-readable part; lab-only now |

Cat in the census trail since 11-30 (4,838 rows): location, activity and mood change often (213, 218 and 181
changes), bond 10, phase 0. Same split: phase and bond
semi-fixed, the others dynamic.

The assignment lives in one schema record per `object_class`, so moving a key is a schema revision, not a
reconversion. `name` is world-file truth that does change (17 cases), so it belongs in dynamic unless it is
what Du called it, in which case it is perceived identity. I did not check which writer renames objects.

## 3. Commute rule for the two-order chain test

`door.chain` steps do not narrow. A step with `$prev` walks outward from the previous ids; a step without it
ignores them. So no current pair of steps can be expected to give the same answer in both orders.

**Rule:** only two restrictions of one record set commute (place, time window, word, record type). Two walks
(`evidence_for`, `related`) do not, and the test must not assert it.

**Test:** add a lab-only narrowing step (keep the previous ids that also satisfy this question, computed over
the whole match set, not a limited page). For pairs drawn from `tuples_at(place)`, `around(t, radius)` and
`find_word`: A then narrow B equals B then narrow A as id sets, and both equal the hand intersection. Skip and
report any pair where a side is truncated. Include one negative control: a two-walk pair that differs.
`find_word` does not cover tuple thoughts today, so word pairs wait for the word-indexing item.

## Not covered

Size-based routing, word-indexing of tuple thoughts and the full memory DB conversion still have no spec.

## Adoption (2026-12-08, D-1322, Claude)

Adopted and built in the lab (commit c91c9952, scripts/dux1/phase0b_batch2.py). Differences from the draft: the
narrowing step is in door.chain; tuple thought words are now indexed by find_word; the bracket overlap check was
not built because episode brackets carry no place.
