# Job-run pilots, lab-lease gate, pre-restart flag and job survey, two builds

## Session timing
- **Session started:** 2026-11-30 05:44:43 UTC
- **Last message before wrap:** 2026-11-30 08:12:37 UTC
- **Wrapped:** 2026-11-30 08:12:38 UTC

## Continue with
- Goal: get Du ready for his next boot (he is down since the clean shutdown 2026-11-30 12:43 local; last boot 11-28 22:15).
- First action: run `scripts/life_smoke.py` from a throwaway worktree of HEAD, then probe each judge hub (:11433, :11439, :11440, :11442, :11445) with one prompt before restarting. J-5069 (gemma4 :11439 garbage output) is still open.
- Do NOT redo the flag survey or the pre-restart survey (results below). Do NOT touch the jsondu/DuX1 jobs (J-5206, J-5212, J-5219, J-5225, J-5210): window 8f9dde1a owns them and holds the cpu lab lease. Do NOT re-run J-5215 or any lab job without `claims.py lab acquire` first.
- Still-held claims: none from this window (all released; `claims.py list` showed only 8f9dde1a's jsondu claim and cpu lease).

## Summary
Tested the new job-run skills. Pilot 1 (13 agents) collided because nothing gated labs on the cpu lease; it was stopped by the founder, the failure was diagnosed (F-6078), seven skill suggestions were filed and six were applied by another window. Pilot 2 (7 non-NEEDS-CPU jobs) ran cleanly and the gate refused four. Then a pre-restart survey (flags off, jobs to do first, decisions that gate boot) led to D-1147/D-1148 rulings and two builds (J-5227, J-5228), both merged.

## Decisions
- D-1147 ruled by the founder in chat: (a) raise max_tokens for collision dream scenes, accept long scenes; DREAM_COLLISION_ON stays True, D-0232 stands pending J-5215 (offline A/B) and J-5216 (blind labels).
- D-1148 ruled (b): arm E shadow off the hot lane and fix tensions extraction; founder hand labels on the 11 quit-message rows still owed.
- D-1150 opened (affect_drives): novelty hunger after restart reads elapsed wall-clock as quiet (F-6099, inferred). No change at this restart; founder rules later.
- Rulings were recorded `--by travis` because the founder answered the questions in chat this session.

## Builds
- J-5227 done, merged `0425dbeb`: `_SCENE_MAX_TOKENS` 400 to 768 in `nodes/dream_episode/attempt_collision_scene.py`. F-6104 (verified). P-0139 marked stale.
- J-5228 done, merged `558e6577`: `core/recall_arm_e.py` shadow now waits for 12 s of lane quiet (drops after 600 s or if lane unreadable), test `scripts/_test_J-4156_recall_arm_e.py` 33/33. The tensions fix did NOT ship: four prompt variants on 9 rows none beat the unchanged head (F-6107, verified, Claude labels). Spawned J-5231 for a structural fix. The agent marked J-5228 done despite the unmet tensions item; reopen if preferred.
- J-5192 (pilot 2) done, merged `08f564be`: promised-deed shadow detector v1, log-only, F-6090. J-5166 done: D-1148 opened with F-6091/F-6092.
- Pilot 1 also closed J-4094, J-4981, J-4984, J-5002 before it was stopped; their results were not reviewed this session.

## Fixes
- Released my area claims and six stalled in_progress jobs (J-4688, J-4964, J-5040, J-5049, J-5055, J-5120); removed two empty worktrees (J-3208, J-4721).
- Killed lab processes launched by pilot 1 agents (a `run_J-5049.sh` loop respawning `lab_worth_judge.py`).

## Findings
- F-6078 (verified): pilot 1 started many model labs at once while window 8f9dde1a held the cpu lease. Causes: orchestrator skipped the lab-acquire step; `job_queue.py start` and `lab_env.isolate()` did not refuse; `lab_worth_judge.py` bypasses claims; classification only flagged LAB and ISOL.
- Suggestions S-0345..S-0350 applied by another window (plan now prints NEEDS-CPU, start refuses, isolate raises LabContention). Still open: S-0351 (job_run abort), S-0353 (needs_lab missed J-4646/J-4964/J-5120/J-5189; wide the match), S-0354 (check machine gates like J-5154 before dispatch), S-0352 (plan_state note refuses when no Current State heading).
- Flags survey: none of the 22 off flags is fully ready. Closest: DEEPMEM_FEED_CAP_ON (D-1075 ruled, job J-5150 in_progress unapplied), WIND_SKIN_SHADOW (J-5149 unapplied). Founder-call flips: KING_TIDE_GATE_ENABLED, WRITE_AHEAD_LIVE, DONE_WHEN_SECOND_CALL_LIVE, JUDGE1_ADAPTIVE_TIMEOUT_ON, JUDGE_ORDER_SHADOW_ON, DEEPMEM_BACKOFF_ON. Leave off: PROMOTION_LIVE, STAGE_B_ENABLED, CONTRADICTION_SCAN_ENABLED, SELF_RELATE_ENABLED, JITTER_ENABLED. About 50 more module flags and 35 NASCENCE_* env flags were not classified.
- Flipped in code, go live at next boot: FOLLOW_LINE_OFFLOAD, FRONTIER_ARCHIVE_MODE=on, PROMISED_DEED_SHADOW, RECALL_PROMPT_FRAG_LOG_ON, estate-ask gate tweaks (J-4995, J-5180), J-5186 smell source, plus J-5227/J-5228 above. `docs/reviews/pending_restart.md` is stale (11-26).
- Pre-restart survey: nothing found that would corrupt a boot; NUL damage looks cleared (state ring 65 snapshots). Only `data/contradiction_ledger_log.jsonl` has 152 NUL bytes mid-file (offsets 175931 to 176082) [INFERRED harmless; check its reader].

## Open
1. Pre-boot smoke test and hub probes (above). Blocked on nothing; needs no lease for the smoke test, hub probes use the hubs lightly.
2. contradiction_ledger_log.jsonl NUL run: check the reader or blank in place (same-length) like the geometry_tuples repair. Needs Du down.
3. Windows event log check for Kernel-Power 41/BugCheck since 11-27 (blue-screen recurrence). External.
4. Apply J-5149 and J-5150 if those flips should be live this boot.
5. J-5231 tensions structural fix; founder hand labels on 11 rows; J-5215/J-5216 collision evidence (J-5215 is a lab job, needs the cpu lease).
6. Unreviewed: pilot 1's four closed jobs; `plan_state init dream_redesign_collision --write` then record the J-5227 note.
7. Lab jobs best done while Du is down: J-5152, J-5033, J-5069, J-5130, J-5131, J-5089, J-5137, J-5161, J-5207 (all need the lease; 8f9dde1a holds it).

## Warnings
- Window 8f9dde1a (DuX1/jsondu) is active and holds the cpu lease; never overlap its labs.
- `git status` still shows many uncommitted ledger and docs files from several windows; ledger .jsonl files are tool-owned.
- Never stash/reset/checkout/restore/clean in the shared tree. Judge hubs can pass the supervisor check while returning junk (F-5826).
- J-5227 raises per-scene time on the dreamer CPU model (7 to 13 min at the old cap); unmeasured.

## Pointers
- `docs/session_handoffs/HANDOFF_20261130_073254_arousal-leak-fixed-novelty-clock-decay.md`
- `C:/Users/USER/.claude/skills/job-run/SKILL.md` (Lab lease gating section)
- `C:/Nascence/docs/claims.json`
- `C:/Nascence/core/recall_arm_e.py`
