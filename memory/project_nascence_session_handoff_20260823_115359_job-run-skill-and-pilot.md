---
name: project-nascence-session-handoff-20260823-115359-job-run-skill-and-pilot
description: "Built /job-run (batch job-queue execution via agents) and ran its first pilot (Tier 1+2, 31/33 jobs closed) — found and fixed a real concurrency bug in the process: parallel agents each rebuilding the shared memory-edges file raced and produced ~28 spurious backfill jobs."
metadata:
  type: project
  originSessionId: 542b20e8-3630-4744-9251-8b61d60db37b
  sessionStarted: "2026-08-23T10:41:35Z"
  modified: 2026-08-23T11:55:14.604Z
---

Full detail: `C:\Nascence\docs\session_handoffs\HANDOFF_20260823_115359_job-run-skill-and-pilot.md`.

Built the sub-skill [[reference-nascence-job-run-tool]] and ran its first real pilot batch. 31 of 33
dispatched Tier 1/2 jobs closed with real content (Status lines, ROADMAP links, memory-file renames);
2 correctly declined to guess (J-0053 needs a founder call on where `factory_stations` belongs, J-0050
found a `plan_index.py` ROADMAP-parsing bug instead of hand-fixing 29 plans). Opened D-0014/D-0015/
D-0016, ruled D-0017 GO. Mid-run, ~23 parallel agents each independently rerunning `plan_maintain.py`
raced on `build_edges.py`'s full rebuild of the shared `_memory_edges.jsonl`, producing ~28 spurious
re-filed backfill jobs (J-0081–J-0119 range) — confirmed live via one clean rebuild restoring the
"missing" edges instantly. Fixed at the tool level (see [[reference-nascence-job-run-tool]] for the
full incident writeup) — the same shared-store-race lesson as [[feedback-test-isolation-live-stores]].
A second Claude Code window was concurrently active on the same project/store during this session;
J-0081–J-0119 need a fresh triage (most are likely already stale/resolved) before more agents touch
them. Tier 3 (31 real-work jobs) untouched by design — Travis chose the Tier 1+2-only pilot scope.
