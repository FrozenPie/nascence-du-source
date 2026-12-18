---
name: project-nascence-session-handoff-20261017-084805-j2274-cold-consumers-time-windows
description: J-2274 (D-0453 gate) done 2026-10-17 — shadow_distill, drift_shadow, dream_fade, refinery read by their own window/marker instead of cold=0 (F-2965..F-2968); two recall shadows left on cold=0 (F-2969); prune's 48h dream anchor was cutting the 72h fade; 3 syntheses re-distilled nightly via a dangling link (J-2276); branch claude/j2274-cold-consumers-7a93c3 commit 0b8832a2 unmerged.
metadata:
  type: project
  originSessionId: e9f3bcfd-a7b2-40c4-bb98-be794f94966a
  sessionStarted: UNKNOWN
  modified: 2026-10-17T08:50:00.665Z
---

Side session for J-2274, the consumer-safety gate Travis set in D-0453 before retiring the origin-protected
prune. Four SELECTs now read by their own time window or state marker so a demoted row cannot starve them;
verified on a sqlite .backup() copy with synthetic cold=1 rows, life_smoke and smoke_test pass. Full detail in
`docs/session_handoffs/HANDOFF_20261017_084805_j2274-cold-consumers-time-windows.md`, committed on branch
`claude/j2274-cold-consumers-7a93c3` as d95894bc (the worktree hook refused a write to the base checkout; it
lands in the base `docs/session_handoffs/` on merge).

**How to apply:** the branch is unmerged (commit 0b8832a2); after the next boot check shadow_distill pool_size
and refinery clusters are non-zero (D-0453 defeater (i)). When J-2275's retrieve narrowing lands, update the
euclidean_recall and emotion_construction shadow SELECTs to match retrieve's pool.

Related: [[project_nascence_d0453_prune_retired]], [[project_nascence_memory_levels]].
