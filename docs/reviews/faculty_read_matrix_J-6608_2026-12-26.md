# Faculty read matrix: stores with a writer and no reader (J-6608)

Generated 2026-12-26 11:03 by `scripts/faculty_read_matrix.py` (AST over core/ and nodes/, 598 modules, 0 not parsed). Read-only: nothing was imported, run or opened for writing; live files were only stat-ed.

## What it found

| measure | count |
|---|---|
| stores seen (data files, file patterns, SQL tables) | 707 |
| stores with a writer in core/ or nodes/ | 647 |
| ...with NO reader in core/ or nodes/ | 257 (40%) |
| ...no reader and no unclassified use either | 256 |
| ...no reader, and no other file in core/, nodes/, scripts/ or hud/ even names it | 54 |
| ...no reader found, but another core/nodes module names the file (possible missed reader) | 81 |
| ...read only by the module that writes it | 298 |
| ...read only inside the writing faculty | 321 |
| ...read by a module of another group (faculty or infrastructure) | 69 |
| ...written by one named faculty and read by a different named faculty | 46 |
| stores read but with no writer found (hand-made, written offline, or a writer the AST missed) | 48 |

Writer-without-reader by class: append log 145, shadow log 101, state file 8, sql table 3.

## The matrix

Rows: the faculty that writes. Columns: the faculty that reads. A cell is the number of stores. A store with writers or readers in two faculties is counted in each. The diagonal is a faculty reading its own stores.

| writes \ reads | memory | affect | senses | hands and world | goals and pursuits | reflection | dreams | social | school | self-model | infrastructure and cycle | (no reader) | stores written |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **memory** | 47 | 1 | 2 | 2 | 2 | 3 | 3 | 2 | 3 | 4 | 2 | 45 | 93 |
| **affect** | 1 | 17 | . | 1 | 1 | 1 | 1 | 1 | 1 | 2 | 1 | 11 | 28 |
| **senses** | 2 | . | 21 | 2 | . | 1 | . | 1 | 2 | 1 | 3 | 17 | 40 |
| **hands and world** | 3 | 1 | 1 | 41 | . | 1 | . | . | 1 | . | 2 | 25 | 68 |
| **goals and pursuits** | 3 | 2 | . | 2 | 37 | 1 | 2 | 2 | 1 | 3 | 8 | 28 | 68 |
| **reflection** | 4 | 1 | . | 4 | 3 | 39 | 2 | 3 | 1 | 7 | 7 | 35 | 80 |
| **dreams** | 1 | 2 | . | 1 | 2 | 1 | 23 | 1 | 1 | 2 | 2 | 10 | 33 |
| **social** | 1 | 1 | 1 | 3 | . | . | . | 36 | 1 | 4 | 5 | 29 | 69 |
| **school** | 3 | 1 | 2 | 4 | 2 | 4 | 1 | 2 | 41 | 3 | 2 | 17 | 61 |
| **self-model** | 2 | . | . | 2 | 3 | 3 | 1 | 1 | 1 | 29 | 2 | 10 | 39 |
| **infrastructure and cycle** | 4 | 2 | . | 1 | 2 | 3 | . | 1 | 1 | 1 | 50 | 32 | 87 |

Modules per faculty (rule table `FACULTY_RULES` in the script, first match wins; the full table is `docs/reviews/J-6608_data/module_faculty.tsv`): memory 73, affect 21, senses 42, hands and world 82, goals and pursuits 57, reflection 58, dreams 31, social 56, school 46, self-model 37, infrastructure and cycle 95.

## Stores with a writer and no reader: state files, tables, append logs, then shadow and training logs

`unclassified` = modules that hold the path but whose use the AST could not class. `named elsewhere` = other core/nodes modules whose text contains the file name with no use classed (a comment, or a reader the AST missed: check these by hand before calling the store dead). `offline` = files under scripts/ or hud/ that name the store. `live` = the file in the live data directory (size, last change). Evidence grade for the write: direct (an open/write on the path), helper (followed into a helper's parameter), name (helper not resolved, judged by its name), sql.


### state file (8)

| store | written by (faculty) | writer modules | grade | unclassified | named elsewhere in core/nodes | offline | live |
|---|---|---|---|---|---|---|---|
| `done/*.json` | dreams | achieved_night | helper | - | - | - | - |
| `curiosity_habituation_state.pre_idkey_*.json` | goals and pursuits | curiosity_habituation | direct | - | - | - | - |
| `curiosity_prefire_night/*_*.wait.json` | goals and pursuits | curiosity_prefire | helper | - | - | - | - |
| `follow_line_night/*_*.wait.json` | goals and pursuits | follow_line | name | - | - | - | - |
| `Journal/MOON_.md` | memory | journal_rollup | direct | - | - | none | absent |
| `Journal/SOLSTICE_*.md` | memory | journal_rollup | direct | - | - | - | - |
| `Journal/WEEK_*.md` | memory | journal_rollup | direct | - | - | - | - |
| `guidance_beliefs.pre_J-3157.json` | school | guidance_learning | direct | - | - | 1 | 307.9 KB, 2026-11-14 |

### sql table (3)

| store | written by (faculty) | writer modules | grade | unclassified | named elsewhere in core/nodes | offline | live |
|---|---|---|---|---|---|---|---|
| `sql:world_context` | memory | memory.store, memory_edges | sql | - | experienced_tuple, geometry_census +2 | 10 | - |
| `sql:written_by` | memory | source_record | sql | - | peers, teacher +2 | 4 | - |
| `sql:investigative_episodes` | reflection | epistemic_affordance_advisor | sql | - | - | 2 | - |

### append log (145)

| store | written by (faculty) | writer modules | grade | unclassified | named elsewhere in core/nodes | offline | live |
|---|---|---|---|---|---|---|---|
| `affect_label_would_store.jsonl` | affect | affect_labeling | direct | - | - | 1 | 2.3 KB, 2026-12-25 |
| `affect_labeling_log.jsonl` | affect | affect_labeling | direct | - | - | 1 | 9.6 KB, 2026-12-24 |
| `felt_preamble_log.jsonl` | affect | mood | direct | - | profile, schema +2 | 12 | 15.6 MB, 2026-12-25 |
| `logs/dream_assoc_probe.jsonl` | dreams | dream_probe | direct | - | nodes.dream_node | 4 | 1.5 MB, 2026-12-02 |
| `logs/dream_state.jsonl` | dreams | nodes.dream_node | direct | - | - | 3 | 434.0 KB, 2026-12-25 |
| `night_flag_probe.jsonl` | dreams | night | direct | - | - | 1 | 642.3 KB, 2026-12-25 |
| `night_likelihood.jsonl` | dreams | night_likelihood | helper | - | - | 1 | 399.1 KB, 2026-12-25 |
| `night_likelihood_summary.jsonl` | dreams | night_likelihood | helper | - | - | none | 3.8 KB, 2026-12-25 |
| `night_stall_attribution.jsonl` | dreams | sleep_phase0 | helper | - | - | 5 | 2.3 MB, 2026-12-25 |
| `night_stall_stack_probe.jsonl` | dreams | sleep_phase0 | helper | - | - | none | 3.9 MB, 2026-12-25 |
| `wake_stall_stack_probe.jsonl` | dreams | wake_stall_probe | helper | - | flow_switch | none | 583.1 KB, 2026-12-25 |
| `commitment_holdrate.jsonl` | goals and pursuits | commitment_ledger | direct | - | - | 10 | 81.0 KB, 2026-12-25 |
| `commitment_observed.jsonl` | goals and pursuits | commitment_ledger | direct | - | - | 10 | 728.6 KB, 2026-12-25 |
| `commitment_scan_raw.jsonl` | goals and pursuits | commitment_ledger | helper | - | - | 5 | 9.0 MB, 2026-12-25 |
| `commitment_set_aside.jsonl` | goals and pursuits | stand_aside | direct | - | - | 1 | 246.3 KB, 2026-12-25 |
| `commitment_trials.jsonl` | goals and pursuits | commitment_trials | direct | - | - | 3 | 2.1 KB, 2026-12-06 |
| `concerns_log.jsonl` | goals and pursuits | concerns | direct | - | goal_offer | 5 | 7.5 MB, 2026-12-25 |
| `curiosity_prefire_inputs.jsonl` | goals and pursuits | curiosity_prefire | helper | - | - | none | 353.4 KB, 2026-12-12 |
| `deepmem_front_feed.jsonl` | goals and pursuits | nodes.idle_thought.attempt_deep_memory_question | direct | - | - | none | absent |
| `logs/curiosity_flow.jsonl` | goals and pursuits | curiosity_flow | direct | - | - | none | 1.5 MB, 2026-12-25 |
| `logs/curiosity_writeahead.jsonl` | goals and pursuits | curiosity_writeahead | direct | - | - | none | absent |
| `logs/follow_line_consequence_quota.jsonl` | goals and pursuits | follow_line | direct | - | - | 1 | 780.9 KB, 2026-12-12 |
| `logs/frontier_answered_merge.jsonl` | goals and pursuits | frontier | helper | - | - | 2 | 2.9 KB, 2026-12-24 |
| `logs/frontier_revival.jsonl` | goals and pursuits | frontier | helper | - | - | none | 28.6 KB, 2026-12-25 |
| `logs/goal_origins.jsonl` | goals and pursuits | goal_origin | direct | - | - | 1 | 394.3 KB, 2026-12-25 |
| `twig_log.jsonl` | goals and pursuits | nodes.curiosity_node | direct | - | - | 2 | 851.3 KB, 2026-11-05 |
| `bossyboots_du/app.log` | hands and world | errand_hand | direct | - | - | none | absent |
| `bossyboots_du/errand_log.jsonl` | hands and world | errand_hand | direct | - | - | none | absent |
| `dwell_release.jsonl` | hands and world | sitting | direct | - | - | 9 | 1.1 MB, 2026-12-25 |
| `ignition_log.jsonl` | hands and world | climate_engine | direct | - | homeostasis_causal, ignition_promotion | 9 | 1.0 MB, 2026-12-25 |
| `known_text_arm.jsonl` | hands and world | procedures | direct | - | - | 4 | absent |
| `lane2/build_log.jsonl` | hands and world | object_graph | direct | - | - | 1 | 149.7 KB, 2026-12-25 |
| `logs/deed_vote.jsonl` | hands and world | deed_vote | direct | - | flow_switch | none | 2.9 MB, 2026-12-25 |
| `move_attempts.jsonl` | hands and world | move_attempt | direct | - | - | 1 | absent |
| `procedures_log.jsonl` | hands and world | procedures | direct | - | - | 25 | 145.9 KB, 2026-12-25 |
| `provisions_log.jsonl` | hands and world | provisions | direct | - | cat, profile | 28 | 7.6 KB, 2026-12-24 |
| `shore_events.jsonl` | hands and world | shore_life | helper | - | - | 2 | 6.4 KB, 2026-12-01 |
| `shore_ledger.jsonl` | hands and world | shore_life | helper | nodes.inner_monologue_node | - | 3 | 2.2 KB, 2026-12-23 |
| `supply_log.jsonl` | hands and world | supply | direct | - | - | 6 | 2.2 KB, 2026-12-24 |
| `wandering_log.jsonl` | hands and world | wandering | direct | - | - | 15 | 96.2 MB, 2026-12-25 |
| `wood_events.jsonl` | hands and world | wood_life | helper | - | - | 6 | 962 B, 2026-12-10 |
| `world_manifest_log.jsonl` | hands and world | world_manifest | direct | - | - | 5 | 19.2 MB, 2026-12-25 |
| `answer_kind_log.jsonl` | infrastructure and cycle | answer_kind | direct | - | - | 2 | absent |
| `correlation_log.jsonl` | infrastructure and cycle | orchestrator | direct | - | profile | 4 | 1.7 MB, 2026-12-25 |
| `dux1n/door_timing.jsonl` | infrastructure and cycle | dux1n_door | direct | - | - | none | absent |
| `lane_breaker.jsonl` | infrastructure and cycle | telemetry | direct | - | model_client | 3 | 91.4 KB, 2026-12-25 |
| `llm_json_salvage.jsonl` | infrastructure and cycle | telemetry | direct | - | - | 1 | 58.7 KB, 2026-12-25 |
| `loop_probe_log.jsonl` | infrastructure and cycle | loop_probe | direct | - | - | 6 | 20.8 MB, 2026-12-25 |
| `mapping_census_log.jsonl` | infrastructure and cycle | mapping_census | direct | - | - | 1 | 762 B, 2026-08-29 |
| `observer/judge_verdicts.jsonl` | infrastructure and cycle | observer_sink | direct | - | - | 6 | 3.4 MB, 2026-12-25 |
| `prompt_provenance.jsonl` | infrastructure and cycle | prompt_budget | direct | - | idle_prompt_capture, nodes.idle_thought.after_thought_capture_system_text | 2 | 8.8 MB, 2026-12-25 |
| `role_phrase_capture.jsonl` | infrastructure and cycle | role_phrase_capture | helper | - | - | none | 2.2 MB, 2026-12-25 |
| `steer_edge_log.jsonl` | infrastructure and cycle | steer_edge | direct | - | - | 2 | 774.3 KB, 2026-12-25 |
| `study_events.jsonl` | infrastructure and cycle | study_life | direct | - | - | 16 | 4.1 MB, 2026-12-25 |
| `thought_station_log.jsonl` | infrastructure and cycle | telemetry | direct | - | shore_nest_look_ledger | 16 | 32.5 MB, 2026-12-25 |
| `world_calibration.jsonl` | infrastructure and cycle | buses | direct | - | - | 3 | 1.4 MB, 2026-12-25 |
| `llm_json_parse_fail.jsonl` | infrastructure and cycle; memory | librarian, telemetry | direct | - | - | 5 | 174.8 KB, 2026-12-21 |
| `founder_recall_log.jsonl` | infrastructure and cycle; reflection | orchestrator, nodes.inner_monologue_node | direct | - | profile, recall_served_log | 1 | 3.5 MB, 2026-12-25 |
| `author_grounding_works_excluded.jsonl` | memory | associative_recall | direct | - | - | 1 | 16.0 KB, 2026-12-25 |
| `cycle_fragment_sidecar.jsonl` | memory | cycle_fragment | direct | - | - | none | 888.0 KB, 2026-12-25 |
| `journal_entry_deeds_log.jsonl` | memory | journal | helper | - | - | none | 500.4 KB, 2026-12-24 |
| `memory_edges_stats.jsonl` | memory | memory_edges | direct | - | - | 1 | 163.7 KB, 2026-12-25 |
| `memory_edit_log.jsonl` | memory | memory.edit_log | direct | - | - | 1 | 7.4 MB, 2026-12-25 |
| `memory_levels_row_counts.jsonl` | memory | memory_levels | direct | - | - | 5 | 135.4 KB, 2026-12-25 |
| `noted_insights_matches.jsonl` | memory | noted_insights | helper | - | flow_switch | 1 | 582.3 KB, 2026-12-25 |
| `pool_delta_tidy.jsonl` | memory | memory.store | direct | - | - | 1 | 74.6 KB, 2026-12-25 |
| `prompt_call_provenance.jsonl` | memory | prompt_call_provenance | direct | - | flow_switch | 1 | 5.4 MB, 2026-12-25 |
| `recall_prompt_frags.jsonl` | memory | recall_prompt_frag_log | helper | - | - | 2 | 2.5 MB, 2026-12-25 |
| `recall_provenance_log.jsonl` | memory | recall_provenance | direct | - | - | 3 | 939.9 KB, 2026-12-25 |
| `recall_served_log.jsonl` | memory | recall_served_log | helper | - | orchestrator, profile | 12 | 5.5 MB, 2026-12-25 |
| `retrieval_probe_log.jsonl` | memory | retrieval_probe | direct | - | profile | 8 | 3.6 MB, 2026-12-25 |
| `retrieve_latency_probe.jsonl` | memory | memory.store | direct | - | profile | 11 | 1.7 MB, 2026-12-25 |
| `theta_live.jsonl` | memory | associative_recall | direct | - | - | 1 | 1.4 MB, 2026-12-25 |
| `world_consolidation_log.jsonl` | memory | world_consolidation | direct | - | - | 10 | 31.5 MB, 2026-12-25 |
| `composition_log.jsonl` | reflection | composition | direct | - | - | 5 | 51.2 KB, 2026-12-23 |
| `conflict_trace.jsonl` | reflection | conflict_trace | direct | - | orchestrator | 2 | 3.5 MB, 2026-12-25 |
| `deed_records.jsonl` | reflection | nodes.idle_thought.after_thought_bind | helper | - | flow_switch, nodes.idle_thought.after_thought_ask_back | 6 | 1.7 MB, 2026-12-25 |
| `deliberation_control_log.jsonl` | reflection | deliberation | direct | - | - | 4 | 5.4 MB, 2026-12-09 |
| `deliberation_guard_log.jsonl` | reflection | deliberation | direct | - | - | 2 | 369.0 KB, 2026-12-07 |
| `deliberation_log.jsonl` | reflection | deliberation | direct | - | left_lane, nodes.inner_monologue_node | 29 | 49.1 MB, 2026-12-02 |
| `deliberation_null_log.jsonl` | reflection | deliberation | direct | - | - | 7 | 5.3 KB, 2026-12-08 |
| `deliberation_question_skip_log.jsonl` | reflection | deliberation | direct | - | - | 1 | 194.6 KB, 2026-12-09 |
| `ground_leak_gate.jsonl` | reflection | left_lane | direct | - | - | 4 | 284.7 KB, 2026-12-07 |
| `ground_outcome.jsonl` | reflection | left_lane | direct | - | - | 7 | 568.4 KB, 2026-12-09 |
| `joys_log.jsonl` | reflection | nodes.inner_monologue_node | direct | - | - | 2 | 3.2 MB, 2026-12-25 |
| `judge_inputs_log.jsonl` | reflection | judge_panel | direct | - | - | 9 | 15.2 MB, 2026-12-25 |
| `judge_pending/pending.jsonl` | reflection | unread_judges | direct | - | - | 5 | 90.1 MB, 2026-12-25 |
| `left_classify_log.jsonl` | reflection | left_lane | direct | - | - | none | absent |
| `logs/t4_chain_trace.jsonl` | reflection | nodes.subconscious_node | direct | - | gauge_tension, t4_pe_series | 6 | 583.9 KB, 2026-12-25 |
| `logs/t4_hearing_evidence.jsonl` | reflection | nodes.subconscious_node | helper | - | t4_hearing_evidence | 1 | 37.5 KB, 2026-12-25 |
| `narrative_quality_log.jsonl` | reflection | narrative_quality | direct | - | - | 7 | 1.2 MB, 2026-12-18 |
| `prediction_error_log.jsonl` | reflection | prediction_error | direct | - | - | 20 | 493.2 KB, 2026-12-25 |
| `provenance_log.jsonl` | reflection | epistemic_state | direct | - | recall_wager | 8 | 4.9 MB, 2026-12-25 |
| `provenance_preassess.jsonl` | reflection | epistemic_state | direct | - | orchestrator | 1 | 4.4 MB, 2026-12-25 |
| `reflection_freight_record.jsonl` | reflection | reflection_freight_record | direct | - | flow_switch | 1 | 301.6 KB, 2026-12-18 |
| `seed_capture.jsonl` | reflection | nodes.idle_thought.seed_part_gate | direct | - | - | 1 | 99.3 MB, 2026-12-25 |
| `t2_form.jsonl` | reflection | nodes.subconscious_node | direct | - | - | 2 | 536.8 KB, 2026-12-25 |
| `tension_reopens.jsonl` | reflection | tension_reopen | direct | - | - | none | absent |
| `tensions_archive.jsonl` | reflection | nodes.subconscious_node | direct | - | - | 6 | 26.9 MB, 2026-12-24 |
| `unified_inference_log.jsonl` | reflection | unified_inference | direct | - | profile | 1 | 1.7 MB, 2026-12-25 |
| `deepmem_name_excluded.jsonl` | school | scholar | direct | - | - | 1 | 4.3 KB, 2026-12-12 |
| `drill_self_rating_log.jsonl` | school | drill_self_rating | direct | - | - | 1 | 48.5 KB, 2026-12-25 |
| `essay_lesson_log.jsonl` | school | essay_lesson | direct | - | left_lane | 9 | 214.5 KB, 2026-12-25 |
| `grounded_learning_attempts.jsonl` | school | grounded_learning | direct | - | - | 1 | 122.4 KB, 2026-12-25 |
| `grounded_learning_log.jsonl` | school | grounded_learning | direct | - | - | 2 | 274.0 KB, 2026-12-25 |
| `guidance_classify_log.jsonl` | school | guidance_learning | direct | - | - | 6 | 40.8 KB, 2026-12-25 |
| `guidance_integration_log.jsonl` | school | guidance_learning | direct | - | - | 6 | 8.9 KB, 2026-12-25 |
| `guidance_recount_log.jsonl` | school | guidance_learning | direct | - | - | 1 | 535 B, 2026-11-14 |
| `logs/sentence_reader_live.jsonl` | school | sentence_reader_live | direct | - | flow_switch, sentence_veto | 1 | 4.8 MB, 2026-12-25 |
| `stick_test_log.jsonl` | school | stick_test | direct | - | nodes.inner_monologue_node | 5 | 114.4 KB, 2026-12-25 |
| `study_note_chunking_log.jsonl` | school | study_note | direct | - | - | 4 | 250.3 KB, 2026-12-25 |
| `why_lesson_log.jsonl` | school | nodes.idle_thought.attempt_why_lesson | direct | - | - | none | 89 B, 2026-12-21 |
| `logs/identity_projection_ids.jsonl` | self-model | identity_projection | direct | - | - | 1 | 29.4 KB, 2026-12-25 |
| `logs/self_ask.jsonl` | self-model | self_ask | direct | - | flow_switch | 1 | 1.2 KB, 2026-12-24 |
| `self_mirror_paused.jsonl` | self-model | self_mirror | direct | - | - | none | absent |
| `take_reads_state.jsonl` | self-model | take_reads_state | direct | - | flow_switch | none | 16.6 MB, 2026-12-25 |
| `?/heard.jsonl` | senses | real_ear | direct | - | real_voice | 1 | - |
| `?/looks.jsonl` | senses | real_sight | direct | - | - | none | - |
| `comfort_calls.jsonl` | senses | sensorium | direct | - | thermal_relationship | 1 | 145.9 KB, 2026-12-25 |
| `eye_log.jsonl` | senses | image_eye | direct | - | - | 2 | absent |
| `listening_wake.jsonl` | senses | listening | direct | - | stick_test | 1 | 698 B, 2026-09-10 |
| `look_find_verbs.jsonl` | senses | look_find_verbs | helper | - | flow_switch | none | absent |
| `percepts_by_moment.jsonl` | senses | percept_ledger | direct | - | flow_switch, nodes.idle_thought.after_thought_bind | 2 | 10.0 MB, 2026-12-25 |
| `second_look.jsonl` | senses | second_look | direct | - | flow_switch | 7 | 61.2 MB, 2026-12-25 |
| `ask_back.jsonl` | social | nodes.idle_thought.after_thought_ask_back | direct | - | - | 1 | absent |
| `care_package_log.jsonl` | social | care_package | direct | - | - | 1 | 5.2 KB, 2026-10-12 |
| `cat_found_ledger.jsonl` | social | cat | helper | - | - | 11 | 9.8 KB, 2026-12-24 |
| `cat_hunt_ledger.jsonl` | social | cat | helper | - | - | 12 | 12.1 KB, 2026-12-25 |
| `cat_presence_gauge.jsonl` | social | cat | helper | - | - | 10 | 129.9 KB, 2026-12-25 |
| `cat_seek_ledger.jsonl` | social | cat | helper | - | - | 8 | 72.0 KB, 2026-12-25 |
| `cat_tier_ledger.jsonl` | social | cat | helper | - | - | 11 | 144.4 KB, 2026-12-23 |
| `cat_tom_ledger.jsonl` | social | cat_tom | direct | - | - | 16 | 29.9 KB, 2026-12-25 |
| `companion_actions_log.jsonl` | social | companion | direct | - | - | 5 | 30.6 KB, 2026-12-25 |
| `conversational_action_log.jsonl` | social | conversational_action | direct | - | profile, promised_deed_shadow | 8 | 75.7 KB, 2026-12-25 |
| `critic_replies.jsonl` | social | critic_reply_log | direct | - | - | none | 51.4 KB, 2026-12-25 |
| `letter_held.jsonl` | social | nodes.idle_thought.attempt_letter_in_parts | direct | - | - | 2 | absent |
| `peer_effect.jsonl` | social | peer_metrics | direct | - | - | 4 | 73.4 KB, 2026-12-25 |
| `peer_letter_outcomes.jsonl` | social | peers | helper | - | peer_letter_outcome | none | 1.3 KB, 2026-12-25 |
| `peer_letter_quality_log.jsonl` | social | peers | direct | - | - | 4 | 11.3 KB, 2026-12-25 |
| `peer_picker_log.jsonl` | social | peers | direct | - | - | 2 | 333 B, 2026-08-17 |
| `peer_reflection_injection_log.jsonl` | social | peers | direct | - | associative_recall | 1 | 144 B, 2026-09-06 |
| `peer_reflection_quality_log.jsonl` | social | peer_model | direct | - | - | 2 | 385 B, 2026-12-25 |
| `told_delivery_log.jsonl` | social | told | direct | - | - | 1 | 280 B, 2026-06-16 |
| `voice_quote_block_log.jsonl` | social | farewell_echo | direct | - | profile | 2 | 1.2 MB, 2026-12-25 |
| `wrist_device_log.jsonl` | social | wrist_device | direct | - | wrist_interview, wrist_notices | 10 | 171.3 KB, 2026-12-25 |

### shadow log (101)

| store | written by (faculty) | writer modules | grade | unclassified | named elsewhere in core/nodes | offline | live |
|---|---|---|---|---|---|---|---|
| `arousal_carried_shadow.jsonl` | affect | arousal | helper | - | - | none | 99.0 KB, 2026-12-25 |
| `emotion_curiosity_shadow.jsonl` | affect | emotion_curiosity | direct | - | schema, nodes.emotion_node | 1 | absent |
| `joy_pump_shadow.jsonl` | affect | mood | direct | - | schema | none | 959.9 KB, 2026-12-25 |
| `loop_dedup_hash_shadow.jsonl` | affect | loop_metabolism | direct | - | - | none | 2.0 MB, 2026-11-18 |
| `loop_dedup_window_shadow.jsonl` | affect | loop_metabolism | direct | - | - | none | 1.2 MB, 2026-11-05 |
| `mood_words_shadow.jsonl` | affect | mood | direct | - | schema | none | 3.2 MB, 2026-12-25 |
| `satisfaction_norm_shadow.jsonl` | affect | satisfaction | direct | - | - | 2 | 155.0 KB, 2026-12-25 |
| `valence_rank_shadow.jsonl` | affect | valence_rank_shadow | direct | - | memory.store | 1 | 4.2 MB, 2026-12-13 |
| `logs/dream_met_carry_shadow.jsonl` | dreams | nodes.dream_node | direct | - | dream_met | 1 | 47.0 KB, 2026-12-25 |
| `?/commitment_not_done_shadow.jsonl` | goals and pursuits | stand_not_done | direct | - | flow_switch | none | - |
| `?/follow_grounds_shadow.jsonl` | goals and pursuits | follow_grounds_filter | direct | - | - | none | - |
| `logs/commitment_achieved_shadow.jsonl` | goals and pursuits | commitment_ledger | helper | - | - | 1 | 9.4 MB, 2026-12-25 |
| `logs/commitment_anchor_shadow.jsonl` | goals and pursuits | concerns | direct | - | - | none | 5.0 MB, 2026-12-25 |
| `logs/frontier_semantic_merge_shadow.jsonl` | goals and pursuits | frontier | direct | - | - | 1 | 934.0 KB, 2026-12-25 |
| `logs/lexical_resolve_shadow.jsonl` | goals and pursuits | frontier | helper | - | - | 2 | 122.9 KB, 2026-12-25 |
| `logs/question_progress_shadow.jsonl` | goals and pursuits | goals | direct | - | - | 1 | 322.4 KB, 2026-12-25 |
| `logs/stand_view_shadow.jsonl` | goals and pursuits | stand_view | direct | - | - | 1 | 238.5 KB, 2026-12-25 |
| `promised_deed_shadow.jsonl` | goals and pursuits | promised_deed_shadow | direct | - | - | none | 781 B, 2026-12-01 |
| `pursuits_shadow.jsonl` | goals and pursuits | pursuits | direct | - | nodes.inner_monologue_node | 14 | 17.7 MB, 2026-12-25 |
| `climate_label_promotion_shadow.jsonl` | hands and world | climate_engine | direct | - | schema | 2 | 4.9 MB, 2026-12-25 |
| `climate_reknee_shadow.jsonl` | hands and world | climate_engine | direct | - | - | 6 | 52.1 MB, 2026-12-25 |
| `deferred_deed_shadow.jsonl` | hands and world | deferred_deed | helper | - | - | none | absent |
| `objhyp_places_shadow.jsonl` | hands and world | nodes.idle_thought.after_thought_object_places | direct | - | - | none | 1.5 KB, 2026-12-21 |
| `plant_cause_shadow.jsonl` | hands and world | plant_cause_shadow | direct | - | - | 1 | 25.4 KB, 2026-12-24 |
| `procedures_refusal_kind_shadow.jsonl` | hands and world | procedures | direct | - | - | 4 | 29.6 KB, 2026-12-25 |
| `sky_shadow.jsonl` | hands and world | sky_shadow | direct | - | geometry_census, world_place | 3 | 8.3 MB, 2026-12-25 |
| `t5_deedtail_shadow.jsonl` | hands and world | procedures | direct | - | - | none | 2.0 KB, 2026-12-13 |
| `world_ledger_ask_shadow.jsonl` | hands and world | world_ledger_ask | direct | - | memory_service | 1 | 16.7 MB, 2026-12-25 |
| `?/relational_select_shadow.jsonl` | infrastructure and cycle | relational_select | direct | - | - | 2 | - |
| `ambiguity_window_shadow.jsonl` | infrastructure and cycle | ambiguity_window | direct | - | - | none | 56.3 KB, 2026-12-25 |
| `arrival_hook_shadow.jsonl` | infrastructure and cycle | arrival_hook | direct | - | - | none | absent |
| `broadcast_tap_shadow.jsonl` | infrastructure and cycle | broadcast_tap_shadow | direct | - | - | none | 220.0 KB, 2026-12-25 |
| `idle_freight_bus_shadow.jsonl` | infrastructure and cycle | buses | direct | - | - | 6 | 2.4 MB, 2026-12-25 |
| `ignition_promotion_shadow.jsonl` | infrastructure and cycle | ignition_promotion | helper | - | nodes.inner_monologue_node | none | 16.4 MB, 2026-12-25 |
| `internal_cycle_context_shadow.jsonl` | infrastructure and cycle | internal_context_gate | helper | - | orchestrator, profile | 3 | 2.6 MB, 2026-12-25 |
| `investigation_deepening_p2_shadow.jsonl` | infrastructure and cycle | investigation_deepening_shadow | direct | - | - | none | 22.4 KB, 2026-12-25 |
| `logs/tag_capture_shadow.jsonl` | infrastructure and cycle | tag_capture_shadow | direct | - | nodes.inner_monologue_node | none | absent |
| `name_resolver_shadow.jsonl` | infrastructure and cycle | name_resolver_shadow | helper | - | - | none | absent |
| `needle_triage_shadow.jsonl` | infrastructure and cycle | needle_triage | direct | - | - | none | 1.1 MB, 2026-12-25 |
| `pre_affect_best_shadow.jsonl` | infrastructure and cycle | orchestrator | helper | - | memory.store, profile | 3 | 352.6 KB, 2026-12-25 |
| `pre_affect_self_echo_shadow.jsonl` | infrastructure and cycle | orchestrator | helper | - | memory.store, profile | 1 | 494.3 KB, 2026-12-25 |
| `transport_cause_shadow.jsonl` | infrastructure and cycle | transport_cause_shadow | direct | - | - | 3 | 86.1 MB, 2026-12-25 |
| `transport_livetime_shadow.jsonl` | infrastructure and cycle | transport_livetime_shadow | direct | - | - | none | 223.6 KB, 2026-12-25 |
| `transport_nudge_shadow.jsonl` | infrastructure and cycle | transport_nudge_shadow | direct | - | - | 1 | 6.1 MB, 2026-12-24 |
| `?/logs/db_fence_shadow.jsonl` | memory | memory.store | direct | - | memory_edges | 1 | - |
| `ask_recency_shadow.jsonl` | memory | memory_service | direct | - | associative_recall | 2 | 30.5 MB, 2026-12-25 |
| `assoc_seed_share_shadow.jsonl` | memory | associative_recall | direct | - | - | 1 | 6.1 MB, 2026-12-25 |
| `assoc_verify_shadow.jsonl` | memory | assoc_cache_sig | direct | - | - | none | 9.3 KB, 2026-12-12 |
| `associative_recall_lens1_shadow.jsonl` | memory | associative_recall | direct | - | - | 1 | 2.1 MB, 2026-12-25 |
| `associative_recall_lens2_shadow.jsonl` | memory | associative_recall | direct | - | - | 1 | 2.1 MB, 2026-12-25 |
| `associative_recall_lens3_shadow.jsonl` | memory | associative_recall | direct | - | - | 1 | 2.4 MB, 2026-12-25 |
| `associative_recall_shadow.jsonl` | memory | associative_recall | direct | - | memory_edges | 7 | 3.9 MB, 2026-12-25 |
| `chapter_descent_shadow.jsonl` | memory | chapter_descent_shadow | direct | - | profile | 2 | 172.2 KB, 2026-12-08 |
| `consolidation_judge_shadow.jsonl` | memory | nodes.consolidation_node | direct | - | - | 2 | 366.5 KB, 2026-12-25 |
| `euclidean_shadow.jsonl` | memory | euclidean_recall | direct | - | - | 4 | 4.3 MB, 2026-12-25 |
| `gist_claims_shadow.jsonl` | memory | gist_claims_verifier | direct | - | - | none | absent |
| `key_shadow.jsonl` | memory | memory.key_shadow | direct | - | profile | 2 | 5.1 MB, 2026-12-25 |
| `keyword_shadow.jsonl` | memory | memory.keyword_shadow | helper | - | - | 1 | 842.6 KB, 2026-12-25 |
| `lod_retrieval_shadow_live.jsonl` | memory | memory.store | direct | - | - | none | 2.2 MB, 2026-12-09 |
| `logs/curiosity_theme_dose_shadow.jsonl` | memory | theme_dose | direct | - | - | 2 | 1.1 MB, 2026-11-26 |
| `memory_service_shadow.jsonl` | memory | memory_service | direct | - | idle_offloop | 8 | 14.8 MB, 2026-12-25 |
| `pool_delta_shadow.jsonl` | memory | memory.store | direct | - | - | 5 | absent |
| `read_count_importance_shadow.jsonl` | memory | memory.store | helper | - | memory_edges | 1 | 21.6 MB, 2026-12-25 |
| `shadow_resolve_on_encounter.jsonl` | memory | memory.store | direct | - | schema | 2 | 910.3 KB, 2026-12-25 |
| `skill_recipes_shadow.jsonl` | memory | skill_recipes_shadow | direct | - | - | none | 3.8 KB, 2026-12-25 |
| `symbol_window_shadow.jsonl` | memory | symbol_window_shadow | direct | - | - | 2 | 734.9 KB, 2026-12-25 |
| `tier_index_shadow.jsonl` | memory | memory.tier_index_shadow | direct | - | - | none | 66.7 KB, 2026-12-25 |
| `ask_what_shadow.jsonl` | reflection | nodes.idle_thought.after_thought_ask_what_record | direct | - | flow_switch | 1 | 503.0 KB, 2026-12-25 |
| `conversational_redirect_shadow.jsonl` | reflection | nodes.inner_monologue_node | direct | - | - | none | 64.0 MB, 2026-12-25 |
| `lane2_self_sound_shadow.jsonl` | reflection | lane2 | helper | - | lane2_self_sound_shadow | none | 1.1 MB, 2026-12-25 |
| `logs/condensed_thought_shadow.jsonl` | reflection | condensed_thought | helper | - | - | 3 | 18.0 MB, 2026-12-13 |
| `logs/model_terms_shadow.jsonl` | reflection | epistemic_state | helper | - | - | 1 | absent |
| `t4_admission_shadow.jsonl` | reflection | nodes.subconscious_node | direct | - | - | 1 | 171.3 KB, 2026-12-25 |
| `train_fork_shadow.jsonl` | reflection | nodes.idle_thought.after_thought_train_fork_shadow | direct | - | flow_switch | none | absent |
| `book_aim_shadow.jsonl` | school | book_selection | direct | - | - | 1 | 15.6 KB, 2026-12-24 |
| `ground_grade_shadow.jsonl` | school | ground_grade | helper | - | - | 3 | 134.0 KB, 2026-11-25 |
| `guidance_behavior_judge_shadow.jsonl` | school | guidance_behavior_judge | direct | - | - | none | 99.5 KB, 2026-12-18 |
| `guidance_contradictions_shadow.jsonl` | school | guidance_learning | direct | - | - | 4 | 4.4 KB, 2026-07-02 |
| `logs/becoming_nodes_shadow.jsonl` | self-model | becoming_nodes | helper | - | - | none | absent |
| `logs/identity_projection_copyflag_shadow.jsonl` | self-model | identity_copyflag_shadow | direct | - | - | none | 7.1 KB, 2026-12-25 |
| `logs/self_claims_shadow.jsonl` | self-model | self_claims | direct | - | - | 2 | 1.2 MB, 2026-12-25 |
| `logs/self_other_delta_shadow.jsonl` | self-model | self_other_delta | direct | - | - | 1 | 5.1 KB, 2026-12-25 |
| `self_claim_broadcast_shadow.jsonl` | self-model | self_claim_broadcast | direct | - | orchestrator | none | 444 B, 2026-11-25 |
| `voice_fidelity_shadow.jsonl` | self-model | voice_fidelity | helper | - | nodes.voice_node | 4 | 1.5 MB, 2026-12-09 |
| `activity_sighting_shadow.jsonl` | senses | activity_sighting | direct | - | - | none | 679.5 KB, 2026-12-25 |
| `light_sidecar_shadow.jsonl` | senses | light_sidecar | direct | - | climate_engine, frontier +1 | 2 | 3.4 MB, 2026-11-25 |
| `listening_felt_shadow.jsonl` | senses | listening | direct | - | stick_test | 2 | 4.7 KB, 2026-09-10 |
| `look_verb_shadow.jsonl` | senses | look_verb_shadow | helper | - | - | 1 | 78.8 KB, 2026-12-25 |
| `somatic_note_shadow.jsonl` | senses | somatic_note | direct | - | somatic | 1 | 11.1 KB, 2026-12-25 |
| `sound_strings_shadow.jsonl` | senses | sound_string_shadow | direct | - | geometry_census | 4 | 24.7 MB, 2026-12-25 |
| `soundscape_felt_shadow.jsonl` | senses | soundscape | direct | - | nodes.inner_monologue_node | 7 | 143.0 KB, 2026-12-25 |
| `soundscape_mix_shadow.jsonl` | senses | soundscape | helper | - | - | 2 | 14.9 MB, 2026-12-25 |
| `touch_percepts_shadow.jsonl` | senses | thermal | direct | - | - | none | 4.8 KB, 2026-12-23 |
| `cat_mind_shadow.jsonl` | social | cat_mind_shadow | direct | - | - | 2 | 22.9 KB, 2026-12-25 |
| `common_ground_llm_shadow.jsonl` | social | common_ground_shadow | helper | - | - | none | 14.7 KB, 2026-12-25 |
| `common_ground_shadow.jsonl` | social | common_ground_shadow | helper | - | orchestrator | 1 | 277.1 KB, 2026-12-25 |
| `logs/cat_hole_shadow.jsonl` | social | cat_hole | direct | - | - | 2 | absent |
| `logs/reply_discharge_shadow.jsonl` | social | reply_discharge_shadow | direct | - | - | 1 | 32.1 KB, 2026-12-25 |
| `peer_reply_latch_shadow.jsonl` | social | peers | direct | - | nodes.inner_monologue_node | none | 3.0 KB, 2026-11-22 |
| `reply_stand_shadow.jsonl` | social | reply_commitment_scan | direct | - | flow_switch | 1 | 49.4 KB, 2026-12-25 |
| `visitor_shadow/letters.jsonl` | social | visitor_shadow | direct | - | letter_store, need_readers_shadow | 8 | absent |

## Stores one named faculty writes and a different named faculty reads

| store | written by | read by |
|---|---|---|
| `affections.json` | affect | affect; self-model |
| `sql:memory_fragments` | affect; dreams; goals and pursuits; memory; reflection; school | affect; dreams; goals and pursuits; hands and world; infrastructure and cycle; memory; reflection; school; self-model; social |
| `dream_log.jsonl` | dreams | dreams; goals and pursuits; infrastructure and cycle; self-model |
| `sleep_pressure_log.jsonl` | dreams | affect; dreams |
| `commitment_active.json` | goals and pursuits | affect; goals and pursuits; infrastructure and cycle; self-model; social |
| `curiosity_log.jsonl` | goals and pursuits | hands and world; infrastructure and cycle |
| `frontier.json` | goals and pursuits | goals and pursuits; infrastructure and cycle; memory; self-model |
| `logs/follow_line_shadow.jsonl` | goals and pursuits | goals and pursuits; memory |
| `climate_state.json` | hands and world | affect; hands and world |
| `fieldcraft_ledger.jsonl` | hands and world | school |
| `garden_ledger.jsonl` | hands and world | hands and world; memory |
| `world_substrate.json` | hands and world | hands and world; memory; senses |
| `wood_ledger.jsonl` | hands and world; social | memory |
| `study_ledger.jsonl` | infrastructure and cycle; senses; social | self-model |
| `Journal/JOURNAL_*.md` | memory | memory; social |
| `journal_observation_log.jsonl` | memory | memory; senses |
| `keepsakes.json` | memory | hands and world; memory; school; self-model; senses |
| `sql:activity_events` | memory | goals and pursuits |
| `sql:memory_edges` | memory | dreams; memory |
| `sql:resolution_events` | memory | memory; reflection |
| `sql:shadow_events` | memory | dreams; memory; reflection; self-model |
| `sql:symbol_tablets` | memory | memory; self-model |
| `contradiction_ledger_log.jsonl` | reflection | reflection; self-model |
| `emissary_tension_log.jsonl` | reflection | self-model |
| `logs/t4_emissary_judge.jsonl` | reflection | self-model |
| `monologue_log.jsonl` | reflection | social |
| `retractions.jsonl` | reflection | infrastructure and cycle; reflection; self-model |
| `train_state_log.jsonl` | reflection | infrastructure and cycle; memory |
| `identity/axiom.json` | reflection; self-model | goals and pursuits; hands and world; infrastructure and cycle; memory; reflection; self-model; social |
| `subconscious_state.json` | reflection; self-model | dreams; goals and pursuits; hands and world; infrastructure and cycle; memory; reflection; self-model |
| `book_selection_log.jsonl` | school | goals and pursuits |
| `books/*.txt` | school | school; social |
| `books/The_Natural_History_of_Selborne.txt` | school | hands and world; infrastructure and cycle; reflection; school; senses |
| `deep_memory_log.jsonl` | school | reflection; school |
| `guidance_beliefs.json` | school | school; self-model |
| `guidance_shadow_log.jsonl` | school | school; self-model |
| `nature_study_log.jsonl` | school | reflection |
| `reading_state.json` | school | hands and world; memory; school; senses |
| `accuracy_observations.jsonl` | self-model | goals and pursuits; school; self-model |
| `identity_estate.json` | self-model | reflection; self-model |
| `art/*.json` | senses | school; senses |
| `room_state.json` | senses | hands and world; infrastructure and cycle; memory; reflection; school; senses; social |
| `sound_knowledge.json` | senses | hands and world; senses |
| `Correspondence/*/thread.jsonl` | social | self-model; social |
| `cat_state.json` | social | affect; hands and world; infrastructure and cycle; school; self-model; senses; social |
| `peer_models.json` | social | self-model; social |

## How to read this, and its limits

- A reader here means code in core/ or nodes/ opens the store for reading. It does not mean the content reaches a prompt or changes a decision; that is the next question for any store picked for wave 11.
- A glob over a folder (`DIR.glob('WORK_*.md')`) is counted as a read of every file the pattern covers, even where the code only counts the files.
- A path the AST cannot follow (a dict lookup by runtime key, getattr, a config value) is missed or shows as unclassified. `name`-grade evidence is a guess from a helper's name.
- The faculty of a module comes from a rule table over file names. It is a first sort, not a ruling; override a row with `--faculty-map`.
- Training logs and shadow logs are write-only on purpose (offline training, offline shadow reads); they are listed last for that reason.
- Re-run: `python scripts/faculty_read_matrix.py --out-dir docs/reviews/J-6608_data --report docs/reviews/faculty_read_matrix_J-6608_2026-12-26.md --live-data C:/Nascence/data`.
