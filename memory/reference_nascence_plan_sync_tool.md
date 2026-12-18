---
name: reference-nascence-plan-sync-tool
description: "/plan-sync (built 08-23) — end-of-session skill for a DIFFERENT window/session that did real Nascence work (built, tested, produced docs) without using plan-index/decide/memory-links along the way. Mechanical gap-check (plan_sync_check.py) + a procedure for the invoking agent to fill Status lines, Current State sections, ROADMAP links, and memory files with real content, then run plan-maintain."
metadata: 
  node_type: memory
  type: reference
  originSessionId: cf5c5881-fbf5-44b4-a46d-f0d3be741b08
  modified: 2026-08-23T08:00:34.659Z
---

Built 2026-08-23 specifically because a second Claude Code Desktop window was running LLM/prompt
tests and transit-map work in parallel, outside the whole index-skills toolchain this session spent
the night building. Script: `C:\Users\USER\.claude\skills\plan-sync\plan_sync_check.py <path> ...`
— read-only, reports gaps (missing Status line / Current State section / ROADMAP link / memory file)
for any file, plan or not. SKILL.md is the procedure for filling those gaps with real content and
finishing with `/plan-maintain`.

First smoke test found a real gap immediately: `docs/transit_timetable.md` has no memory file and no
ROADMAP mention — exactly the kind of file this was built for.

**Why:** every other tool tonight (`plan-index`, `plan-liveness`, `plan-snapshot`, `job-queue`)
only sees what's already indexed — work done in a parallel session, outside this loop, is invisible
to all of them until someone folds it in. This is that folding-in step, made repeatable instead of
another one-off manual pass like the 5 plans done by hand earlier tonight.

**How to apply:** invoke at the end of ANY session that touched Nascence plans/docs without using
this toolchain directly — not just the specific LLM/prompt-testing window it was built for.
