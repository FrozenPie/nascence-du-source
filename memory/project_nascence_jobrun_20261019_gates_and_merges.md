---
name: project-nascence-jobrun-20261019-gates-and-merges
description: "2026-10-19 decide-review + full job-run: evidence gates replaced dates, three builds merged restart-gated, what is still open"
metadata:
  node_type: memory
  type: project
  originSessionId: 0bdafb3f-1621-463a-92ae-61ed5f66568a
  modified: 2026-10-19T01:01:11.387Z
---

2026-10-19: Travis's push to run jobs on evidence, not time. See [[feedback-job-gates-evidence-not-time]].

- **Gates built** (`~/.claude/skills/job-queue/job_gate.py`, wired into job_queue.py/job_run.py): row-count gates with fixed `since_ts`, nested/non-null/distinct match, and `--live-hours` (summed from sleep_pressure_log heartbeats). By the end 109 of 139 open jobs were gated on evidence; ~30 left with dates or no gate (event-based or not expressible as a count).
- **Merged to master, restart-gated:** J-2432 (patterns.json lossless write reduction, both flags default False), J-2435 (sleep_pressure `_new_intake` unary-plus, about 16 of Du's ~45 MB/s reads), J-2440 (10 wrong-file sound re-seeds reverted). Verified in a throwaway worktree of merged HEAD.
- **Unmerged branches:** J-2437 ambiguity_window Stage A (shadow; in-sample replay only, needs a held-out replay), J-2204 social-cognition judge prompts v3 (merge makes v2 rows stop counting; J-2442 gated on prompt_v=3 rows).
- **Decisions ruled:** D-0487 (no patterns cap), D-0489 (redesign commitment-formation re-entry, keep scene-binding shadow; J-2444 running), D-0490/91/92 (condensed_thought phenotype dial, never-write rule, read arm 4 as built).
- **Read-rate finding:** the `wandering.py` RANDOM() scan is only ~3% of reads (F-3133); the top source was `_new_intake` (F-3139). J-2436 (bound emissary/find_exact_dup/wandering scans) needs Travis's call on recency-window behaviour change.
- **Sounds:** Travis's by-ear verdicts F-3141; replacement candidates in docs/reviews/strings_sheets_repick_candidates.md (nothing downloaded; needs his picks and OK for non-D-0377 sources).
- **Next Du restart checklist:** J-2445.
