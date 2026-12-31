# J-5710: DuX1 Phase 0b leftovers, spec and results (2026-12-08, Claude)

Lab only (D-0981). Nothing in Du reads any of it.

## 1. Size-based routing: specified, not built

What exists: the `stats` projection and `door.stats` (rows, distinct values, ranges, counts per scene, per volume)
and a catalogue row per projection saying what it answers without opening records (amendments 5d item 7). What was
never built is a choice made from those sizes.

Spec: a catalogue question may list more than one route to the same answer. The door picks the route whose
estimated rows, read from `stats`, are fewest. The estimate never changes the answer: a test runs every listed
route and requires equal id sets. For `chain`, only consecutive narrowing restrictions may be reordered (the
commute rule), never walks.

Not built because no question has two routes today (the column file answers no door question) and the Phase 0
latency run had 0 of 24 cells over the 250 ms budget, at 20,400 records. Build it when a named question gets a
second route, or one exceeds the budget on a full-size volume.

## 2. Full memory DB conversion: the run already has a script

`scripts/dux1/j5209_full.py DB_COPY OUT RESULT` converts every fragment, edge, link, dream_log row, part_of record
and the carriers, validates and converts back (built on `j5199_full.py`, which ran on 200,715 fragments).
A new full run adds: the tuple log, then `phase0b_batch2.join_records` over all fragment_context rows, with the
same validate and round-trip checks. Inputs are a copy of the database (with -wal and -shm) and Du stopped.
Output goes to a scratch or lab folder, never `data/`.

## 3. Overlap check: built and run

Third record: `data/world_manifest_log.jsonl`. It is a separate row on a separate clock (sensorium tick, about
every 5 minutes), not a separate sensor: it reads place through the census's own reader. It tests that a joined
row is right in time. It cannot test that the place itself is right, and no record on disk can.

`scripts/dux1/place_overlap.py` compares only where the samples before and after are within 600 s, agree and are
not in transit. Fragments from 11-30 (`J-5710_data/place_overlap.json`):

| set | joined pairs | compared | agree | agree with places shuffled |
|---|---|---|---|---|
| all | 6,153 | 5,729 | 5,729 | 3,400 |
| ambiguous only | 906 | 807 | 807 | 807 |

The ambiguous row says nothing: its shuffle also agrees every time, so those rows are all in one place.
424 pairs were skipped; fragments from just after a move are among them, which is where a wrong join would differ.

## 4. Exact join key: built

J-5556 (merged e5a28fdb) saves `census_ts`; the column does not exist in the live database yet, so it starts at
the next restart. `join_records` now uses it where present (method `census_ts`, `head_match` flag) and keeps the
composite rule for rows without it.
