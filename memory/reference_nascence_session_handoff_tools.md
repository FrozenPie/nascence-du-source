---
name: reference-nascence-session-handoff-tools
description: "/session-wrap (end of session, write a timestamped handoff) + /session-resume (start of session, read recent handoffs) — built 2026-08-23 after directly observing concurrent Claude Code windows editing the same shared Nascence files. One file per session, never shared, timestamped to the second — structurally collision-proof."
metadata: 
  node_type: memory
  type: reference
  originSessionId: cf5c5881-fbf5-44b4-a46d-f0d3be741b08
  modified: 2026-08-23T08:48:23.285Z
---

Built 2026-08-23, the last tool of a very long toolchain-building session, directly motivated by
observing (not hypothesizing) that multiple Claude Code windows were concurrently editing
`ROADMAP.md`, `MEMORY.md`, and `docs/reviews/plan_overlap_audit_2026-08-23.md` while this session was
mid-task, and that another window independently completed a queued job ([[reference-nascence-job-queue-tool]]
J-0001) mid-session.

Script: `C:\Users\USER\.claude\skills\session-wrap\session_handoff.py` (shared by both skills — `new-path`/
`list`/`latest`). Store: `C:\Nascence\docs\session_handoffs\HANDOFF_<timestamp>_<slug>.md`, one file per
session. Each handoff gets a companion `project_nascence_session_handoff_<timestamp>_<slug>.md` memory
file using the existing generic naming convention — `memory-links` harvests it automatically, no new
code needed. First real handoff written same session: [[project-nascence-session-handoff-20260823-084718-index-toolchain-build]].

**Why:** a shared "the one handoff doc" (the project's old `session_YYYY-MM-DD_summary.md` convention)
would race exactly like the files above did. Per-session-per-file makes collision structurally
impossible rather than relying on discipline.

**How to apply:** invoke `/session-wrap` near a natural stopping point in any session that changed
real state (not just a Q&A session). Invoke `/session-resume` at the start of a new session before
assuming you know current state — then cross-check its claims against the live tools (plan-index,
decide, job-queue), since a handoff is a snapshot, not live truth.
