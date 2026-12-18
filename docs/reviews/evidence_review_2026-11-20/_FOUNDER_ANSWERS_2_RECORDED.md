# Founder answers 2: recorded 2026-11-20 (session founder-answers-2)

All new jobs: spawned via `job_queue.py spawn`, autonomy ready, urgency 3, `--from job:<original>`. No rulings made, no source/flags/prompts/data touched, no restarts, no commits. job_queue has no verb to note on or change the autonomy of an open job, so the "left open" originals carry their link only here and in the new job's briefing.

## 1. Restart-gated flips (founder: yes at next restart)
| Founder-go job | Action | New build job |
|---|---|---|
| J-3971 (D-0749 SKY_MODE + SKY_CUTOVER_TS) | closed done, note names J-4509 | J-4509 (read: sleep onset vs prior 14 days, flip back if over 1 h) |
| J-3975 (D-0754 COMMITMENT_ANCHOR_LIVE, dose 0.5) | closed done, note names J-4510 | J-4510 (briefing notes J-4500/D-0888 related, not a blocker) |
| J-4397 (FALLEN_TREE_CONSEQUENCE) | closed done, note names J-4511 | J-4511 (read: wood_ledger chops and crossings, ~14 live days vs 26-day baseline) |

## 2. J-3348 (D-0681 remove bare Entity line): founder YES
Spawned J-4512 (build; registry set for P-0012 P-0005 P-0010 P-0006, prompt_registry check, function_size_ratchet, restart-gated, 20-cycle hand read, D-0680 live-7-days check carried over). J-3348's only blocker was the founder ruling, now given, and J-4512 carries the full spec, so J-3348 was closed done (note names J-4512).

## 3. Hand-label sheets: model labels, founder spot-checks (accepted 11-18)
| Original (left open until spot-check) | New job |
|---|---|
| J-3908 (40-stand sheet, D-0546, --score vs 60%) | J-4513 |
| J-4450 (40-case deed-link sheet; gated on J-4449 landing) | J-4514 |
| J-4101 (25-row judge variant table) | J-4515 |
| J-4033 (15 'bears' labels; original scratchpad paths may be cleared) | J-4516 |
Each briefing: different seat from the original verdicts, avoid hub1 11438, Claude-by-reading allowed if stated, 20 percent spot-check sample with seed.

## 4. Second readers: different-family model, founder spot-checks
J-3418 -> J-4517; J-3768 -> J-4518 (needs a --labels arg on scripts/j3048_tension_gold_report.py; flagged as a possible source edit); J-3772 -> J-4519; J-3910 -> J-4520 (gated on ~30 post-restart reentry_shadow rows). Briefings say: check available families read-only via the model registry docs / core/model_client.py; if no different-family seat is up with Du live, wait for one rather than use the same family. Originals left open pending the spot-check. I did not check seat availability myself (read-only task, jobs carry that step).

## 5. J-3356 (maths hints levels 10-17)
Spawned J-4521 (doc): draft to a new DRAFT doc for the founder to edit; must not touch code or raise HINT_AUTHORED_MAX_LEVEL (D-0583: hints are Travis-authored, the original job said not to draft with a model, so the founder's edit is what makes them authored). J-3356 left open.

## 6. P-0042 rewrite
Founder picked Candidate B (docs/reviews/p0042_rewrite_candidates.md line 30). Spawned J-4522 (restart-gated build: apply B text exactly, registry set P-0042 stale + check, ratchet, DOUBT_SEED stays off, shadow A/B read 60+ fires, lexical screen per F-3643). J-4396 closed done. J-3449 left open until J-4522 lands.

## Not answered, untouched
- J-4385, J-4419, J-4058, J-3464, J-3513, J-3548, J-3675, J-3777, J-3778, J-3883, J-4278: need data or a question the founder has not yet been asked.

## Counts
New jobs 14 (J-4509..J-4522). Closed 5 (J-3971, J-3975, J-4397, J-4396, J-3348). Left open with follow-up 10 (J-3908, J-4450, J-4101, J-4033, J-3418, J-3768, J-3772, J-3910, J-3356, J-3449). Untouched 11. Scratch scripts: scratchpad `founderans2_*`.
