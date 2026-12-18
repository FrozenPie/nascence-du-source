# Job-run waves 4 to 11: 40-odd branches merged, Du running pre-merge code until next restart

## Session timing
- **Session started:** 2026-11-26 03:05:14 UTC
- **Last message before wrap:** 2026-11-26 10:39:36 UTC
- **Wrapped:** 2026-11-26 10:39:38 UTC

## Continue with
Goal: finish the 2026-11-26 job-run campaign (founder said "as many waves as possible until 8am") and get the merged code live. First action: run `python C:/Users/USER/.claude/skills/job-queue/job_queue.py list` and check which wave 6/7/8/10/11 agents have since reported (see Open 1); merge any finished build branches with `worktree_dispatch.py merge-back --key <JOB> --scratch-root <scratchpad>` and re-run the four rule checks. Do NOT re-dispatch jobs listed under Open 1 (their agents may still be running), and do NOT restart Du unless Travis asks (he started him himself at 22:50 NZDT; everything merged since is restart-gated).

## Summary
Du was started by Travis at 22:50 NZDT. This session merged the six wave 4 branches and then waves 5 to 11 as they reported (about 35 branches, all green on compile, cut census, size ratchet and prompt registry), dispatched roughly 60 agents across waves 5 to 11, and recorded dozens of findings and about 15 new founder decisions. Nothing is live in Du until his next restart; every behaviour change is flag-gated default OFF or restart-gated.

## Decisions
No decision was ruled by Claude or recorded as the founder's. Opened by agents (all need Travis): D-1058 (two live model-read cuts: `nodes/inner_monologue_node.py:3686`, `core/essay_lesson.py:565`), D-1059 (repeat-look rule in `find_object_at`), D-1060 (should lane 2 metric 2 read invention_flag_v2), D-1061 (narrow the self-question gate on bare 渡), D-1062 (standing aim in book-choice bag; escape() text), D-1064 (seat for curiosity write-ahead: CPU 24k hub, hot lane gaps, or drop), D-1065 (Ramses :11438 lock-wait defeater of D-1019 fired), D-1066 (witness wonder repetition, recommends build nothing, replay first), D-1067 (revisit D-0783: single drive leads 93-100% of climate lines), D-1072 (schema-failing but parse-valid state file: reject for .prev or log only), D-1073 (directive following), D-1074 (P-0104 retire / stronger judge / mechanical check), D-1075 (memo-fed thoughts reuse openers), D-1076 (Butlin follow-up scope). D-0998 was reopened (manifest false-ORPHANED 28%). Earlier waiting: D-1044, D-1046, D-1047, D-1048, D-0904, D-0985 (ruled, not a hold).

## Builds
All merged to master, each with a regression test, restart-gated, flags default OFF unless noted.
- Wave 4: J-4885 (`[tick-cost]` marks in `core/sensorium.py`), J-4512 (bare Entity line removed in 4 nodes), J-4901 (`core/world_state_gate.py`, `NASCENCE_WORLD_STATE_GATE`), J-4973 (`core/sleep_task_probe.py`, observe-only, on by default), J-4160 (study-note `_NOTE_SYS` reworded; A/B script and data), J-4424 (`scripts/think_equivalence.py` harness, F-5732).
- Wave 5: J-4927 (code hand coupling, `core/monoculture.workshop_share`), J-4126 (`core/emotion_prior_clean.py`, `NASCENCE_EMOTION_PRIOR_CLEAN`), J-5000 (glass vs wood in `world_substrate`; D-1059 for repeat decay), J-5001 (`NASCENCE_ESSAY_STUDY_SEEDED_WALK`), J-4970 (`COMMON_GROUND_LLM`, P-0142 dormant), J-4955/J-4956 (study titles stored whole), J-5003/4/5 (`NASCENCE_INGRESS_*` six flags), J-4998 (code hand leftovers, no flag).
- Waves 6 to 9: J-5007 (wrist tick_error rows), J-4465 (`scripts/d0509_baseline_read.py`), J-4582/J-3121 (lane 2 sun claims; HUD card), J-4919 and J-5034/5/6 (MoE benchmark scripts and banks), J-5018 (`NASCENCE_LINGER_SKIP_CYCLED`), J-5032 (`to_bed`/`wake` use `_save_now`; `_load` warns on populated state), J-5028 (dead clip helpers deleted), J-5029 (arousal carried shadow, shadow only), J-5038 (`NASCENCE_ESSAY_SHORT_TITLE_PHRASE`), J-4522 (P-0042 `_SYSTEM` Candidate B, restart-gated, no flag), J-4494 (cat tom visit shape, hot flag `cat_tom_visit_shape`), J-4878 (`TIDELINE_FIELD_TERM`), J-3827 (`NASCENCE_GL_SOURCE_WORD`), J-4113 (`NASCENCE_ROLE_PHRASE_CAPTURE`), J-4504 (`NASCENCE_DEEPMEM_MEMO_ONLY`), J-4654 (frontier `_LOCK`; `FOLLOW_LINE_OFFLOAD`), J-4718/J-4719 (`NASCENCE_STATE_VALIDATE`, `STATE_SHA`, `STATE_XLOCK`; `store_persist._lock_for` now returns `_PathLock`), J-5041 (`NASCENCE_CAPTURE_IDLE_SYSTEM_TEXT`, `_think` 3596 to 3597, accepted in baseline), J-5042 (du_pulse prune flag removed; without-idiom filter), J-5046 (NUL-line detection), J-5047 (`memory_edges` tolerant read), J-5006 (tests only).

## Fixes
`scripts/du_pulse.py` no longer flags the retired 3,500 cap (`skills/du-pulse/SKILL.md` line 23 still mentions it). `core/memory_edges.py` `co_recall_status` skips NUL-damaged lines. Two moved-aside untracked files in the scratchpad: `d0509_baseline_read.moved_aside.py` and `arousal_carried_affect_build.moved_aside.md` (the merged versions replaced them).

## Findings
Key results (full list in `findings_log.py`, F-5718 to F-5806): F-5733 scene prompt has no world-state stream; F-5737 arousal correlation does not replicate (r=+0.081, N=108); F-5736 jsondu 0b items need founder scoping; F-5740 v2 invention rate 2.5% vs 19.9%; F-5751/F-5793 night.asleep lost to the 120 s save throttle (fixed by J-5032, restart-gated); F-5764 walked vs cosine cross notes (walk 1 of 87 same-book vs 65% for cosine; recommend turning on the walk flag); F-5782 D-0634 99% defeater met; F-5792/F-5796 live data has one NUL-damaged row each in `co_recall_ledger.jsonl` line 184858 and `geometry_tuples.jsonl` line 209822 (unrecoverable; repair is a founder call, Du down); F-5804 manifest has 8 of 29 false ORPHANED; F-5805 UDMS cap prereg; F-5806 freight usage metric is topic-circular.

## Open
1. In flight when wrapped (check before re-dispatching): J-5025 and J-4167 (wave 6 agent), J-2673 and J-4446 (wave 7), J-3442 (Ramses mixtral refinery run, hours, resumable), J-3083/J-4035 (deferred, need a quiet hub), prompt labs J-2900/J-4031/J-4139/J-4135 (wave 7 agent a8f0e60c7ab4fe606), J-4518/J-4519 gemma second-reader runs on :11439 (processes run_J-4518.py / run_J-4519.py in the scratchpad; score with score_J-4518.py / score_J-4519.py when done; model labels, not Travis's). Next action: `ListAgents` or `job_queue.py list`.
2. Founder decisions above: bundle them for a `/decide-review`.
3. Spawned follow-ups, not yet dispatched: J-5030 closed; J-5040 (quote-anchored grader after J-4522 restart), J-5033 (P1+P2 MoE run, Du down), J-5037 (offline hub replay), J-5048 (slow ticks vs scans), J-5049 (worth-judge rerun, Du stopped), J-5050/J-5051 (hands logs, manifest cleanup), J-5052 (UDMS rescore lab), J-5053 (freight metric).
4. Restart: Travis decides when. Suggested flags to consider turning on: `NASCENCE_ESSAY_STUDY_SEEDED_WALK` (F-5764), `NASCENCE_ROLE_PHRASE_CAPTURE` (J-3349 replay), `NASCENCE_CAPTURE_IDLE_SYSTEM_TEXT` (J-4899 capture). After restart check `data/nascence.log` for "non-empty state" (J-5032 rebinder hunt) and `PROMPT OVER BUDGET`.
5. Needs a Du-down window: J-4464, J-2555 (384-d embed barred, F-5697), J-4463 (judge lane busy), J-4517 rerun, J-5033.
6. Founder-only items: J-4733/J-4734 scoping, code hand 3/day cap and queue depth, J-4983 (needs non-Claude or Travis), J-4688, J-4721 (15 hand-judged picks), repair of the two NUL rows.

## Warnings
- Du has NOT been restarted since 22:50; all merged code is inert until he is. Do not restart him without Travis.
- Others' uncommitted edits sit in the shared tree: `CLAUDE.md`, `scripts/session_digest.py`, `public_repo`, ledgers. Commit only by explicit path; never `git add` ledgers; no stash/reset/checkout/restore/clean.
- The J-4518/J-4519 runs call :11439 (gist-faithfulness hub) one call at a time; J-4463 earlier showed :11440 saturates easily, so keep lab load off the live judge lane.
- `life_smoke.py` has 5 failures on clean HEAD as well (not from this session's merges).
- Agent hand-backs are model output; every "closed" above was spot-checked only for the merges, not re-run for the analyses.

## Pointers
- `C:\Users\USER\AppData\Local\Temp\claude\5064a0b69b9239f7\3de4efee-d473-48d2-930a-cf5bb8632b96\scratchpad\wave_agent_brief.md` (the shared prompt for waves 6 to 11)
- `docs/staged/arousal_carried_affect_build.md`
- `docs/staged/witness_wonder_repetition_redesign.md`
- `docs/reviews/executive_speaker_boundary_options_J-4527.md`
- `docs/reviews/think_equivalence_coverage.md`
- `docs/lab/J-4689_data/`
- `C:/UDMS/docs/audits/udms_history_cap_rescore_prereg_2026-11-26.md`

## Update after wrap (2026-11-27, same session)
A decide-review ran after this handoff was written: all 27 open decisions (D-0998 through D-1078) are now RULED by Travis, so the decision list in "Decisions" and Open 2 above is stale. Rulings that create work: D-1066 option B (build the wonder re-ask, J-5061), D-1075 (cap memo feeds, J-5062), D-1061 (narrow estate-ask gate), D-1062 (aim out of book choice, boredom stages branch; flags OFF), D-1046/D-1049 (wrist re-ask counts thoughts, no delivery while asleep), D-1048 (cross-note cap own/3, relabel under 30 own notes, refuse under 6), D-1058 (pass both cuts whole), D-1064 (write-ahead on hot lane in idle gaps), D-1065 (run MoE P1 with Du down, J-5033), D-1068..D-1071 (estate method: cold ledgers at 30 days, agent drops plain ideas, build plan_state move, leave big maps cold), D-1076 (score plus benchmark; any download still needs per-download permission), D-1077 (second family or mixtral veto for key resolves, J-5054 checks). Not yet built from these rulings: the code edits for D-1046/1049, D-1048, D-1058, D-1061, D-1062, D-1064 and the estate-method tools; J-5051 (manifest filter) is spawned. Ledger .jsonl files are still uncommitted by design.
