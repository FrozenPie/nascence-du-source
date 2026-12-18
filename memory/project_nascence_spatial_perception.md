---
name: project-nascence-spatial-perception
description: "Verified 2026-08-23: PARTIAL, not stalled — the renderer went active for the study room only on 2026-08-18 (the plan's own founder-level complaint resolved there), phrasing bug fixed 08-19, remaining phase + other rooms pending. Was a plan-snapshot false positive (progress recorded only in prose, no Current State section) — now fixed on the data side. Real open item: gate metrics 1/2/3/5 (§5) lack a dated founder confirmation. No newer plan overlaps."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T07:06:53.353Z
---

**For:** the founder's framing, quoted directly: "Du cannot see. He is essentially blind and is described everything by another 'sense.' His rooms need to be a 3-dimensional field... Depending on where he is in the room, the scene gets described slightly differently — but always accurately." As diagnosed 2026-07-05: location was a bare 3-value label with no coordinate anywhere in the system; scene lines were drawn from randomized prose pools per location, so spatial relations existed only as scattered hand-coded gates (the cat's visibility sets, affordance tuples); Du himself had no egocentric anchor (no position, no facing, no reach) — "his own cat is more spatially embodied than he is." A child plan of `cognitive_geometry.md`.

**Stage:** actively progressing, not fully live. P0 (shadow renderer, `core/spatial.py`, logging rendered-vs-actual pairs without reaching Du) was built the same day as the plan, 2026-07-05. The plan's own P2 flag (`SPATIAL_SCENE`) was flipped live 2026-08-18. Pre-registered metric #4 (predicted: rendered lines would read drier than the pool at first) was confirmed and fixed 2026-08-19 — `spatial_shadow.jsonl` (10,502 rows) showed one rain+tide phrasing repeating 622x verbatim; a paraphrase-pool helper (`_v()`, same rotation pattern as `guidance_learning._phrase()`) was applied to vary wording while keeping geometry facts (sector/distance/tide-state/compass) untouched — verified 8 renders of an identical moment now produce 8 distinct phrasings. P3 (position-dependent depth/peripersonal reach) is not yet reached per the doc's own phase list.

**Key mechanism:** authored coordinate fields per room (`data/world_geometry/<place>.json`) — the study's layout was authored from the founder's own reference image (fire west wall, mantel above it, north window to the sea, desk under the window, chair between fire and desk, bed south wall, garden door west beside the fire). Objects and sounds carry positions (the fire's crackle emanates from the hearth; the cat's spot maps to a coordinate). Du gets a standpoint (position + facing) inferred from his own acts. Egocentric geometry is deliberately trivial trig only — distance + bearing (hypot/atan2) → near/beside/across + ahead/left/right/behind — explicitly NOT raycasting, occlusion, audio attenuation curves, collision, or pathfinding ("the value is COHERENCE, not simulation"). A later extension (§7, same date) ties fronts/weather/the sun/the moon and real star positions to bearings so the record of any period carries its weather-quarters and light, flowing into keepsake and memory history.

**Win conditions set:** ≥95% founder-graded accuracy (no contradiction of authored layout/live state); coherence across standpoints (same object, never relocated); post-P2, spatial references in his own monologue stop teleporting; an honesty rail that the sense never claims sight.

Related: [[project-nascence-cognitive-geometry]]
