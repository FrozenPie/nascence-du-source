---
name: project-nascence-maths-method-hints-levels-10-17-draft
description: "Maths method hints levels 10-17 (docs/completed/maths_method_hints_levels_10_17_DRAFT.md) - model-written DRAFT for founder edit, D-0583 requires Travis-authored hints, nothing live"
metadata:
  node_type: memory
  type: project
---

Plan `docs/completed/maths_method_hints_levels_10_17_DRAFT.md`, job J-4521 (from J-3356, D-0583), parent plan social_world_school.

Status: DRAFT FOR FOUNDER EDIT. Model-written method hints plus hand-checked worked examples for drill levels 10-17. D-0583 says method hints must be Travis-authored, so nothing reaches Du until the founder edits and approves. `math_drill.HINT_AUTHORED_MAX_LEVEL` stays at 9; levels above 9 still use the generic column-addition hint. J-3356 stays open until approval.

After approval: copy the text into `core/math_drill.py` `method_hint()` (one `if level == N:` per level), then raise `HINT_AUTHORED_MAX_LEVEL` to 17.
