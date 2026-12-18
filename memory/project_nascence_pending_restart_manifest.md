---
name: project-nascence-pending-restart-manifest
description: "Staged plan (I-0197, 2026-11-21) for one generated read-only report of everything merged but not live until Du's next boot; D-0998 ruled, Phase 0 script not yet built"
metadata:
  node_type: memory
  type: project
  originSessionId: 6a83b8ff-8d87-46b5-a4ae-85930b4652f0
  modified: 2026-11-21T20:39:03.720Z
---

Plan: C:\Nascence\docs\completed\pending_restart_manifest.md (idea I-0197; companion idea I-0198 derives plan State sections instead of hand-writing them).
Why: 94 commits touched `core/` or `nodes/` since the last boot (`Identity loaded` 2026-11-20 12:18 in `data/nascence.log`), 589 findings say restart-gated and 173 open jobs mention a restart, and no single place says which are still waiting. Cases found: REPLY_DISCHARGE_SHADOW (flag off, no owner, F-5524), night prompt V4, FALLEN_TREE_CONSEQUENCE (J-4511).
Shape: `scripts/pending_restart_manifest.py` writes `docs/reviews/pending_restart.md` with three sections (merged since boot, built-but-switched-off with ORPHANED marking, gated jobs READY / WAITING ON BOOT). Read-only, no `core` import, boot time taken from the last `Identity loaded` log line.
D-0998 ruled: run on every `/plan-maintain` pass; ORPHANED prints only, no auto-filed jobs.
Status 2026-11-22: scripts/pending_restart_manifest.py and docs/reviews/pending_restart.md do not exist yet. Nothing built; Phase 0 is the next step.
