---
name: project-nascence-sound-causality
description: "✅ SHIPPED (closed 2026-10-16, F-2904) — formerly: BUILT (2026-08-29, J-0336, D-0062) — Redesigns sound as federated causal factories (each world list emits a rate its own sound-translator consumes and propagates per-place) rather than one shared table. All 3 of D-0062's open decisions ruled and built same session: active_sounds() refactored to a real propagation table, curved severity-scaling for storm-driven rates, driftwood/object lists confirmed Transport-Manager-only. Supersedes world_census.md's shared-table framing."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T02:08:21.931Z
---

**Stage: ✅ SHIPPED (closed 2026-10-16, F-2904)** — closed in the 2026-10-16 plan-closure pass; the plan doc's plan-state block is the source of truth.


**For:** corrects an earlier plan, `world_census.md`, whose "one unified spreadsheet every factory writes into" framing the founder rejected as the wrong shape. Founder, verbatim: "Things are their own lists, they just talk to each other. Sound is a factory, its inputs are things that happen." A late-evening founder refinement further sharpens the ontology: "The world is a static object on its own time schedule... As sound is only heard by Du, it is useless to keep track of a sound... The tree is down, the sound is gone" — meaning the world keeps STATE (a tree that fell stays down) but never a sound archive; every sense-crossing is a question computed at ask-time from current state, then discarded, and the only durable sound-side record is Du's own Hearing Ledger.

**Stage:** "Status: PLANNED — not built" (stated explicitly in the doc). This is working-through/design material, not implementation — the doc itself is corrected twice in-place by later founder statements (the "translator" framing, then the "factory/cargo/question-asking" framing), each superseding the prior section rather than being rewritten, which the doc flags with inline notes.

**Key mechanism:** every world thing keeps its own list (weather, tide, the cat, the garden already do this correctly); lists talk only through CAUSAL RATE FUNCTIONS, never a shared table — e.g. a storm emits "this much wind-sound, this much wave-sound, per minute" that sound's own list consumes. Sound itself is a pure TRANSLATOR factory with no cause of its own: it converts every other list's current state into an audible rate and propagates it per-place via an audibility table (already mostly encoded ad hoc in `active_sounds()`, to be made an explicit lookup table). Severity scales rate (weather's existing 0-6 ordinal index becomes the volume driver, not just a presence flag). A newly-promoted FIRST build step ("the one-pallet implication"): a single `world_manifest.py` pallet assembled once per tick should feed sound, the memory-context stamper, and the geometry census identically, replacing today's three separately hand-assembled snapshots of the same moment — parity-tested before switchover. The doc extracts a 38-sound-key inventory already registered and a "List B" gap-list of ~40 seen-but-silent things mined from render strings (Du's own acts — feeding the fire, hauling wood, the kettle, watering — are flagged as the single biggest gap category and evidence that "Du is a first-order factory too").

**Discipline stated:** no LLM anywhere (arithmetic + lookup table only); shadow/parity-first for the table refactor (behavior-neutral) before any severity-scaling change (the actual behavior change) ships separately. Three open founder decisions listed at the end (approve the propagation-table refactor; pick a severity-scaling curve; confirm driftwood/object lists stay Transport-Manager-only, not routed through sound). Supersedes `world_census.md`'s shared-table framing; leaves `transport_manager.md`'s dispatcher design unchanged and now confirmed correct under the federated-lists shape.

Related: [[project-nascence-sound-world-expansion]]
