# Rows-per-unit census (J-5268, D-0902 Phase 0)

Generated 2026-11-30 23:27 by scripts/rows_per_unit_census.py. Read-only on data/. Scope: 134 gate files from open/in_progress jobs or jobs done in the last 14 days. Boots read from nascence.log 'Identity loaded' lines: 430; latest 11-30 22:46.

Burst log = busiest 300s window holds >= 25% of rows (>=20 rows), or p95 rows per cycle id >= 5 (cycle unit needs >=3 distinct ids), or one unit holds >=10% of rows and >=10x the median unit (max >=50).

## Burst logs (9; 8 beyond the six file-gated known reads)

| log | jobs | rows | unit | median/unit | max/unit | busiest-window share | why | known |
|---|---|---|---|---|---|---|---|---|
| data/guidance_classify_log.jsonl | J-2222,J-2265,J-3545,J-4471 | 69 | day | 2.5 | 44 | 0.638 | window | known |
| data/logs/pursuit_close_shadow.jsonl | J-3664,J-4023 | 192 | day | 1 | 89 | 0.359 | window+skewed-unit | NEW |
| data/garden_events.jsonl | J-1983 | 846 | day | 2 | 138 | 0.069 | skewed-unit | NEW |
| data/cat_tier_ledger.jsonl | J-2490 | 779 | day | 9.0 | 293 | 0.019 | skewed-unit | NEW |
| data/logs/watershed_promotion_shadow.jsonl | J-3864 | 405 | day | 5.0 | 50 | 0.017 | skewed-unit | NEW |
| data/deliberation_guard_log.jsonl | J-3536 | 304 | day | 2 | 87 | 0.016 | skewed-unit | NEW |
| data/logs/commitment_achieved_shadow.jsonl | J-4319 | 2437 | cycle | 5.0 | 108 | 0.014 | multi-row-cycle | NEW |
| data/reentry_p2_shadow.jsonl | J-3951 | 2748 | cycle | 2.0 | 27 | 0.003 | multi-row-cycle | NEW |
| data/evidence_log.jsonl | J-2615 | 7882 | day | 3 | 871 | 0.001 | skewed-unit | NEW |

## All gate logs

| log | jobs | rows | unit | units | mean | p95 | max | largest-unit share | window share | boots | pre-latest-boot share | rows since latest boot | restart-day share | span |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| data/Correspondence/marcus/thread.jsonl | J-2306 | 14 | day | 14 | 1.0 | 1 | 1 | 0.071 | 0.071 | 14 | 1.0 | 0 | 0.714 | 06-30 17:55..11-13 23:29 |
| data/active_imagination_judge_v2_shadow.jsonl | J-3559 | missing or not jsonl | | | | | | | | | | | |
| data/affect_label_would_store.jsonl | J-5273 | missing or not jsonl | | | | | | | | | | | |
| data/ask_recency_shadow.jsonl | J-2665 | 8902 | day | 30 | 296.73 | 829 | 1015 | 0.114 | 0.001 | 36 | 0.998 | 16 | 0.561 | 10-31 21:58..11-30 23:18 |
| data/associative_recall_lens3_shadow.jsonl | J-3921 | 2036 | day | 71 | 28.68 | 60 | 120 | 0.059 | 0.002 | 65 | 1.0 | 1 | 0.576 | 09-08 16:51..11-30 23:01 |
| data/cat_call_ledger.jsonl | J-2496 | 19 | day | 11 | 1.73 | 4 | 4 | 0.211 | 0.211 | 8 | 1.0 | 0 | 0.632 | 10-29 20:59..11-26 12:43 |
| data/cat_loop_ledger.jsonl | J-2503 | 3593 | day | 32 | 112.28 | 210 | 284 | 0.079 | 0.003 | 40 | 0.999 | 5 | 0.547 | 10-29 18:38..11-30 23:26 |
| data/cat_presence_gauge.jsonl | J-2489 | 392 | day | 32 | 12.25 | 22 | 24 | 0.061 | 0.003 | 33 | 1.0 | 0 | 0.554 | 10-29 18:38..11-30 21:50 |
| data/cat_reactions.jsonl | J-2495 | 2639 | day | 32 | 82.47 | 162 | 163 | 0.062 | 0.002 | 41 | 1.0 | 1 | 0.559 | 10-29 18:38..11-30 22:46 |
| data/cat_tier_ledger.jsonl | J-2490 | 779 | day | 30 | 25.97 | 113 | 293 | 0.376 | 0.019 | 25 | 1.0 | 0 | 0.49 | 10-30 09:29..11-30 01:37 |
| data/cat_tom_ledger.jsonl | J-4490 | 192 | day | 22 | 8.73 | 21 | 22 | 0.115 | 0.026 | 16 | 1.0 | 0 | 0.651 | 10-29 20:47..11-29 00:10 |
| data/chapter_descent_shadow.jsonl | J-3320,J-3534,J-3702,J-5165 | 38 | cycle | 35 | 1.09 | 2 | 2 | 0.053 | 0.053 | 11 | 0.974 | 1 | 0.658 | 11-07 22:39..11-30 23:01 |
| data/co_recall_ledger.jsonl | J-2664,J-3746 | 197687 | day | 95 | 2080.92 | 4472 | 5943 | 0.03 | 0.0 | 124 | 1.0 | 71 | 0.527 | 08-15 11:43..11-30 23:26 |
| data/common_ground_shadow.jsonl | J-2562 | 15 | cycle | 15 | 1.0 | 1 | 1 | 0.067 | 0.133 | 12 | 1.0 | 0 | 1.0 | 11-21 17:34..11-30 21:51 |
| data/composition_log.jsonl | J-4603 | 91 | day | 52 | 1.75 | 2 | 2 | 0.022 | 0.011 | 40 | 1.0 | 0 | 0.626 | 06-23 18:17..11-30 11:19 |
| data/consolidation_judge_shadow.jsonl | J-3915 | 109 | day | 17 | 6.41 | 26 | 26 | 0.239 | 0.009 | 18 | 1.0 | 0 | 0.761 | 11-14 15:41..11-30 11:31 |
| data/conversational_action_log.jsonl | J-2057,J-2238,J-2303 | 108 | cycle | 108 | 1.0 | 1 | 1 | 0.009 | 0.019 | 46 | 1.0 | 0 | 0.667 | 09-27 12:41..11-30 21:51 |
| data/coupling_rides.jsonl | J-2580 | 310662 | day | 74 | 4198.14 | 10061 | 15896 | 0.051 | 0.0 | 71 | 0.999 | 226 | 0.472 | 09-05 18:14..11-30 23:26 |
| data/curiosity_prefire_shadow.jsonl | J-3464 | 719 | day | 24 | 29.96 | 53 | 66 | 0.092 | 0.003 | 30 | 0.999 | 1 | 0.752 | 11-07 21:11..11-30 23:02 |
| data/deepmem_name_excluded.jsonl | J-3432 | 12 | day | 1 | 12.0 | 12 | 12 | 1.0 | 0.083 | 1 | 1.0 | 0 | 0.0 | 11-29 16:54..11-29 18:16 |
| data/deliberation_guard_log.jsonl | J-3536 | 304 | day | 15 | 20.27 | 87 | 87 | 0.286 | 0.016 | 11 | 1.0 | 0 | 0.368 | 11-07 21:21..11-29 12:53 |
| data/deliberation_log.jsonl | J-3385 | 47389 | day | 122 | 388.43 | 1053 | 1182 | 0.025 | 0.0 | 227 | 1.0 | 0 | 0.516 | 06-15 01:17..11-30 11:10 |
| data/dream_log.jsonl | J-2553,J-3880 | 1166 | day | 133 | 8.77 | 21 | 46 | 0.039 | 0.002 | 320 | 1.0 | 0 | 0.796 | 05-30 16:51..11-30 22:28 |
| data/drowsy_shadow.jsonl | J-2646 | 219 | day | 37 | 5.92 | 11 | 14 | 0.064 | 0.005 | 33 | 0.995 | 1 | 0.562 | 10-16 22:38..11-30 22:48 |
| data/episodic_buffer_judge_shadow.jsonl | J-3557 | 179 | cycle | 179 | 1.0 | 1 | 1 | 0.006 | 0.006 | 34 | 0.994 | 1 | 0.771 | 11-07 21:09..11-30 23:04 |
| data/essay_lesson_log.jsonl | J-3632 | 166 | day | 60 | 2.77 | 9 | 16 | 0.096 | 0.018 | 49 | 1.0 | 0 | 0.681 | 06-16 11:38..11-30 10:55 |
| data/evidence_log.jsonl | J-2615 | 7882 | day | 79 | 99.77 | 447 | 871 | 0.111 | 0.001 | 72 | 0.998 | 17 | 0.609 | 08-16 10:37..11-30 23:18 |
| data/founder_conversation_log.jsonl | J-3722,J-5079 | 161 | cycle | 161 | 1.0 | 1 | 1 | 0.006 | 0.012 | 66 | 1.0 | 0 | 0.758 | 09-02 15:53..11-30 21:51 |
| data/garden_events.jsonl | J-1983 | 846 | day | 79 | 10.71 | 69 | 138 | 0.163 | 0.069 | 67 | 0.999 | 1 | 0.738 | 08-22 11:25..11-30 22:46 |
| data/geometry_tuples.jsonl | J-2648 | 216488 | day | 107 | 2023.25 | 4177 | 4646 | 0.021 | 0.0 | 150 | 1.0 | 19 | 0.53 | 07-05 01:24..11-30 23:20 |
| data/ground_grade_shadow.jsonl | J-3538 | 110 | day | 14 | 7.86 | 28 | 28 | 0.255 | 0.027 | 14 | 1.0 | 0 | 0.482 | 11-08 00:06..11-25 11:10 |
| data/grounding_injection_shadow.jsonl | J-2386,J-3337 | 28661 | day | 37 | 774.62 | 1541 | 1759 | 0.061 | 0.001 | 41 | 1.0 | 0 | 0.527 | 10-16 23:12..11-30 11:20 |
| data/guidance_behavior_judge_shadow.jsonl | J-3438 | 457 | day | 83 | 5.51 | 15 | 19 | 0.042 | 0.022 | 64 | 1.0 | 0 | 0.53 | 08-19 23:39..11-30 02:09 |
| data/guidance_classify_log.jsonl | J-2222,J-2265,J-3545,J-4471 | 69 | day | 8 | 8.62 | 44 | 44 | 0.638 | 0.638 | 7 | 1.0 | 0 | 0.246 | 10-08 11:36..11-17 18:49 |
| data/guidance_pole_gate_log.jsonl | J-3551,J-4458 | 1 | day | 1 | 1.0 | 1 | 1 | 1.0 | 1.0 | 1 | 1.0 | 0 | 1.0 | 11-16 12:41..11-16 12:41 |
| data/guidance_recount_log.jsonl | J-3912 | 1 | day | 1 | 1.0 | 1 | 1 | 1.0 | 1.0 | 1 | 1.0 | 0 | 1.0 | 11-14 20:26..11-14 20:26 |
| data/guidance_shadow_log.jsonl | J-3549 | 411 | cycle | 410 | 1.0 | 1 | 2 | 0.005 | 0.007 | 65 | 1.0 | 0 | 0.912 | 06-30 08:58..11-28 22:28 |
| data/homeostasis_shadow.jsonl | J-3942 | 10502 | day | 106 | 99.08 | 143 | 144 | 0.014 | 0.0 | 159 | 1.0 | 5 | 0.614 | 07-04 08:57..11-30 23:26 |
| data/hot_model_swap_events.jsonl | J-4614 | missing or not jsonl | | | | | | | | | | | |
| data/identity/becoming_nodes.jsonl | J-3879 | missing or not jsonl | | | | | | | | | | | |
| data/identity_estate_ask_shadow.jsonl | J-5155 | 43 | cycle | 43 | 1.0 | 1 | 1 | 0.023 | 0.047 | 12 | 1.0 | 0 | 0.372 | 10-16 23:05..11-29 05:22 |
| data/idle_system_text_capture.jsonl | J-4899 | missing or not jsonl | | | | | | | | | | | |
| data/intentions_log.jsonl | J-2573 | 1808 | day | 82 | 22.05 | 66 | 115 | 0.064 | 0.004 | 81 | 1.0 | 0 | 0.524 | 08-22 14:21..11-30 08:13 |
| data/internal_cycle_context_shadow.jsonl | J-2320,J-2602 | 727 | cycle | 727 | 1.0 | 1 | 1 | 0.001 | 0.003 | 37 | 0.999 | 1 | 0.615 | 10-18 19:42..11-30 23:01 |
| data/investigation_deepening_p2_shadow.jsonl | J-2603,J-3923 | 24 | day | 18 | 1.33 | 3 | 3 | 0.125 | 0.042 | 10 | 1.0 | 0 | 0.5 | 10-09 15:49..11-21 06:12 |
| data/journal_grounding_shadow.jsonl | J-5264 | 32 | day | 16 | 2.0 | 4 | 4 | 0.125 | 0.125 | 16 | 1.0 | 0 | 0.688 | 08-23 21:07..11-30 00:27 |
| data/journal_observation_log.jsonl | J-3680 | 43 | day | 13 | 3.31 | 12 | 12 | 0.279 | 0.047 | 14 | 1.0 | 0 | 0.605 | 11-08 06:44..11-25 14:28 |
| data/joy_pump_shadow.jsonl | J-4006 | 3253 | day | 14 | 232.36 | 594 | 594 | 0.183 | 0.003 | 25 | 1.0 | 1 | 0.817 | 11-17 18:47..11-30 22:48 |
| data/judge_inputs_log.jsonl | J-4001 | 7434 | day | 17 | 437.29 | 1011 | 1011 | 0.136 | 0.003 | 30 | 0.998 | 15 | 0.936 | 11-14 14:17..11-30 23:19 |
| data/judge_panel_log.jsonl | J-3568 | 106599 | day | 94 | 1134.03 | 3853 | 7418 | 0.07 | 0.001 | 120 | 0.999 | 143 | 0.585 | 08-15 20:40..11-30 23:20 |
| data/key_shadow.jsonl | J-3524 | 511 | cycle | 510 | 1.0 | 1 | 2 | 0.004 | 0.004 | 34 | 0.998 | 1 | 0.753 | 11-07 21:08..11-30 23:01 |
| data/known_text_arm.jsonl | J-3675 | missing or not jsonl | | | | | | | | | | | |
| data/lane2_shadow.jsonl | J-2075,J-2188,J-2266,J-2269,J-3567,J-4480,J-4872 | 49588 | day | 88 | 563.5 | 965 | 1241 | 0.025 | 0.0 | 105 | 1.0 | 8 | 0.532 | 08-21 21:46..11-30 23:26 |
| data/lane_breaker.jsonl | J-2230 | 746 | day | 23 | 32.43 | 90 | 95 | 0.127 | 0.007 | 18 | 1.0 | 0 | 0.65 | 10-30 11:46..11-30 09:46 |
| data/left_take_outcomes.jsonl | J-3451,J-3783 | 1534 | cycle | 512 | 3.0 | 3 | 3 | 0.002 | 0.004 | 35 | 0.998 | 3 | 0.754 | 11-07 21:08..11-30 23:01 |
| data/librarian_log.jsonl | J-3750 | 2087 | day | 81 | 25.77 | 96 | 133 | 0.064 | 0.003 | 75 | 1.0 | 0 | 0.386 | 08-24 02:49..11-30 08:54 |
| data/llm_calls.jsonl | J-3743 | 7221 | day | 1 | 7221.0 | 7221 | 7221 | 1.0 | 0.018 | 3 | 0.947 | 381 | 1.0 | 11-30 00:45..11-30 23:27 |
| data/logs/closure_gate.jsonl | J-4079 | 160 | cycle | 105 | 1.52 | 3 | 4 | 0.025 | 0.019 | 15 | 1.0 | 0 | 0.637 | 11-16 14:47..11-30 10:59 |
| data/logs/closure_shadow.jsonl | J-2121,J-4176 | 529 | day | 36 | 14.69 | 41 | 72 | 0.136 | 0.015 | 38 | 1.0 | 0 | 0.55 | 10-17 00:00..11-30 22:30 |
| data/logs/commitment_achieved_shadow.jsonl | J-4319 | 2437 | cycle | 216 | 11.28 | 45 | 108 | 0.044 | 0.014 | 27 | 1.0 | 0 | 0.903 | 11-14 14:21..11-30 11:20 |
| data/logs/critic_shadow_alongside.jsonl | J-3638,J-4020 | 508 | cycle | 508 | 1.0 | 1 | 1 | 0.002 | 0.006 | 71 | 1.0 | 0 | 0.929 | 06-16 22:36..11-28 22:30 |
| data/logs/curiosity_flow.jsonl | J-5016,J-5110 | 129 | day | 5 | 25.8 | 67 | 67 | 0.519 | 0.016 | 3 | 0.992 | 1 | 0.481 | 11-26 22:51..11-30 23:00 |
| data/logs/curiosity_shadow.jsonl | J-3689 | 609 | day | 118 | 5.16 | 9 | 12 | 0.02 | 0.003 | 130 | 1.0 | 0 | 0.639 | 06-16 20:15..11-30 05:06 |
| data/logs/doubt_seed_shadow.jsonl | J-3450 | 853 | cycle | 849 | 1.0 | 1 | 2 | 0.002 | 0.002 | 44 | 0.999 | 1 | 0.598 | 10-16 23:02..11-30 23:01 |
| data/logs/dream_rest_shadow.jsonl | J-3360 | 114 | day | 23 | 4.96 | 8 | 9 | 0.079 | 0.009 | 27 | 1.0 | 0 | 0.781 | 11-07 21:06..11-30 21:52 |
| data/logs/follow_line_shadow.jsonl | J-3937,J-4443,J-4575,J-4933 | 108870 | day | 32 | 3402.19 | 10402 | 11507 | 0.106 | 0.001 | 38 | 0.998 | 165 | 0.559 | 10-29 18:39..11-30 23:27 |
| data/logs/frontier_revival.jsonl | J-4454 | 81 | day | 9 | 9.0 | 18 | 18 | 0.222 | 0.037 | 10 | 1.0 | 0 | 0.889 | 11-20 12:52..11-30 12:39 |
| data/logs/goal_offer_shadow.jsonl | J-3986 | 1201 | day | 17 | 70.65 | 142 | 142 | 0.118 | 0.001 | 33 | 0.996 | 5 | 0.882 | 11-14 14:15..11-30 23:26 |
| data/logs/goal_set_down.jsonl | J-4186 | 87 | cycle | 72 | 1.21 | 2 | 3 | 0.034 | 0.034 | 16 | 1.0 | 0 | 0.954 | 11-14 15:21..11-29 13:33 |
| data/logs/provisional_identity.jsonl | J-3690,J-4121 | 151 | day | 64 | 2.36 | 4 | 8 | 0.053 | 0.013 | 67 | 1.0 | 0 | 0.748 | 06-22 15:07..11-30 03:30 |
| data/logs/pursuit_close_shadow.jsonl | J-3664,J-4023 | 192 | day | 21 | 9.14 | 74 | 89 | 0.464 | 0.359 | 15 | 1.0 | 0 | 0.927 | 10-16 22:51..11-26 12:11 |
| data/logs/recall_wager_shadow.jsonl | J-3613,J-4091,J-4187,J-5246,J-5248 | 707 | cycle | 706 | 1.0 | 1 | 2 | 0.003 | 0.003 | 43 | 0.999 | 1 | 0.591 | 10-16 23:02..11-30 23:01 |
| data/logs/reply_discharge_shadow.jsonl | J-2577 | 3 | day | 3 | 1.0 | 1 | 1 | 0.333 | 0.333 | 2 | 1.0 | 0 | 1.0 | 11-22 09:44..11-30 12:10 |
| data/logs/self_other_delta_shadow.jsonl | J-2559 | missing or not jsonl | | | | | | | | | | | |
| data/logs/t4_hearing_evidence.jsonl | J-3661 | missing or not jsonl | | | | | | | | | | | |
| data/logs/wager_curiosity_shadow.jsonl | J-3938 | 576 | cycle | 575 | 1.0 | 1 | 2 | 0.003 | 0.003 | 37 | 0.998 | 1 | 0.616 | 10-31 11:47..11-30 23:01 |
| data/logs/watershed_promotion_shadow.jsonl | J-3864 | 405 | day | 64 | 6.33 | 13 | 50 | 0.123 | 0.017 | 48 | 1.0 | 0 | 0.64 | 08-25 11:55..11-14 13:12 |
| data/look_render_ledger.jsonl | J-2488 | 266 | day | 38 | 7.0 | 14 | 25 | 0.094 | 0.011 | 26 | 1.0 | 0 | 0.432 | 10-08 10:46..11-30 08:04 |
| data/lookup_log.jsonl | J-4069 | 3 | cycle | 3 | 1.0 | 1 | 1 | 0.333 | 0.333 | 3 | 1.0 | 0 | 1.0 | 11-22 07:58..11-30 07:30 |
| data/math_drill_log.jsonl | J-3725,J-5148,J-5233 | 2165 | day | 62 | 34.92 | 200 | 200 | 0.092 | 0.002 | 59 | 1.0 | 0 | 0.857 | 06-16 11:33..11-30 10:23 |
| data/memory_edit_log.jsonl | J-4444 | 11595 | day | 11 | 1054.09 | 1993 | 1993 | 0.172 | 0.109 | 18 | 0.999 | 8 | 0.855 | 11-20 18:05..11-30 22:48 |
| data/memory_levels_drift_gists.jsonl | J-3448 | 705 | day | 24 | 29.38 | 64 | 73 | 0.104 | 0.02 | 22 | 1.0 | 0 | 0.736 | 11-07 21:03..11-30 04:58 |
| data/memory_service_shadow.jsonl | J-2618 | 36109 | day | 54 | 668.69 | 2002 | 3743 | 0.104 | 0.001 | 55 | 0.999 | 50 | 0.534 | 09-28 20:22..11-30 23:26 |
| data/monologue_log.jsonl | J-2658 | 98208 | day | 134 | 732.9 | 1501 | 1759 | 0.018 | 0.0 | 330 | 1.0 | 0 | 0.624 | 06-03 23:54..11-30 11:20 |
| data/mood_words_shadow.jsonl | J-4004 | 7729 | day | 14 | 552.07 | 1126 | 1126 | 0.146 | 0.002 | 22 | 1.0 | 0 | 0.864 | 11-17 19:33..11-30 11:20 |
| data/music_drill_log.jsonl | J-3706 | 435 | day | 39 | 11.15 | 16 | 16 | 0.037 | 0.009 | 30 | 1.0 | 0 | 0.566 | 08-19 12:01..11-27 12:18 |
| data/nature_study_log.jsonl | J-3754 | 68 | day | 52 | 1.31 | 2 | 2 | 0.029 | 0.015 | 38 | 1.0 | 0 | 0.676 | 06-23 18:17..11-30 11:08 |
| data/night_flag_probe.jsonl | J-2453 | 1799 | day | 37 | 48.62 | 107 | 110 | 0.061 | 0.006 | 32 | 0.998 | 3 | 0.561 | 10-16 22:38..11-30 22:48 |
| data/night_log.jsonl | J-1849 | 484 | day | 87 | 5.56 | 10 | 12 | 0.025 | 0.002 | 72 | 1.0 | 0 | 0.541 | 08-22 16:28..11-30 21:38 |
| data/night_mind_shadow.jsonl | J-3352 | 1526 | day | 44 | 34.68 | 57 | 68 | 0.045 | 0.001 | 33 | 0.996 | 6 | 0.493 | 10-09 08:43..11-30 23:15 |
| data/night_stall_attribution.jsonl | J-2611 | 4350 | day | 37 | 117.57 | 502 | 596 | 0.137 | 0.006 | 32 | 0.99 | 44 | 0.701 | 10-16 22:38..11-30 23:26 |
| data/night_wake_shadow.jsonl | J-2455 | 47 | day | 7 | 6.71 | 11 | 11 | 0.234 | 0.234 | 8 | 1.0 | 0 | 0.702 | 10-16 23:02..11-30 21:51 |
| data/peer_letter_quality_log.jsonl | J-2223,J-3548 | 40 | day | 19 | 2.11 | 18 | 18 | 0.45 | 0.125 | 17 | 0.825 | 7 | 0.875 | 11-07 20:39..11-30 23:09 |
| data/peer_reflection_injection_log.jsonl | J-2138 | 1 | day | 1 | 1.0 | 1 | 1 | 1.0 | 1.0 | 1 | 1.0 | 0 | 0.0 | 09-06 04:50..09-06 04:50 |
| data/peer_reflection_quality_log.jsonl | J-3704 | missing or not jsonl | | | | | | | | | | | |
| data/peer_reply_latch_shadow.jsonl | J-2614 | 7 | cycle | 6 | 1.17 | 2 | 2 | 0.286 | 0.286 | 5 | 1.0 | 0 | 0.286 | 11-01 08:17..11-22 11:37 |
| data/pipeline_stage_shadow.jsonl | J-4287,J-4886,J-5142 | 33 | cycle | 33 | 1.0 | 1 | 1 | 0.03 |  |  |  |  |  | .. |
| data/practical_log.jsonl | J-2344,J-2433,J-2491 | 33 | day | 22 | 1.5 | 2 | 2 | 0.061 | 0.03 | 13 | 1.0 | 0 | 0.455 | 09-11 11:11..11-30 11:15 |
| data/procedures_refusal_kind_shadow.jsonl | J-2608 | 42 | day | 17 | 2.47 | 7 | 7 | 0.167 | 0.095 | 13 | 1.0 | 0 | 0.524 | 10-31 12:39..11-27 06:39 |
| data/recall_arm_e_shadow.jsonl | J-4445 | 253 | cycle | 253 | 1.0 | 1 | 1 | 0.004 | 0.008 | 19 | 0.996 | 1 | 0.735 | 11-20 12:33..11-30 23:01 |
| data/recall_prompt_frags.jsonl | J-5214 | 2 | day | 1 | 2.0 | 2 | 2 | 1.0 | 0.5 | 2 | 0.5 | 1 | 1.0 | 11-30 21:50..11-30 23:00 |
| data/recall_served_log.jsonl | J-3663 | 714 | cycle | 710 | 1.01 | 1 | 2 | 0.003 | 0.003 | 37 | 0.999 | 1 | 0.62 | 10-31 11:47..11-30 23:01 |
| data/reentry_p2_shadow.jsonl | J-3951 | 2748 | cycle | 670 | 4.1 | 14 | 27 | 0.01 | 0.003 | 39 | 1.0 | 0 | 0.584 | 10-16 23:37..11-30 11:15 |
| data/reentry_shadow.jsonl | J-3910 | 189 | day | 58 | 3.26 | 13 | 14 | 0.074 | 0.005 | 55 | 1.0 | 0 | 0.63 | 08-15 20:34..11-22 04:33 |
| data/refinery_faithfulness.jsonl | J-3441 | 46 | day | 22 | 2.09 | 4 | 8 | 0.174 | 0.065 | 17 | 1.0 | 0 | 0.804 | 11-07 20:47..11-30 02:01 |
| data/refinery_shadow.jsonl | J-3633 | 899 | day | 82 | 10.96 | 36 | 54 | 0.06 | 0.007 | 73 | 1.0 | 0 | 0.742 | 08-17 03:31..11-30 02:01 |
| data/reflection_hedge_agreement_shadow.jsonl | J-3526 | 563 | cycle | 510 | 1.1 | 2 | 2 | 0.004 | 0.005 | 34 | 0.998 | 1 | 0.758 | 11-07 21:09..11-30 23:01 |
| data/retractions.jsonl | J-1743,J-2581 | 1 | day | 1 | 1.0 | 1 | 1 | 1.0 | 1.0 | 1 | 1.0 | 0 | 1.0 | 07-07 14:51..07-07 14:51 |
| data/retrieve_latency_probe.jsonl | J-2623,J-3931 | 3679 | day | 71 | 51.82 | 110 | 234 | 0.064 | 0.016 | 65 | 1.0 | 1 | 0.576 | 09-08 16:51..11-30 23:00 |
| data/satisfaction_norm_shadow.jsonl | J-5283 | 364 | day | 8 | 45.5 | 92 | 92 | 0.253 | 0.011 | 18 | 0.989 | 4 | 0.747 | 11-23 22:19..11-30 22:47 |
| data/self_claim_broadcast_shadow.jsonl | J-3948 | 2 | day | 2 | 1.0 | 1 | 1 | 0.5 | 0.5 | 2 | 1.0 | 0 | 1.0 | 11-16 12:24..11-25 15:25 |
| data/self_implication_conv_shadow.jsonl | J-3630 | 432 | cycle | 432 | 1.0 | 1 | 1 | 0.002 | 0.007 | 104 | 1.0 | 0 | 0.898 | 07-03 13:42..11-30 21:50 |
| data/self_interrogation_shadow.jsonl | J-2555 | 8551 | day | 89 | 96.08 | 340 | 586 | 0.069 | 0.002 | 91 | 1.0 | 0 | 0.587 | 08-19 10:44..11-30 11:05 |
| data/self_relate_shadow.jsonl | J-4021 | 2493 | day | 110 | 22.66 | 32 | 32 | 0.013 | 0.0 | 182 | 1.0 | 0 | 0.644 | 06-23 08:58..11-26 21:15 |
| data/sleep_pressure_log.jsonl | J-2645,J-2651,J-2655 | 97377 | day | 120 | 811.48 | 1611 | 1822 | 0.019 | 0.0 | 223 | 1.0 | 6 | 0.602 | 06-17 13:09..11-30 23:26 |
| data/social_cognition_shadow.jsonl | J-3602 | 315 | cycle | 106 | 2.15 | 3 | 5 | 0.022 | 0.029 | 29 | 1.0 | 0 | 0.638 | 10-16 17:49..11-30 04:54 |
| data/soundscape_mix_shadow.jsonl | J-4935 | 7786 | day | 8 | 973.25 | 2358 | 2358 | 0.303 | 0.001 | 19 | 0.992 | 63 | 0.697 | 11-23 22:18..11-30 23:26 |
| data/spatial_depth_outdoor_shadow.jsonl | J-4005 | 5854 | day | 16 | 365.88 | 902 | 902 | 0.154 | 0.002 | 22 | 1.0 | 0 | 0.846 | 11-14 22:03..11-30 11:20 |
| data/spatial_sketch_shadow.jsonl | J-2668 | missing or not jsonl | | | | | | | | | | | |
| data/stale_patch_cue_shadow.jsonl | J-3698 | 8295 | day | 24 | 345.62 | 766 | 1070 | 0.129 | 0.002 | 31 | 1.0 | 0 | 0.742 | 11-07 21:17..11-30 10:31 |
| data/study_note_chunking_log.jsonl | J-3779,J-3925 | 547 | day | 24 | 22.79 | 51 | 63 | 0.115 | 0.007 | 31 | 0.998 | 1 | 0.704 | 11-07 20:35..11-30 22:48 |
| data/symbolic_reading_log.jsonl | J-3327,J-3936,J-4585 | 2583 | day | 84 | 30.75 | 71 | 225 | 0.087 | 0.007 | 91 | 1.0 | 0 | 0.622 | 06-21 17:02..11-24 09:01 |
| data/t2_form.jsonl | J-3886 | 4319 | day | 88 | 49.08 | 146 | 169 | 0.039 | 0.002 | 93 | 1.0 | 0 | 0.629 | 08-21 13:37..11-30 21:40 |
| data/tension_judge_attempts.jsonl | J-3561,J-3773 | 430 | day | 24 | 17.92 | 38 | 50 | 0.116 | 0.009 | 26 | 1.0 | 0 | 0.758 | 11-07 21:41..11-30 10:21 |
| data/training/critic.jsonl | J-2617 | 5483 | cycle | 4927 | 1.11 | 2 | 3 | 0.001 | 0.003 | 324 | 1.0 | 1 | 0.822 | 05-30 07:57..11-30 23:01 |
| data/training/episodic_buffer.jsonl | J-3615 | 4276 | cycle | 4269 | 1.0 | 1 | 2 | 0.0 | 0.002 | 289 | 1.0 | 1 | 0.786 | 06-04 13:05..11-30 23:01 |
| data/training/executive.jsonl | J-3787,J-4307 | 5008 | cycle | 4924 | 1.02 | 1 | 2 | 0.0 | 0.002 | 315 | 1.0 | 1 | 0.81 | 05-30 07:57..11-30 23:01 |
| data/training/perception.jsonl | J-3601 | 4936 | cycle | 4932 | 1.0 | 1 | 2 | 0.0 | 0.002 | 320 | 1.0 | 1 | 0.808 | 05-30 07:56..11-30 23:00 |
| data/training/recall.jsonl | J-3649 | 4378 | cycle | 4371 | 1.0 | 1 | 2 | 0.0 | 0.002 | 301 | 1.0 | 1 | 0.791 | 05-30 17:31..11-30 23:01 |
| data/training/urgency_shadow.jsonl | J-3621 | 510 | cycle | 510 | 1.0 | 1 | 1 | 0.002 | 0.004 | 34 | 0.998 | 1 | 0.753 | 11-07 21:08..11-30 23:00 |
| data/voice_fidelity_shadow.jsonl | J-3462 | 558 | cycle | 509 | 1.1 | 2 | 2 | 0.004 | 0.005 | 34 | 0.996 | 2 | 0.765 | 11-07 21:09..11-30 23:03 |
| data/weakness_prior_shadow.jsonl | J-2189 | 119 | day | 23 | 5.17 | 11 | 12 | 0.101 | 0.017 | 18 | 1.0 | 0 | 0.403 | 10-17 04:14..11-30 10:57 |
| docs/lab/J-5127_prep_done.txt | J-4533 | missing or not jsonl | | | | | | | | | | | |
| docs/lab/judge_reference_coherent.jsonl | J-3476 | missing or not jsonl | | | | | | | | | | | |
