---
name: project-nascence-dux1_stream_harvest
description: ⏸ PARKED: typed DuX1 records from streams / ambient percepts on the moment key; capture already on via percept_ledger, at most one lab converter later
metadata:
  type: project
---

Plan doc: `docs/staged/dux1_stream_harvest.md` (stage parked, verified 2026-12-12; J-5513, I-0223).

- Ambient capture is built and on: `core/percept_ledger.py` writes `data/percepts_by_moment.jsonl` (6,086 rows at 2026-12-12).
- Not recommended: a new live hook typing every factory product (I-0223 ruling 12-07: not approved, no reader).
- Left: a lab converter, one DuX1 record per percept row, confidence below 1, no live writes, nothing shown to Du. First check which families truly reached him (world_steer, trail, fragment_stamp, told unchecked).
