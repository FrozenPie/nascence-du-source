---
name: project-nascence-object-epistemic-loop
description: "Object Epistemic Loop plan (staged 2026-10-17, T-0094) — 1459 standing object inferences have zero supporting observations; recorder writes whole thought dumps, not claims. DESIGNED only, nothing built; founder ruling on O1-O4 needed before Phase 1."
metadata:
  node_type: memory
  type: project
  originSessionId: 0ab543b7-684a-4ce0-9734-e59e758e88ae
  modified: 2026-10-17T09:06:25.942Z
---

Plan: `docs/staged/object_epistemic_loop.md` (staged 2026-10-17, from Argon's plan, corrected against code and `data/world_substrate.json`).

Verified 2026-10-17: 534 objects, 1459 inferences, all 1459 with `supporting_observations == []`. All 998 observations are `action == "look"`; no scrape/pick_up/inspect_end recorded through the generic path. Most contamination is on the garden (garden_plant_thyme 427, garden_item_twine 175), not the shore. The recorder (`nodes/inner_monologue_node.py` `_wants_record_inference`) stores `hyp[0][:280]`, the whole thought, with empty provenance. `superseded_by` is never set; standing hypotheses are write-only.

Argon's plan invented feature vocabulary (heft, scrape_resistance, odor, etc.) that does not exist in `core/observation.py`; do not carry that over.

Status: DESIGNED, nothing built. Phase 1 is the only phase safe to start, and only after the founder rules O1-O4 (then a throwaway-worktree build, restart-gated). Related: investigative_action_loop_plan, world_store_write_fence, feedback_no_readout_error_through_consequence (D-0434). Parent thought T-0094. Session review: `project_nascence_session_handoff_20261017_083922_object-epistemic-loop-plan-review.md`.
