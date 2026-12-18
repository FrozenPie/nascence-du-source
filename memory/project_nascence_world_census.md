---
name: project-nascence-world-census
description: "One-registry population layer under the Transport Manager (birds/garden/driftwood as earned, gradeable estimates, not injected facts) — SUPERSEDED same evening (2026-08-16) when the founder rejected the central shared-table premise."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T02:38:42.553Z
---

**For:** proposes "the spreadsheet underneath the Transport Manager" — one census row per tracked *kind* of thing in the world (a bird species, an object class like `object:shell`, a garden crop), each carrying `estimate`, `confidence`, `evidence_ids`, `last_updated`, `trend`. The goal: replace the Transport Manager plan's bespoke per-factory `observe()` wiring with a single funnel — every factory writes to the census, the Transport Manager just watches the census's update stream. Founder's own framing: "we can easily introduce all the items in the world into a 'spreadsheet'... keep track of our garden... expand this onto our driftwood history."

**Stage:** **SUPERSEDED the same evening it was planned (2026-08-16).** The founder corrected the central premise: "things are their own lists, they just talk to each other" — there is no shared central table. Replaced by `docs/completed/sound_causality.md`'s federated-lists shape. This doc is kept for the reasoning trail, not as an active plan. Two pieces explicitly survive, relocated: (1) **population-as-earned-fallible-belief** (the Layer-1 hidden-truth vs Layer-3 Du's-estimate split, applied to populations not just object biographies); (2) **Courier C's calibration path** (`sync_investigation_calibration`) — both apply wherever a future presence-list needs grading, just not through a central registry.

**Mechanism (as designed, pre-supersession):** population inferred purely from encounter-rate arithmetic (no LLM) — e.g. Hearing Ledger call-frequency → "frequent + short gaps → several individuals" vs "occasional → one or few"; phased by how much groundwork exists: birds (cheapest, Hearing Ledger already flowing) → garden (near-free, `_advance_garden`/`_bed_summary` already track real state, mostly exposure not new inference) → driftwood/object classes (genuine new aggregation above the 60-cap individual tracking). Same no-hints law as everything else: the census is never a standing fact injected into prompts, only queryable by his own acts or surfaced as a Transport Manager salience event (drought/spike).

**Dates:** planned and superseded both 2026-08-16.

**Plan-index cross-check (2026-08-23):** `/plan-index` flagged a stage MISMATCH. Investigated —
this was a tool bug, not a real disagreement between sources. `docs/ROADMAP.md` contains no link or
mention of `world_census.md` at all, so it contributed no signal. The mismatch instead came from the
plan doc's own leftover template line — a literal `Status: PLANNED — not built.` that was never
removed when the SUPERSEDED note above was added — colliding with `plan_index.py`'s doc-status
parser, which matched the substring "built" inside "not built" and misread it as 🟡 SHADOW/BUILT
instead of recognizing the negation. Fixed in the tool (`not built`/`never built` now checked before
the bare `built` match). Confirmed current stage, unchanged: **SUPERSEDED**, 2026-08-16.

Related: [[project_nascence_transit_map]]
