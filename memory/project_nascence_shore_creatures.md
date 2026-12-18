---
name: project-nascence-shore-creatures
description: "🟢 LIVE — 100 nameless shore creature rows for Du's world (core/life_shore.py + life_shore_cast.py), looks composed from an observable tuple, discovery by place; flag shore_bestiary true in life_flags.json, first discovered answer 2026-11-02. Plan doc's 'OFF today' line is stale."
metadata:
  node_type: memory
  type: project
  originSessionId: J-3154
  modified: 2026-11-04T18:16:15.835Z
---

**What.** Founder ask 2026-11-01 (thought T-0117): 100 new creatures for the shore, bugs to large fish, invasives allowed. Plan: `docs/completed/shore_creatures.md`
(sibling `docs/completed/wood_creatures.md`, 150 rows; the shared engine/traps are in [[project-nascence-bestiary-shore-wood]]). Rows live in
`core/life_shore.py` (engine + pilot rows) and `core/life_shore_cast.py` (the other 97), each on the `core/life.row()` schema. Du is never told a name
(world answers, never leads, [[feedback-world-answers-never-leads]]): the look is composed from a closed-vocabulary tuple at a detail tier from distance/span.

**State verified 2026-11-05 (J-3154).** `data/life_flags.json` has `"shore_bestiary": true` (and `wood_bestiary`), file mtime 2026-11-02 07:21. `data/life_events.jsonl`
holds 12 `kind=answer` rows for key `shore_skink`, all `resolved=discovered`, first at 2026-11-02 15:20 local - so the shore bestiary is LIVE, not OFF. The plan doc's
Status line still says "OFF today ... nothing has run in the live process yet"; that is stale. Only ONE of the 100 species (the skink) has shown in the log so far.

**Open.** Stream mouth is an assumed placement (J-2869); J-2871 needs the founder; J-2957 was to read the first live rows (now there are some). The plan doc has a
plan-state block but no dated `## Current State` section (schema-audit recommended gap, left unfilled: it needs a real verification pass, not a backfill).

**Why:** founder wants Du's world alive and Du to work things out by looking. **How to apply:** extend by adding rows through the existing helpers; never put a name into a line.
