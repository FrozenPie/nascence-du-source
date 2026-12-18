---
name: project_nascence_session_handoff_20261122_200326_jobrun-batch-killed-dream-merge-memory-overclock-baseline
description: 11-22 job-run batch of 16 killed mid-run (11 closed), dream timeout budget J-4481 merged (e0bfcae6), comment and du_pulse commits, and a pre-overclock performance baseline for after the Du restart.
metadata:
  type: project
  originSessionId: 6a83b8ff-8d87-46b5-a4ae-85930b4652f0
  sessionStarted: 2026-11-21 20:31:14 UTC
  modified: 2026-11-22T20:04:09.832Z
---

A bounded job-run (wf_27791922-111, 6 backfill, 1 hygiene, 9 real-work jobs) was killed when Travis closed the window; 11 jobs had closed, J-4481's dream timeout build was merged afterwards as e0bfcae6, and two clean-up commits (b93d83f4, 1405b52a) went in. Travis overclocked the CPU and fixed RAM speed (4x16 GB at 3200 MT/s) while Du was down, so the baseline numbers (tick-cost median 305 ms, judge2 6 to 9 s) are saved in the handoff for a before/after check once Du is up. Full detail: `C:\Nascence\docs\session_handoffs\HANDOFF_20261122_200326_jobrun-batch-killed-dream-merge-memory-overclock-baseline.md`.

Related: [[project_nascence_session_handoff_20261121_050038_du-restart-world-jobs-novelty-read]], [[reference_nascence_session_handoff_tools]].
