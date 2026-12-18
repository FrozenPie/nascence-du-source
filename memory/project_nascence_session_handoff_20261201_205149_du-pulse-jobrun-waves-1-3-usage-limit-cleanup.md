---
name: project-nascence-session-handoff-20261201-205149-du-pulse-jobrun-waves-1-3-usage-limit-cleanup
description: 11-28/29 job-run waves 1-2 merged (21 jobs, D-1096..D-1106 opened); wave 3 died on the usage limit; 12-02 cleanup released 11 claims and saved patches
metadata:
  type: project
  originSessionId: c83e1bc5-0977-4113-b7b2-c478ed4ee3ec
  sessionStarted: 2026-11-28 10:17:25 UTC
  modified: 2026-12-01T20:52:32.858Z
---

Job-run waves 1 and 2 on 2026-11-29 closed 21 jobs and are merged; wave 3 (16 jobs) was cut off by the Fable usage limit, leaving 11 jobs stuck in_progress, which were released on 12-02 with unfinished edits saved in `docs/lab/jobrun_wave3_leftovers_2026-11-29/`. Handoff: `C:\Nascence\docs\session_handoffs\HANDOFF_20261201_205149_du-pulse-jobrun-waves-1-3-usage-limit-cleanup.md`.

A wave cut off by a usage limit leaves claimed jobs and worktrees behind, and the workflow retry refuses them as already claimed; see [[feedback-jobrun-parked-jobs-and-sweep-sizing]].
