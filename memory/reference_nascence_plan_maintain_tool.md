---
name: reference-nascence-plan-maintain-tool
description: "/plan-maintain (built 08-23) runs the whole planning-index toolchain in dependency order — lint, plan_index, plan_files_audit, build_edges rebuild, decision-edge resync, plan_liveness, plan_snapshot snapshot+backfill — in one call, per the audit's §3 spec."
metadata: 
  node_type: memory
  type: reference
  originSessionId: cf5c5881-fbf5-44b4-a46d-f0d3be741b08
  modified: 2026-08-23T06:25:44.271Z
---

Built 2026-08-23 immediately after [[project-nascence-index-skills-audit]]'s bug-fix pass, wiring
`/plan-snapshot` into the run order as promised. Script:
`C:\Users\USER\.claude\skills\plan-maintain\plan_maintain.py`. Imports and calls each tool's own
`main()` directly (no subprocess) in the audit-specified order; stamps nothing automatically.

First run (2026-08-23) found 2 real ROADMAP.md orphan links (`contradiction_rearchitecture_plan`,
`evidence_review_dashboard` — slugs with no matching plan file) via the new lint step, plus the
expected large counts of plans missing a Status line (33/56) or Current State section (44/56) — a
punch list, not a failure; that section only belongs on a plan someone has actually verified.

**Why:** five-plus separate tools needing manual sequencing (and getting it wrong matters — running
build_edges after plan_liveness, or plan_liveness before plan_files_audit, would silently work on
stale/incomplete data) is exactly the kind of drift the whole toolchain exists to catch elsewhere.

**How to apply:** run this instead of the five/six tools individually whenever a "refresh everything"
pass is needed. Fix ROADMAP orphan links immediately when lint finds them — usually a renamed or
archived plan whose link was never updated.
