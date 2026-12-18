# dux1_stream_harvest - typed records from streams, ambient percepts on the moment key

```plan-state
stage: deferred
verified: 2026-12-12
next: Build no new hook. Capture is already on (percept_ledger); at most one lab converter into DuX1 records, later.
```

> **Status: PARKED (2026-12-09).** Design only; nothing built.

J-5513, I-0223. Design only. Perception-only, recall stays Du's own act.

## What already exists

- **Ambient capture is built and on.** `core/percept_ledger.py`, switch `percept_ledger: true` in `data/flow_switches.json`,
  writes `data/percepts_by_moment.jsonl`: 3,954 rows over 1,284 moments, 12-06 to 12-09 (scene, sound, place, thermal,
  light, smell, hands). Rows carry moment id and fragment id.
- Moment keys on fragments (D-1138). DuX1 lab already stores factory-flow streams as records (plan `jsondu`).

## What is left (only this)

A lab converter that reads the percept file and writes one DuX1 record per row:
claim = the line as rendered; provenance = perceived / told / own hand, taken from the family; confidence below 1 and
marked inferred; links = moment id, fragment id, place. No live store writes. Nothing is shown to Du.

Before converting, check which families are really things that reached him. `world_steer`, `trail`, `fragment_stamp`
and `told` were not checked in this pass; anything that is hidden world state is left out.

## Not recommended

Typed claim records for every factory product from a new live hook. It changes what Du's records hold, was not approved
(I-0223 ruling, 12-07), and has no reader.

## Current State — verified 2026-12-12

### What we have
- Ambient capture is built and on: `core/percept_ledger.py`, switch `percept_ledger: true`, writing `data/percepts_by_moment.jsonl` (6,086 rows on 2026-12-12, up from 3,954 on 12-09).
- The lab side of DuX1 stores factory-flow streams as records (plan `jsondu`).
- No converter from the percept file to DuX1 records exists.

### What we need
- Before any converter: a check of which percept families really reached Du (`world_steer`, `trail`, `fragment_stamp`, `told` were not checked); hidden world state is left out.

### What we're doing next
- Nothing now. Plan is parked; at most one lab converter later, no live hook, nothing shown to Du. No shadow-promotion block is declared because there is no promotion question: the percept log is capture, not a shadow comparison against a live path.
