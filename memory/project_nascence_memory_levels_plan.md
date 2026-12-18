---
name: project_nascence_memory_levels_plan
description: "Nascence - docs/plans/memory_levels_plan.md (moved from docs/memory_levels_plan.md, uncommitted as of 11-21): status pointer for the Memory Levels plan. P0 built 2026-06-17, P1 (link+gate+deep_recall) built and validated 2026-08-10, P2 (kind/grounding axes) in progress since 2026-08-29. Plan doc is 280 KB, over the 40 KB cap."
metadata:
  node_type: memory
  type: project
---

Status pointer for the plan doc `docs/plans/memory_levels_plan.md`. The design story (abstraction not
transcription, links not pipelines, lattice with per-kind clocks, drift as capstone) lives in
[[project_nascence_memory_levels]]; read that first. This file only records where the plan stands in the repo.

Verified 2026-11-21 against the plan's own section 7 and git status (not against live code):
- Phase 0 built 2026-06-17: `abstraction_level`, `cold`, `memory_links`, shadow distiller in `core/memory_levels.py`.
- Phase 1 (link + gate + `deep_recall`) built and functionally validated 2026-08-10, flag `PHASE1_ENABLED`.
- Phase 2 in progress since 2026-08-29 (D-0072, J-0347): `kind` and `grounding` columns stamped at write time.
- Drift (section 5) is the Phase 3 capstone, not built.
- The doc moved from `docs/memory_levels_plan.md` to `docs/plans/memory_levels_plan.md`; at the time of writing the move is uncommitted (old path shows as deleted, new path untracked).
- The plan doc is about 280 KB, far over plan-state's 40 KB cap, and has no plan-state block or Current State section. Compaction is a separate, larger job.
