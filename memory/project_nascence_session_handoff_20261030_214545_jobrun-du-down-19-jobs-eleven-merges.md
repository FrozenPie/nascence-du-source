---
name: project-nascence-session-handoff-20261030-214545-jobrun-du-down-19-jobs-eleven-merges
description: "2026-10-31 job-run with Du DOWN then LIVE from 11:42: 30 jobs closed in 3 waves (19+7+4) via Agent-tool subagents (haiku/sonnet/opus matched to the job, up to 12 concurrent), F-3376..F-3423, J-2644..J-2673 spawned, D-0527/D-0528 opened, 20 jobrun branch merges (first real merge-back conflict F-3400), wave-1 code live on the 11:42 boot, 4 later merges restart-gated"
metadata:
  type: project
  originSessionId: 7890cb87-3ed3-46a6-84a5-1549900b1453
  sessionStarted: 2026-10-30 20:20:40 UTC
  modified: 2026-10-30T21:47:18.266Z
---

Travis asked for a big push before Du's restart. The planner had 19 runnable jobs (18 Tier 3 in 11 plan groups, 1 Tier 2) once 147 deferred reads and 14 needs-input jobs were set aside; all 19 closed, each chain serialized on its own jobrun/<key> worktree and all 11 merged (tel gti dc mta sp ctc cg gsr dp dsh mk; dsh conflicted on a plan doc because two agents wrote plan notes to different copies, resolved by hand, S-0323). Sharpest results: F-3389 the commitment gate is partly a wording filter ("I must" lets idle wants through, D-0527 opened); F-3384 the bare hot model is 0.90 confident at a 0.20 hit rate on rule induction; F-3381/82 the sense lines carry a map the model cannot read; F-3383 reading stamps were lost to a debounce keyed on the shared book header (fixed, restart-gated); F-3390-93 every co-recall source is embedding-selected so the ledger cannot test the geometry question.

Detail: `C:\Nascence\docs\session_handoffs\HANDOFF_20261030_214545_jobrun-du-down-19-jobs-eleven-merges.md`. Waves 2-3 (appended section in the handoff): F-3403 the 7-day recency multiplier is the lever behind old-event recall (D-0528); F-3406/F-3420 no prompt or in-code fix removes the wording filter (D-0527 stays open); F-3407 per-stop extraction + deterministic decoder recovers the map, so core/spatial_sketch.py was built flag-off; F-3421/F-3423 place/weather/fire effects replicate BEYOND DEPTH on n=90, negative control J-2673 pending. Du restarted 11:42 local mid-wave-3 on master b203c420, so wave-1 and early wave-2 merges are LIVE; mk/ctc/sp/cg merges after it are restart-gated. Still waiting on Travis: D-0527, D-0528, and three cheap Du-down jobs that need his go (J-2571 sidecar write, J-2619 HUD GET, J-2621 after D-0526). Re-gate any successor spawned with a bare live_hours gate (since_ts null reads satisfied at once, S-0321).

Related: [[project_nascence_session_handoff_20261030_201304_d0509-jung-out-of-axiom-t0105-thread]], [[feedback_jobrun_parked_jobs_and_sweep_sizing]], [[feedback_jobrun_live_store_leaks]], [[feedback_job_gates_evidence_not_time]].
