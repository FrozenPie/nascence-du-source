# Plan folder cleanup, decide-review of six decisions, and a Du-down job wave

## Session timing
- **Session started:** 2026-11-21 02:23:26 UTC
- **Last message before wrap:** 2026-11-21 03:58:00 UTC
- **Wrapped:** 2026-11-21 03:58:01 UTC

## Summary
Audited all 67 plan docs older than today (28 in docs/plans, 39 in docs/staged) with eight read-only agents, then moved 6 to docs/completed and 4 to docs/plans, and corrected about 35 stale plan-state blocks. Ran /decide-review on six open decisions (all ruled), then ran a Du-down job wave: six jobs built or analysed and merged to master, J-3208 blocked, J-3779 stopped and released so Du could be started.

## Decisions
- D-0991 cat_hole (travis): accept all five proposals; Phase 1 gap build is go, one never-blockable gap, no look-pool mention, mice unchanged, draught 0.015/+0.015 kept as guesses.
- D-0992 capacity_to_commit (travis): a unit the value does not carry is a real contradiction; the J-3130 hand_labels rule stands (15 of 24).
- D-0993 train_courier_cargo_ids (travis): option (d), keep 0.5/0.3/0.2 and design a non-circular usage metric first. New defeater recorded.
- D-0994 drawing_hand (travis): the founder answered "fastrack, implement today" with no per-call choice. The ruling text records the fast-track and keeps the proposed three calls (second slot in the composition period; gemma4:12b grades; 3 renders a day, queue depth 2). The founder should confirm or amend those three calls.
- D-0996 prompt_registry (travis): release only chapters 994e2ead and c8f88b32 by D-0638's procedure. NOT yet executed.
- D-0999 fragment_carries_the_string (travis): hold SOUND_COORD_MATCH off until strings_and_sheets Object A gives real onset/peak/tail.
- D-0676 (travis): re-ruled retire after reopen, because the J-3862 phase 0 result met its own defeater; t5_conversational_world_grading_design retired and archived. New defeater: revisit if a later cluster census finds a qualifying cluster. Note: reopen has no --session flag, so that one call logged a warning.

## Builds
All merged to master by worktree_dispatch merge-back (ff8391ed lane2_the_witness, 0a724b02 identity_estate, 9c87a583 emotion_rethink):
- J-3554 (F-5540): metaphor_leak in scripts/lane2_grounded_std.py computes over non-flag arms; scripts/lab_metaphor_union.py labels flag-arm verdicts. Spawned J-4872 (gated on 100 rows since boot).
- J-3774 (F-5543): core/lane2_notice_check.py VERSION 4; number flags on 116 items fell 5 to 1, no real flag lost.
- J-3813 (F-5544): core/lane2.py `_names_heard_sound` extends the steady-sound gate, restart-gated. Replay over 3436 ticks flags 2144 (62 percent) against 359 by the old rule.
- J-3334 (F-5546, inferred): blind Claude hand-read of 30 agreed-false rulings, 17 right and 13 wrong. Spawned J-4874 (founder call).
- J-3816 (F-5541): SYMBOL_NODES_GATE_ON_READBACK in core/identity_estate.py, default on; tablet symbol nodes vanish while SYMBOL_READBACK is False.
- J-3824 (F-5542): attempt_emotion_curiosity_shadow wired in core/emotion_curiosity.py and one line in core/orchestrator.py; flag EMOTION_CURIOSITY_SHADOW stays False. Function-size baseline accepted at 1527 lines.
- J-3780 (curiosity_goals_dreams audit) is done; its result is in the findings ledger under that job.

## Fixes
- ROADMAP.md links repointed for the eight moved files; docs/staged/maths_of_mind_atlas.md path updated.
- docs/plans/pursuits.md line 16 got a dated update line (V3_PROMPT = True since 2026-11-16, D-0786).
- docs/plans/channels_programme.md lines 8-9 and 20-21 now say light and smell are live (DELIVER = True, J-2213).

## Findings
- Plan staleness was almost entirely status text: next, gate and phase lines citing jobs and decisions that had since closed. None of the 67 audited plans was dead.
- Moves: archived to docs/completed gauge_rethink, recall_confidence_graded_loss, web_hand_in_world_routes, prompt_manager_p0_provenance_coverage, planning_process_redesign, p0042_system_rewrite_draft_J-3488, t5_conversational_world_grading_design. Promoted to docs/plans web_hand, fragment_carries_the_string, lane2_curiosity, closure_producer.
- closure_producer logs to data/logs/closure_gate.jsonl (43 rows 11-16 to 11-20); its doc's "569 legacy rows" and "rows through 11-18" lines do not match and may be stale. [INFERRED]
- J-3208 cannot start: D-0598 needs the repaired genuine judge (J-2951, still open and deferred); the current judge says true on about 99.6 percent of fires.
- Four plans lacked plan-state blocks and now have them: cat_overhaul_litter_wording_DRAFT, habituation_seed_line_archived, maths_method_hints_levels_10_17_DRAFT, world_shelf_gap_sources_2026-11-18.

## Open
1. D-0996 chapter release (994e2ead, c8f88b32): needs Du down, backup first, undo script, restart window, sanctioned store path. Next: run it before starting Du.
2. J-4874: founder call on the J-3334 hand-read. Its spawned_from wrongly shows F-5545; the true source is F-5546.
3. J-3208 blocked on J-2951; founder to say whether to gate it on J-2951 done.
4. J-3779 released to open after its agent was stopped (falcon3:7b pass done, gemma4:12b pass pending). Re-run when Du is up or in a quiet window; it shares Judge1 :11439.
5. J-3218 was in_progress under another session and was skipped.
6. docs/plans/ramses_second_tier.md is 45 KB against the 40 KB cap. A trimmed copy (35,766 bytes) is at C:/Users/USER/AppData/Local/Temp/claude/0bd8848d43851b5e/87b2b359-1d15-4ead-bdb1-a116b69cd5ee/scratchpad/ramses_second_tier_trimmed.md awaiting founder review.
7. Lint still reports 15 plans over the 40 KB cap and about 16 status-line mismatches that need hand edits. pre_speech_pipeline_latency and t5-related prose were fixed; others remain.
8. D-0994's three calls need founder confirmation.
9. J-4574 (merge the raised-dose cup branch) was not run: nodes/inner_monologue_node.py has other sessions' uncommitted edits.
10. J-3813 test run left a data/_lab/<timestamp> directory after a non-fatal lab_env PermissionError; inspect and remove.

## Warnings
- The P-0115 registry change (DORMANT to SHADOW) was written straight to the shared docs/prompt_registry.jsonl, not via the worktree branch.
- ROADMAP.md carries other sessions' uncommitted edits as well as this session's link fixes.
- Du should be started from the Control Panel, not from a Claude tool (F-0704).
- Starting Du applies everything merged above at his restart; the emotion curiosity arm stays off.

## Pointers
- docs/session_events.jsonl session 70783c85-94e7-4a80-b2ef-eefce151de39 holds this session's tool-call events.
- docs/completed/, docs/plans/, docs/staged/ for the moved plans.
- docs/reviews/J-3334_lane2_agreed_false_hand_label.md and docs/lab/J-3334_lane2_agreed_false_labels.jsonl.
