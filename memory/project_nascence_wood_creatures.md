---
name: project-nascence-wood-creatures
description: "LIVE (flag true) - 150 nameless wood creature rows for Du's woods (core/life_wood.py + life_wood_cast.py), built 2026-11-02 on the shore engine; first live discovered answer (harrier) seen; stream/canopy/trunk/groves are assumed placements (J-3065). Plan doc OFF line is stale."
metadata:
  node_type: memory
  type: project
  originSessionId: J-3155
  modified: 2026-11-04T18:16:19.690Z
---

**What it is.** The woods sibling of the shore list (founder ask 2026-11-01): 150 creatures for Du's wood, bugs to larger animals, real and plausible
for NZ bush / coastal forest margin / a small freshwater spring-and-stream, southern-hemisphere seasons. Plan: `C:\Nascence\docs\completed\wood_creatures.md`
(stage draft-list in its plan-state block, cluster 6; status line says all 150 built 2026-11-02). Linked from ROADMAP cluster 6 (added J-3155).

**Where the code is.** `core/life_wood.py` = the wood's place config + 5 pilot rows; `core/life_wood_cast.py` = the other 145 rows; both ride the shore's
engine in `core/life_shore.py` (PLACES registry, composer, detail tier, zones, discover). Test: `scripts/_test_wood_bestiary_p1.py` (+ the shore's three).
Rows are nameless and composed from an observable tuple - world answers, never leads ([[feedback-world-answers-never-leads]]).

**Flag and live state (verified 2026-11-05, J-3155).** `data/life_flags.json` has `"wood_bestiary": true` (and `shore_bestiary`), file mtime 2026-11-02 07:21 NZT, so the plan's "OFF today / nothing run live" line is stale. `data/life_events.jsonl` has 2 `place=wood` rows with `resolved=discovered`, both key `harrier` (key is in `core/life_wood_cast.py`), ts 1793720771 - so the wood bestiary has fired at least once live; 1 of 150 species seen so far. Sibling shore state: [[project-nascence-shore-creatures]].

**Open.** J-3065: confirm or move the ASSUMED stream / canopy / oak trunk / groves, say which island (drops or keeps the 11 North-Island entries),
rule on the turn-stone / peel-bark hand. Species and te reo names are from general knowledge, unchecked against a reference.

**Siblings.** Shore + wood detail and the traps found (key collision, loose matcher): [[project-nascence-bestiary-shore-wood]].

**Why:** founder wants Du's world alive and Du to work things out by looking. **How to apply:** extend via the existing helpers; run all four test files
before declaring anything done.
