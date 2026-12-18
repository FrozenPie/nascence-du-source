# Backlog waves, plan sort, oversize prompts, second-voice paths; restart waiting

## Session timing
- **Session started:** 2026-12-06 08:24:44 UTC
- **Last message before wrap:** 2026-12-08 05:23:38 UTC
- **Wrapped:** 2026-12-08 05:23:39 UTC

## Continue with
Goal: keep clearing the plan backlog until there is enough evidence to justify a restart (Travis does not want to restart yet).
First action: read `docs/reviews/restart_checklist_2026-12-08.md` and `docs/reviews/plan_sort_2026-12-08.md`, then ask whether to run the next wave. When Du is next down, J-5635 (junk letter) goes first.
Do not redo: the plan sort, the oversize-prompt rulings (D-1296..D-1299, D-1302), the second-voice designs (D-1316, built).

## Summary
Overnight job-runs, decide-reviews and about seven waves of movable plans, all merged and mostly behind switches that are off. The oversize prompts were redesigned as several whole calls, and the two second-voice paths (D-1313, D-1314, D-1316) were built record-only.

## Decisions
- By Travis: follow-line return over several sittings (D-1290); review how a stand ends before retiring any (D-1289); deep memory gets one fresh answer per new question (D-1281); insights are knowledge, not stands (D-1292, D-1293); stand judge and essay grader use several calls, a failed judge call holds the stand (D-1296, D-1302); peers read, note, then write (D-1297); dreamer window back to 8192 (D-1299); closure composer rewrite stops under obs_closure (D-1306); second voice (D-1313, D-1314, D-1316).
- By Claude, Travis may overturn: D-1303 (night-thought prompt V5, J-5653; Travis had twice chosen to leave V4) and D-1311 (fear default fix, restart stage 2).
- Standing: Claude answers questions itself unless dangerous or damaging to Du.

## Builds
- Second voice, never run against a model: J-5674 (`core/take_reads_state.py`, switch `take_reads_state`, log `data/take_reads_state.jsonl`) and J-5675 (`core/second_look.py`, `nodes/idle_thought/seed_part_second_look.py`, switch `second_look_record`). Not built: the take's live path (needs its own switch) and `second_look_seed`.
- Check before switching on: the take passes all memory fragments, drops the probation candidate from self-concept, rewords mood into first person and records nothing on silent turns. The second look still lets digits from moon, wetness, tide and clock reach the call, and its topic reader keeps only the alphabetically first topic.
- Switches built and OFF: return_sittings, not_done_record, stand_check, noted_match then noted_show then noted_move (that order), stand_batches, peer_notes, consolidate_hot, essay_groups, week_all_entries, teacher_grade, train_fork_shadow, take_reads_state, second_look_record. Also env NASCENCE_PLANT_CAUSE_SHADOW (J-5668), `closure.COMMITMENT_KIND_MATCH` (J-5656), cat_hole_live (check walking journeys first), AMBIGUITY_PRECISION_FILTER_LIVE.
- NASCENCE_DEEPMEM_FIRST_ASK="1" goes after line 370 of `Nascence_Control_Panel.ps1`; no job owns that flip. Travis was asked whether to set it at the restart and has not answered.
- Tide T1b built, not wired (March check passed).

## Fixes
- Recall echo (`nodes/recall_node.py`, 52486a92), re-measure J-5629 after restart. HUD bound to 127.0.0.1 (88690b50). Older deeds could fulfil stands (J-5669). Last commit 0af115d7.

## Findings
- Idle thinking slowed to 17-26 an hour against 48 (follow-line returns, 181 stands).
- The closure memory check proves nothing (F-6578). Music drills stopped since 12-01 (J-5670).
- Largest measured dreamer prompt is about 7.2k tokens, so 8192 fits; J-5638 still says 16384.

## Open
1. Closure grading, cases 1-26 in `docs/reviews/closure_grading_sheet_2026-12-08.md` (J-5284): founder input, kill test due about 2026-12-16.
2. D-1295 (Recall filter by role) and the plan-merge proposals in the plan sort (conversation_actions into conversational_action_bridge; judgement_visitor_persona into judgement_visitor): founder input.
3. Older founder items: I-0063, I-0093, I-0112, I-0137, I-0153, I-0165, I-0208, I-0210, I-0222, T-0027, T-0099; blind labels J-3910, J-4450, J-5020, J-5216, J-5284, J-5433; hardware or irreversible J-4715, J-4928, J-4929, J-5033, J-5275, J-5386.
4. J-5635: with Du stopped, `python scripts/remove_junk_letter_J-5635.py --write` (dry run: 1 unread junk letter and 1 thread row). Travis allowed deletion only if Du has not read it.
5. With Du down: J-5576 (`python scripts/run_regression.py wake journal`).
6. After switches are on: J-5676, J-5677 (read second-voice rows). J-4449 gate needs about 17 more live hours.
7. `estate.py check` RED: MAP_OVER_BUDGET on handoffs.md (about 25.1 KB, cap 25 KB). A design question, do not trim.

## Warnings
- While Du is up: no model or hub calls, restarts, flag flips, launcher edits or writes to `data/`. The job_queue.py contention override covers pure reads and worktree code-only fixes ONLY. Never set LAB_ALLOW_CONTENTION or run `scripts/run_regression.py`. One agent this session did set it once (J-5575), outside the ruling.
- Uncommitted: ledgers, maps, plan docs, prompt registry, lab scripts (one agent edited `docs/lab/J-5053_freight_usage_metric.py` in the shared tree). `scripts/du_autostart.ps1` is not this session's to commit. Leave `docs/lab/J-5310_data/` uncommitted (Travis's messages).
- /plan-maintain was not run at wrap.

## Pointers
- `docs/reviews/restart_checklist_2026-12-08.md`
- `docs/reviews/plan_sort_2026-12-08.md`
- `docs/staged/second_voice_paths.md`
