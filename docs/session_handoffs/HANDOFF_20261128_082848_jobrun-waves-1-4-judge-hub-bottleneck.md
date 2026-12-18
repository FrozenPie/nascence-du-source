# Job-run waves 1-4: 44 jobs, judge hubs the bottleneck

## Session timing
- **Session started:** 2026-11-27 20:55:12 UTC
- **Last message before wrap:** 2026-11-28 08:28:47 UTC
- **Wrapped:** 2026-11-28 08:28:48 UTC

## Continue with
- Goal: keep clearing the job queue, but most remaining open jobs need Du running, founder input, or a quiet judge hub.
- First action: ask the founder whether to restart Du (down since 11-27 12:47); most deferred and left-open reads gate on live rows or live hours.
- Do NOT redo: J-3208 and J-3328 (blocked on D-1091 and J-2951), J-4289 (pre-registration cannot be met honestly, F-5940), J-4875 / J-3476 (need founder labels). Do not run judge jobs concurrently on the Ramses hubs.

## Summary
Four /job-run waves ran 44 jobs (wave 1: 10, wave 2: 12, wave 3: 12, wave 4: 10). About 25 closed outright; the rest were left open or partial because Du is down or a gate was unmet. About 15 follow-up jobs were spawned. No agent ruled a decision.

## Decisions
No rulings made. Opened D-1092 (mixtral model swap, from J-4144). D-1091 (Judge1 seat) is still open and blocks J-3208, J-3328. Active holds respected: D-0718/D-0796, D-0175, D-0323, D-0045/0397/0438, D-0041, D-0338/0797, D-0373/0435/0438.

## Builds
- J-5017: core/curiosity_writeahead.py, off by default (WRITE_AHEAD_LIVE = False), commit 363ef408; spawned J-5128.
- J-2555: --embed added to scripts/eigenform_variety_read.py (F-5920).
- J-5093: docs/lab/J-3309/pointwise_J-5093.py replaces pairwise judging (F-5912); judge_J-3309.py cuts removed.
- J-4570: docs/lab/J-4570_regrade.py (rebuilt Q1 judge; controls 19/20 command-r7b, 20/20 gemma4; F-5947).
- J-4503: test updated for JUDGE_RETRY_ON_TIMEOUT now ON (commit 179e378e, F-5932).

## Fixes
- J-5084: ROADMAP badges (cut_everywhere, dream_episode_prompt_budget); J-5121: memory description reword for idle_thought_ask. J-5109, J-5118, J-5119 backfills (ROADMAP bullets plus memory files). J-4036 report.json refreshed.

## Findings
F-5903/5905/5906/5907/5909/5912/5915-5917/5919-5923/5929-5934/5940-5942/5945/5947/5949/5951/5952. Key: judge hubs stalled when two judge runs overlapped (77% unavailable, F-5923, inferred); falcon3 is not a valid replacement judge (F-5931); no cross-judge kappa reached 0.60 on teaching-to-synthesis (F-5949, F-5951); Curiosity flow prompt healthy on about one day of rows (F-5905); teaching-to-principle link is lost in orchestrator.py and belief code (J-5124, spawned J-5126).

## Open
1. Du restart: unblocks J-3600, J-3690, J-2546, J-2087, J-2341 (deferred to 12-05), J-5110 and other live reads. Founder call.
2. D-1091 (Judge1 seat) and D-1092: founder rulings; D-1091 unblocks J-3208 and J-3328.
3. Founder labels: docs/reviews/J-3309_blind_sheet.md, J-3476 coherence labels (founder_test 11-26 Part COHERENT), J-4875 (20 items), J-5131 hand labels.
4. J-5111: guidance judge matching rule or SCAN_MAX (needs_input).
5. Spawned follow-ups, unread: J-5110, J-5115, J-5122..J-5131 (J-5129 = 170 remaining second-family regrades; J-5127 prep job gates J-4533; J-4604 needs about 2.7 h of quiet judge hub).
6. J-2220 deferred to 2026-12-12; J-4585 needs 206 schema_v2 rows but symbolic_reading is paused (D-1037).

## Warnings
- Ledger .jsonl files and plan docs were committed in one snapshot at wrap by explicit user request.
- ROADMAP.md was edited by several jobs; safe_commit reported working_tree_synced false more than once, so check ROADMAP badges for cut_everywhere and dream_episode_prompt_budget are in HEAD.
- Never run two judge jobs on :11437/:11438/:11440 at once. Du is down; live gates read 0.
- 20 stale-looking in_progress jobs (J-3218, J-3748, J-2829, J-4050, J-4083 and others) were not examined.

## Pointers
- `docs/reviews/founder_waiting_sheet_2026-11-28.md`
- `docs/lab/2026-11-28_J-5123_part3_self_questions.md`
- `docs/lab/2026-11-28_J-5125_applicability_judge_pairwise_and_week_strata.md`
- `docs/lab/J-4570_regrade.py`
