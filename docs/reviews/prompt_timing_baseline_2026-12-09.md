# Per-prompt model-call timing, baseline before count_limits_off (J-5816)

Regenerate with `python scripts/prompt_timing_report.py --days 7`. Queue wait, item counts and exact
sizes are recorded from J-5816 on, so they are blank here. Du was stopped when this was run.

Window: 7 days to the report run; newest call 2026-12-09 13:14. Sorted by total time. items = median shown/held per site.

| prompt | calls | fail | med_s | p95_s | total_h | med_wait_s | med_chars | max_chars | med_tokens | items |
|---|---|---|---|---|---|---|---|---|---|---|
| (unmapped) __main__:<module> | 6564 | 1711 | 18.7 | 88.0 | 48.4 |  |  |  |  |  |
| P-0102 core.follow_line:_judge | 6467 | 1809 | 14.5 | 78.2 | 39.4 |  |  |  |  |  |
| (unmapped) closure:compose_line | 87 | 4 | 885.4 | 1488.9 | 21.2 |  | 23249 | 26922 | 5891 |  |
| P-0125 core.commitment_ledger:_achieved_shadow | 1472 | 879 | 17.1 | 132.6 | 16.1 |  | 3397 | 12473 | 640 |  |
| P-0038 core.commitment_ledger:_scan_shadow_body | 956 | 5 | 41.0 | 63.1 | 11.5 |  | 30631 | 31109 | 8741 |  |
| (4 prompts, P-0022..) nodes.inner_monologue_node:InnerMonologueNode._think | 1361 | 11 | 17.6 | 52.4 | 8.7 |  | 12707 | 49228 | 3864 |  |
| P-0044 core.follow_line:_gen_json | 4577 | 39 | 3.3 | 24.0 | 8.4 |  | 9314 | 10485 | 2174 |  |
| P-0013 core.node_base:NodeBase.run | 1547 | 10 | 7.6 | 49.6 | 6.9 |  | 3048 | 43689 | 693 |  |
| P-0139 nodes.dream_episode.attempt_collision_scene:_call_prose | 41 | 3 | 504.2 | 1164.6 | 6.2 |  | 1793 | 2453 | 511 |  |
| P-0111 core.lane2:_coherence_check | 488 | 155 | 33.9 | 103.5 | 6.1 |  |  |  |  |  |
| (unmapped) __main__:ask | 230 | 71 | 87.6 | 91.0 | 5.2 |  |  |  |  |  |
| P-0129 core.goal_conflict:sweep | 358 | 116 | 38.1 | 112.8 | 5.0 |  |  |  |  |  |
| P-0104 nodes.subconscious_node:SubconsciousNode._judge_active_imagination_novelty | 460 | 120 | 26.8 | 101.6 | 4.9 |  |  |  |  |  |
| P-0088 core.left_lane:_ask_ground | 264 | 85 | 41.7 | 90.8 | 3.3 |  |  |  |  |  |
| P-0093 core.left_lane:grade_gist_faithfulness | 228 | 3 | 41.1 | 107.4 | 3.2 |  |  |  |  |  |
| P-0098 core.lane2:_ask | 477 | 12 | 16.3 | 64.6 | 2.9 |  |  |  |  |  |
| (2 prompts, P-0096..) core.judge_panel:_curiosity_prefire_ask | 222 | 111 | 46.6 | 88.3 | 2.8 |  |  |  |  |  |
| P-0100 core.pursuits:judge_pending | 528 | 96 | 17.1 | 43.0 | 2.7 |  |  |  |  |  |
| P-0134 core.stand_deed_link:_judge_one | 264 | 102 | 13.7 | 97.9 | 2.3 |  | 1200 | 3962 | 343 |  |
| P-0083 core.peers:compose_letter | 11 | 10 | 698.9 | 1518.8 | 2.1 |  | 106658 | 106658 | 6401 |  |
| P-0120 core.voice_fidelity:_ask | 161 | 31 | 39.0 | 108.2 | 2.0 |  | 2297 | 2945 | 556 |  |
| P-0087 core.left_lane:dispatch | 151 | 62 | 36.7 | 70.9 | 1.8 |  |  |  |  |  |
| P-0131 core.closure_gate:judge | 102 | 57 | 69.7 | 113.8 | 1.8 |  |  |  |  |  |
| (unmapped) _replay_J2831_critic_internal:ask | 559 | 0 | 11.4 | 19.9 | 1.8 |  |  |  | 2036 |  |
| P-0122 core.episodic_buffer_judge:judge_scene | 59 | 12 | 76.7 | 242.7 | 1.6 |  | 3353 | 3512 | 737 |  |
| P-0109 core.lane2:_judge_prior | 122 | 18 | 40.7 | 112.7 | 1.6 |  |  |  |  |  |
| P-0054 nodes.subconscious_node:SubconsciousNode._active_imagination | 272 | 2 | 9.3 | 50.3 | 1.4 |  | 1813 | 2094 | 423 |  |
| P-0126 nodes.consolidation_node:judge_minted_wisdom | 72 | 23 | 64.1 | 128.5 | 1.2 |  |  |  |  |  |
| P-0045 core.reentry_p2:_default_primitives.<locals>._revise | 502 | 0 | 2.2 | 38.0 | 1.1 |  | 1097 | 1714 | 234 |  |
| P-0110 core.lane2:_judge_metaphor | 130 | 29 | 25.3 | 90.2 | 1.1 |  |  |  |  |  |
| P-0072 core.study_note:compose_note | 175 | 0 | 19.7 | 38.0 | 1.1 |  | 7413 | 8418 | 1760 |  |
| P-0039 core.condensed_thought:shadow_tick | 320 | 7 | 7.4 | 25.2 | 1.1 |  | 13414 | 44543 | 3768 |  |
| P-0140 nodes.dream_episode.after_dream_extract:_call_json | 10 | 0 | 437.9 | 710.7 | 1.0 |  | 5958 | 7077 | 1581 |  |
| P-0013 core.node_base:NodeBase._run_best_of_inner.<locals>.one | 308 | 2 | 8.6 | 30.6 | 1.0 |  | 4973 | 6053 | 1155 |  |
| P-0036 core.self_implication:scan_shadow | 99 | 2 | 27.3 | 81.0 | 1.0 |  | 4323 | 4425 | 1034 |  |
| (2 prompts, P-0042..) core.self_interrogation:interrogate | 153 | 31 | 7.2 | 88.8 | 0.9 |  | 1460 | 1612 | 348 |  |
| P-0091 core.left_lane:grade_self_revision_traced | 30 | 3 | 67.0 | 240.3 | 0.9 |  |  |  |  |  |
| (unmapped) __main__:main | 922 | 0 | 2.1 | 3.5 | 0.6 |  |  |  |  |  |
| P-0116 core.commitment_ledger:_second_look | 66 | 10 | 22.9 | 83.1 | 0.6 |  | 1429 | 1457 | 381 |  |
| (2 prompts, P-0096..) core.judge_panel:_ask | 77 | 3 | 13.8 | 77.4 | 0.5 |  |  |  |  |  |
| P-0040 core.competence:CompetenceTracker.run_stability_loop | 117 | 0 | 4.6 | 51.0 | 0.4 |  | 333 | 367 | 91 |  |
| P-0037 core.commitment_ledger:_judge_defeater | 31 | 7 | 41.0 | 112.3 | 0.4 |  |  |  | 1366 |  |
| P-0132 core.done_when:second_call | 66 | 0 | 15.2 | 50.3 | 0.4 |  | 600 | 654 | 162 |  |
| P-0074 core.essay_lesson:_reduce_notes | 87 | 2 | 4.5 | 26.2 | 0.4 |  |  |  | 1226 |  |
| P-0103 core.tension_ledger:_judge_resolution_strict | 48 | 12 | 13.8 | 77.7 | 0.3 |  |  |  |  |  |
| (unmapped) asyncio.tasks:wait_for | 69 | 0 | 14.8 | 24.2 | 0.3 |  | 32394 | 44053 | 6662 |  |
| P-0108 core.social_cognition_shadow:_rule | 46 | 0 | 23.8 | 42.2 | 0.3 |  |  |  |  |  |
| (unmapped) closure:compose_dream | 2 | 0 | 857.0 | 857.0 | 0.3 |  |  |  | 644 |  |
| P-0128 core.goal_offer:_set_down | 20 | 8 | 36.8 | 214.4 | 0.3 |  |  |  |  |  |
| (3 prompts, P-0055..) nodes.subconscious_node:SubconsciousNode._t4_deliberate | 59 | 2 | 9.7 | 63.1 | 0.3 |  | 2079 | 18380 | 444 |  |
| P-0035 core.deliberation:_deliberate_run | 174 | 0 | 2.8 | 15.7 | 0.2 |  |  |  | 381 |  |
| P-0023 nodes.inner_monologue_node:InnerMonologueNode._enter_sleep.<locals>._nm_generate | 72 | 1 | 2.5 | 15.8 | 0.2 |  | 3436 | 3723 | 706 |  |
| P-0107 nodes.dream_node:DreamNode._judge_resolution_shadow | 20 | 7 | 23.7 | 90.8 | 0.2 |  |  |  |  |  |
| P-0141 nodes.dream_episode.after_dream_extract:_call_met | 18 | 7 | 29.8 | 90.6 | 0.1 |  |  |  |  |  |
| P-0063 core.memory_levels:shadow_distill | 140 | 0 | 2.5 | 6.3 | 0.1 |  | 5939 | 8451 | 1125 |  |
| P-0053 nodes.subconscious_node:SubconsciousNode._t2_synthesise | 89 | 0 | 1.7 | 18.5 | 0.1 |  | 966 | 966 | 256 |  |
| P-0046 core.sitting:judge_dwell_release | 16 | 0 | 23.6 | 45.3 | 0.1 |  |  |  | 660 |  |
| P-0099 core.evidence_recall:gather | 156 | 156 | 2.0 | 2.1 | 0.1 |  |  |  |  |  |
| P-0017 core.decomposed_critic:evaluate | 4 | 0 | 77.2 | 87.8 | 0.1 |  |  |  | 941 |  |
| P-0090 core.left_lane:grade_work | 3 | 0 | 111.8 | 113.2 | 0.1 |  |  |  |  |  |
| (2 prompts, P-0075..) core.essay_lesson:_compose_once | 20 | 0 | 7.3 | 27.1 | 0.1 |  |  |  | 761 |  |
| (unmapped) asyncio.events:Handle._run | 3 | 3 | 90.7 | 90.8 | 0.1 |  | 1746 | 1746 |  |  |
| P-0029 nodes.inner_monologue_node:InnerMonologueNode._author | 12 | 0 | 13.4 | 27.0 | 0.0 |  | 9868 | 9878 | 1076 |  |
| P-0024 nodes.inner_monologue_node:InnerMonologueNode._solve_attempt | 21 | 0 | 7.1 | 15.0 | 0.0 |  |  |  | 120 |  |
| P-0092 core.left_lane:_ask_integration_judge | 2 | 0 | 129.5 | 129.5 | 0.0 |  |  |  |  |  |
| P-0158 core.teacher:_grade | 10 | 0 | 15.5 | 33.3 | 0.0 |  | 1073 | 1139 | 296 |  |
| P-0066 core.grounded_learning:consolidate | 21 | 10 | 5.4 | 27.0 | 0.0 |  | 26081 | 27681 | 5497 |  |
| P-0150 core.reply_commitment_scan:_via_ledger.<locals>._cj | 4 | 0 | 39.7 | 61.6 | 0.0 |  |  |  | 8677 |  |
| P-0064 core.memory_levels:drift_shadow | 85 | 0 | 1.5 | 3.5 | 0.0 |  | 1019 | 1313 | 228 |  |
| P-0048 core.narrative_quality:score_llm | 30 | 0 | 2.5 | 17.1 | 0.0 |  | 2083 | 2192 | 508 |  |
| P-0080 core.librarian:subjects_for | 4 | 2 | 46.7 | 61.2 | 0.0 |  | 411 | 411 | 122 |  |
| P-0049 core.curiosity_worth:grade | 55 | 0 | 1.7 | 4.8 | 0.0 |  | 1675 | 1682 | 397 |  |
| P-0127 nodes.inner_monologue_node:InnerMonologueNode._rate_drill_item | 20 | 0 | 0.8 | 22.1 | 0.0 |  |  |  | 129 |  |
| P-0050 core.curiosity_queue:transform_and_seed | 10 | 0 | 2.9 | 41.9 | 0.0 |  | 1167 | 1179 | 274 |  |
| P-0068 core.journal:write_entry | 4 | 0 | 17.2 | 20.6 | 0.0 |  |  |  | 1426 |  |
| P-0073 core.study_note:_revise | 2 | 0 | 25.4 | 25.4 | 0.0 |  |  |  | 1297 |  |
| P-0089 core.left_lane:grade_essay | 5 | 5 | 0.6 | 41.5 | 0.0 |  |  |  |  |  |
| P-0051 core.refinery:refine | 9 | 0 | 1.5 | 19.0 | 0.0 |  |  |  | 448 |  |
| P-0014 core.guidance_learning:capture_shadow | 3 | 0 | 7.4 | 20.4 | 0.0 |  |  |  | 859 |  |
| (2 prompts, P-0070..) core.journal_rollup:_author | 2 | 0 | 26.5 | 26.5 | 0.0 |  |  |  | 621 |  |
| (unmapped) core.teacher:_answer_disputes | 2 | 0 | 17.4 | 17.4 | 0.0 |  | 1581 | 1581 | 379 |  |
| P-0060 nodes.subconscious_node:SubconsciousNode._synthesise_theme_ex | 4 | 0 | 3.2 | 21.1 | 0.0 |  |  |  | 236 |  |
| P-0059 nodes.subconscious_node:SubconsciousNode._t5_compile | 2 | 0 | 22.2 | 22.2 | 0.0 |  |  |  | 2358 |  |
| P-0160 core.teacher:_report | 1 | 0 | 20.2 | 20.2 | 0.0 |  | 3196 | 3196 | 709 |  |
| P-0106 core.guidance_behavior_judge:sweep | 8 | 2 | 2.1 | 3.2 | 0.0 |  |  |  |  |  |
| P-0015 core.self_implication:scan_conversation_shadow | 6 | 0 | 2.1 | 3.1 | 0.0 |  | 3447 | 3447 | 872 |  |
| P-0077 core.essay_lesson:self_predict | 5 | 0 | 0.9 | 6.4 | 0.0 |  |  |  | 1311 |  |
| (unmapped) __main__:_epoch_synthesise | 2 | 0 | 1.8 | 1.8 | 0.0 |  | 4639 | 4639 | 1095 |  |
| P-0018 core.guidance_learning:_classify | 3 | 0 | 0.4 | 0.6 | 0.0 |  |  |  | 152 |  |

Rows labelled `__main__` are calls whose caller label is a launcher or a script; they cannot be tied to a prompt.

## Count limits (J-5816): switch `count_limits_off`, on from 2026-12-09

**Removed** (the builder already holds the list): Executive left-off 5, session 4, memories 6; Reflection left-off 5,
dreams 2, intentions 3; Recall current exchange 4; dream previous-scene symbols 3 and waking preoccupations 6; night
day-world 6 and unfinished intentions 3; known-procedures names 5 (13 held today); voice commitments 6 (P-0021, DEAD).

**Removed later the same day** (J-5836, D-1389..D-1391, same switch): the 2 tensions / 2 dissonances per saved cycle summary
(a single cycle over the :11441 budget now goes whole to the hot lane), the 3 earned loves, and the world-narration limits on
room clauses, weeds, fungi, books carried and witnessed events. Where the lists below still name these, this note replaces them.

**Kept because lifting could pass the lane window** (chars; lane cap is tokens x 3):
- Grounded learning newest 3 study notes: prompt is already 26-28k, over the 12.3k cap of :11441.
- Consolidation last 20 cycles, and the 2 tensions / 2 dissonances per saved cycle summary: 10.2-10.7k of 12.3k.
- Subconscious T2 last 3 resolution attempts: 1k today, list grows without bound, :11441.
- Left lane additive/replacing: 6 cluster samples, 40 "already true": raw HTTP judge, no over-budget warning.
- Chapter naming sample (3 earliest, 3 heaviest, 2 last): cluster size unbounded, no multi-call path.
- Lane 2 coherence last 6 facts: has its own character budget.

**Per-prompt questions** (retrieval or design, no natural "all"): founder memories top 3 (cycle) and 2 (idle);
idle-thought and authoring recalls k=5/10, peer thread 2; essay notes top 12; night material SQL 8/3/2; T2/T4 world
material 6; T4 self material 14; curiosity theme window 10; Episodic immediate exchange 2; Reflection inner thoughts 2;
follow-line offered items; dream loose-thing and tension shares; self-mirror top 8 words; world narration (mantel 10,
weeds 2-3, fungi 3, room clauses 3).

**Behaviour, not size** (left alone): caps on what a model's reply may add (questions 3, tensions 3, symbols 4,
sections 4, parts 4, key facts), rate limits, per-tick batch sizes. Refinery cluster selection not touched.

The inventory comes from an AST census plus searches for named constants; a limit held in a variable can be missed.
