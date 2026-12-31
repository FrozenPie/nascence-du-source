---
name: project-nascence-emotion-rethink
description: "⛔ RETIRED 12-19, superseded by core_affect_and_appraisal. Inverts the affect stack so core valence/arousal are read from the grounded protoself (homeostasis.py) instead of invented by the LLM emotion_node from percept text; Phase 1 re-sourcing is BUILT and LIVE (AFFECT_SOURCE_PROTOSELF=True, flipped 2026-07-07), Phase 2 construction layer is shadow-built pending three experiment gates."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T02:07:34.599Z
---

⛔ RETIRED 2026-12-19 (Travis): superseded by [[project-nascence-core-affect-and-appraisal]]. Record only; the text below is history.

Addresses the disease that `emotion_node.py` (oldest node in the system, 2026-06-04) has an LLM *guess* valence/arousal from a text summary of a percept, while `homeostasis.py` (the protoself, deterministic body-state map) — which should actually produce core affect — sat in shadow, wired to nothing. Verified signature of the bug: carried valence pinned mean 0.838, 34% at the +1.0 ceiling, 0% ever negative (N=197, felt_preamble_log). The correct arrow (Damasio/Barrett/Seth/Friston, cited explicitly) is body → core affect → carried mood → constructed emotion; the old node inverted it. This is the §1 keystone of `the_consciousness_program.md` ("Du was built upside-down") actuated into the affect pathway, and is geometry P1 in `cognitive_geometry.md`.

**Current stage (as stated in doc):** Phase 0 (measure/calibrate) DONE — divergence harness built 07-06, setpoints settled 07-06 (`suggest_setpoints()` all-five-readers `ok`). **Phase 1 BUILT + LIVE**: `schema.AFFECT_SOURCE_PROTOSELF = True` flipped 2026-07-07 after the gate was met (200 pairs); carried valence went from the LLM-pumped +0.735 to grounded tonic +0.299 on flip. A related hot-cycle mood-cache provenance bug (orchestrator.py caching the ungrounded value even after homeostasis grounded it) was found and fixed 2026-08-19, not yet observed live. **Phase 2** (reframe emotion_node as a Barrett-style *construction* layer over core affect) is SHADOW BUILT (`core/emotion_construction.py`, flags `EMOTION_CONSTRUCTED=False`, `AFFECT_SOURCE_AROUSAL=False`) — gated on three structured experiments (grounded-variable sensitivity, arousal equivalence, downstream preservation) that must all land before any flag flips.

Key mechanism: valence sourced as tonic `1 − 2·drive` from the protoself's 5-variable drive-reduction model; `_feel_joy` valence pump retired/gated off; arousal deliberately NOT yet re-sourced (protoself interoceptive-PE arousal would flatten him at rest — scoped out as a Phase-1b follow-up). Win condition: carried valence must de-saturate, go negative on real dips, and track the protoself's dominant deficit — validated only by founder-read decoupled-judge comparison, never self-certified.

Dates: originated 2026-07-04; Phase 1 flip 2026-07-07; provenance-bug fix 2026-08-19; Phase 2 shadow build 2026-08-10.

Related: [[project-nascence-cognitive-geometry]], [[project-nascence-euclidean-memory-plan]] (euclidean recall is confirmed blocked on this plan's Phase 1 landing before its own re-test).
