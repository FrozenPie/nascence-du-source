# Integration wave 10, the result row, and the questions-around-acts plan (2026-12-26 NZDT)

Continuation of `HANDOFF_20261225_010538_integration-ownership-waves-1-4.md` (same window; that file's Addendum 2 covers 12-25 afternoon and evening). This file covers the morning of 2026-12-26 NZDT.

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-25 22:45:31 UTC

## Continue with
Goal: make Du's faculties read each other (the GPT review of 12-25), with Claude owning the work and Travis ruling anything that changes what Du is told.
First action: check the reasoning battery (J-5740) finished (`data/_lab/J-5740/run/rows.jsonl`, 900 rows expected; it releases its own lab lease), then run the two tests that need the lab lease: `python scripts/_test_J-6624_act_questions.py --dispatch` and `python scripts/_test_J-6603_hand_outcome_affect_shadow.py --dispatch`.
Then: put the open questions of `docs/staged/questions_around_acts.md` section 10 to Travis, and choose wave 11 from `docs/reviews/faculty_read_matrix_J-6608_2026-12-26.md`.
Do not redo: wave 10, the result row chain, stage 0, the quote-age read, the idle-ask replay. All merged and committed. Du is DOWN; the restart is Travis's call, do not push it.

## Summary
Travis asked for the integration weaknesses GPT flagged to be fixed. A survey found which faculty outputs still have no reader; wave 10 built nine record or shadow links between faculties, the result row (step 2) was ruled and built, and Travis's new idea (Du asks himself what/why/where/how before and after an act) became a staged plan with its record-only stage 0 built. Eight founder rulings were logged. Everything is merged, committed and the four checks are green.

## Decisions
By travis (each logged with a defeater):
- D-1654: the cat "will not be handled" refusal is her state (precond), no rung docked.
- D-1657: repeat-record live cue not built; first find why quotes are under 5 minutes (answered by J-6600), then he said build the shadow trigger for hour-old returns (J-6618).
- D-1658: felt words beside stated state at Reflection, shadow only.
- D-1662: replay test first (done, J-6602). D-1672: leave the idle ask wording ON for now.
- D-1670: result row: build step 2 with switch on; hands graded outside the dispatcher write a deed record; could-be-no is an offline rate; deed memory line built OFF.
- D-1671: reword the green-water line (done, commit 7df0361b).
No decision is open. GPT's positions on the questions plan are recorded in the plan as GPT's, not ruled by the founder.

## Builds
All load at Du's next start. ON unless stated.
- Wave 10 (workflow wf_1e5bb7b0-be7, merges 0d210395..e2a7fa62): J-6601 `core/reflection_felt_shadow.py` (follow-up J-6611 at 300 rows); J-6599 cat refusal precond in `core/procedures.py` (F-7853: sibling sentence "she slips out from under your hand" still tagged skill, J-6609); J-6540 own-act link meeting rules (embedder re-join J-6619 needs a model); J-6603 `core/hand_outcome_affect_shadow.py` record only (J-6616 read; live path is a founder question); J-6604 `nodes/idle_thought/seed_part_refusal_memory.py` OFF, flip J-6614 (`$env:NASCENCE_FLOW_REFUSAL_MEMORY = "1"`); J-6606 attention record; J-6605 `core/intention_goal_shadow.py`; J-6607 source label in served-recall log; J-6608 `scripts/faculty_read_matrix.py` (F-7864).
- J-6618 `core/long_return_shadow.py`, called from `core/stale_patch_cue.py:544`; off with `NASCENCE_LONG_RETURN_SHADOW=0`; replay gives 595 rows of 25,006 thoughts; read J-6622 (48 live hours).
- Result row (merge 64c46ffb): J-6531 `core/result_row.py`, switch `result_row` ON, read J-6626; J-6620 fieldcraft and study_life graders write deed records (27 of 27 on replay); J-6621 deed memory line "I had staged this earlier, when I thought: ..." OFF, flip J-6627 (`python scripts/flow_switch.py on deed_memory_staged`).
- Questions around acts stage 0 (merge b555bd27): J-6624 `core/act_questions.py`, call lines in `core/dispatch.py` about 543 and 581, rows in `data/logs/act_questions.jsonl`, off with `NASCENCE_FLOW_ACT_QUESTIONS_RECORD=0`; stage 1 read J-6628 (72 live hours).

## Fixes
- `core/fieldcraft.py:1300`: "The water has gone green and smells of pond." (boiling and the spring removed; had never fired).
- `docs/prompt_registry.jsonl`: P-0030 expected seed parts 53 (via the tool).

## Findings
- F-7851 (J-6600): repeat-record quotes are young because the trigger needs a 0.82 match to one of his last 5 thoughts; 595 returns to something an hour old or more were never seen by it.
- F-7861 (J-6602): paired replay of 50 idle prompts, forced or empty 30% with the conditional ask on, 12% off, p 0.048, not robust to the 7 unclear rows; no false facts. The same wording earlier raised claims 25 to 63 and reasons 9 to 44 (F-5927). I first recommended off, then reversed after reading `nodes/idle_thought/closing_ask.py`.
- F-7863, F-7869: at the moment Du wills to water nothing retrieves his own record. Replay of 313 stored cases: where his record held an answer it was about 0.2 days old and almost never in his thought (20 of 20, 3 of 3, 30 of 34). His record named the spring before 25 of 147 refusals; his thought named it in none. [OPEN] refusal counts differ between the two reads (116/54 vs 95/52): not reconciled.
- F-7864: of 647 written stores, 257 (40%) have no reader in core or nodes and 46 (7%) cross a faculty line.
- F-7868: the green-water line was a hint under D-1638, never fired.

## Open
1. Reasoning battery J-5740: running, 87 of 900 rows at wrap, wrapper pid 1484, python pid 19320, holds the lab lease and releases it itself. Next: read its result when done.
2. Lab-lease tests not run: the two `--dispatch` tests above, `_test_J-6195`, `_test_J-6196`, `_test_j2578_refusal_kind_shadow.py`, J-6619 re-join. Blocked on the lease.
3. `questions_around_acts` section 10: before-act mode, spring path, look and move. Founder input. Next: ask, then stage 2 lab replay.
4. Founder flips: J-6614 (refusal memory), J-6627 (deed memory staged line), plus yesterday's `garden_earthworks`, `essay_chapter_books`, wrist talk.
5. Still waiting on Travis from 12-25: data backup (he will say when the drive is ready), WinDbg download yes, J-6585, D-0764 revisit, J-6488 drive.
6. After restart: J-6549, J-6588, J-6622, J-6626, J-6628, J-6616, J-6611.
7. Wave 10 and later merges were checked by compile, their own tests and the four checks, not by a whole clean-worktree verification.

## Warnings
- Du is down on purpose. Hot lane :11433 is up and in use by the battery; do not start another model job until the lease is free.
- 36 git worktrees were listed mid-session; stale `wt_*` under the scratchpad may need `worktree_dispatch.py cleanup`.
- Untracked and left alone: `CLAUDE.md.lock`, `docs/session_handoffs/HANDOFF_20261224_234008_du-roadblocks-composition-loop.md` (another session's).

## Pointers
- `docs/staged/questions_around_acts.md`
- `docs/staged/result_record.md`
- `docs/reviews/faculty_read_matrix_J-6608_2026-12-26.md`
- `docs/reviews/repeat_record_quote_age_J-6600_2026-12-26.md`
- `docs/reviews/J-6602_idle_ask_replay_ab_2026-12-26.md`
- `docs/reviews/spring_hint_check_J-6625_2026-12-26.md`
- `docs/reviews/gpt_report_vs_plans_2026-12-25.md`
