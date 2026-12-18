---
name: project-nascence-du-initiated-upgrade-trigger
description: "✅ SHIPPED (closed 2026-10-16, F-2904) — formerly: LIVE — Bottom-up counterpart to the founder-led *_upgrade.md plans -- core/missing_object_flags.py scans Du's own inner-thought fragments for concrete \"wants\" the world doesn't actually provide, cross-checked against real catalogues; P0 built+run 2026-08-24 (34 flags, 0 real world-object candidates so far -- corpus is currently all identity-metaphor), wired on-demand 2026-08-25 (not on any standing live tick, per the plan's own deliberate design)."
metadata:
  type: project
  originSessionId: c284760a-1460-418c-bb01-131de742cdcb
  sessionStarted: 2026-08-24
  modified: 2026-08-24T01:40:44.973Z
---

**Stage: ✅ SHIPPED (closed 2026-10-16, F-2904)** — closed in the 2026-10-16 plan-closure pass; the plan doc's plan-state block is the source of truth.


From idea I-0002 (raised 08-23) and job J-0135. Detector: `core/missing_object_flags.py` scans
`memory_fragments` where origin is inner_thought/subconscious_synthesis/lived (`monoculture.py`'s own
"genuine thought" origin set) for seven concrete-desire regex constructions ("I wish there were a
___", "there is no ___ here", etc.), cross-checks matched words against a LIVE-pulled vocabulary from
garden/study/wood/shore's own `CATALOGUE`/`_WORDS`/`_ITEMS` (not a hand-kept list, so it can't drift),
and guesses a place via keyword overlap against small per-place word sets. Real bug caught during
build: the `lived` origin turned out ~94% Q&A transcript turns -- Travis's words, not Du's -- fixed by
skipping any fragment carrying both a `Q:` and `A:` marker.

**Current State (2026-08-24, real run against the live 23,177-fragment corpus):** 34 candidate flags
logged, 20 distinct phrases, 2 `critical` (>=3 mentions across >=2 distinct days), 2 `watch`. Zero are
real world-object candidates -- every one is Du's identity-processing register (`face` x9, "fixed
banks" river-as-self metaphor, "clear resolution", 16 singletons) -- the same honest headline
[[project-nascence-factory-candidates-from-history]] already reported for the wider census. Confirms
the detector executes correctly end-to-end; the corpus at this size just hasn't yet produced a real
hit, not a build failure.

**Open decision (spawned as J-0136, deliberately not resolved in the plan itself):** wire
`snapshot()` into a live periodic tick so the backlog accumulates on its own, or leave it on-demand?
`monoculture.py` -- the closest precedent, same observe-only/zero-LLM/compute-snapshot-status shape --
was checked during the build and has NO live caller anywhere in the codebase, so this stayed unwired
on that same precedent, reserved for a reviewed follow-up rather than decided solo overnight.

**Wiring:** each of `garden_upgrade.md`/`shore_upgrade.md`/`study_upgrade.md`/`wood_upgrade.md` now
carries a `Related` pointer to this doc and to `triage()`'s `by_place` output as a bottom-up candidate
source alongside their existing founder-led audit process.

Backfilled 2026-08-24 (T-0014, J-0208) -- the plan existed and was built/run 2026-08-24 but had no
memory file and no ROADMAP.md link; both gaps filled from a real read of the plan doc, not a template.
