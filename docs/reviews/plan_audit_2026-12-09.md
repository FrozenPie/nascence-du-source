# Plan audit, all plans, 2026-12-09

127 plans, merged from parts 1-3 (same folder). Counts by true state:

- waiting on evidence: 53
- still to build or test: 21
- waiting on founder: 18
- switched off, awaiting flip: 11
- parked: 10
- finished or closable: 4
- stale or orphaned: 3
- other: still to test (lab): 2
- other: built, loads at next restart; : 1
- other: still to test: 1
- other: waiting on a date (pre-registe: 1
- other: live; umbrella for 18 open job: 1
- other: waiting on a du restart (flag : 1

Was plan_standing right? YES 49, Y 32, NO 19, PARTLY 14, N 8, MISSING 3, OMITTED 2

| Plan | True state | Standing right? | Waiting for (number) | Proof |
|---|---|---|---|---|
| DEFERRED_PLANS | parked (index of deferrals) | Yes | nothing owed; no job by design ("re-check when owning system touched") | `est DEFERRED_PLANS` |
| J-4350_dreamer_ram_guard | switched off, awaiting flip | Yes | build jobs 1 (J-4937: apply `docs/staged/J-4937_dreamer_shadow_launch.patch`, doable now, Du down); then evidence 0/168 live-hr (J-4938) | `jq J-4937`; `jq J-4938` |
| affect_drives (parent) | waiting on evidence | No (standing: switched off; `NASCENCE_SOMATIC_NOTE=live` is in the launcher) | J-5379 41.9/48 live-hr; J-5302 17/40 rows; J-5322 ungated read; Du running Y | `jq J-5379`; grep SOMATIC_NOTE Nascence_Control_Panel.ps1 |
| affect_drives_item_c_somatic_note | waiting on evidence | Yes | same gates as parent: 41.9/48 live-hr (J-5379), 17/40 rows (J-5302); Du running Y | `jq J-5379` |
| affect_drives_item_d_satisfaction_normalisation | stale-wrong, orphaned | No (standing: waiting on evidence) | nothing owns it: J-5283 was closed 12-08 19:47 with no note, yet F-6749 (verified) shows 692/672 rows, defeater not triggered, gate (a) met; gates (b), (c) open with no job | `jq J-5283`; `wc -l data/satisfaction_norm_shadow.jsonl` |
| affect_drives_item_e_labeling_accessibility | switched off, awaiting flip | No (standing: waiting on founder; D-1342 is ruled) | switches 1 (`AFFECT_LABEL_WOULD_STORE`, code False, not in launcher, J-5271 build ready); then evidence 0/20 rows (J-5273) and 0/30 rows (J-5787); Du running Y | `jq J-5271`; grep AFFECT_LABEL_WOULD_STORE core/affect_labeling.py |
| affect_drives_item_g_va_steering | still to test (lab) | No (standing: waiting on evidence) | lab jobs 1 (J-5319, 20 retrievals blind-labelled by hubs; hours not estimated); Du down | `jq J-5319` |
| ambiguity_window | built, loads at next restart; ORPHAN | Partly (standing: switched off; `AMBIGUITY_PRECISION_FILTER_LIVE = True` in source) | restart only; no open job watches the D-1320 defeater | grep AMBIGUITY_PRECISION_FILTER_LIVE core/ambiguity_window.py:56 |
| arousal_carried_affect_build | waiting on evidence | Yes | 17/20 human turns (J-5590); `AFFECT_SOURCE_AROUSAL` stays False; Du running Y | `jq J-5590` |
| capacity_to_commit | waiting on evidence (restart-bound) | Yes | evidence: J-4870 137.7/168 live-hr, J-4176 0/10, J-5610 0/20, J-5611 0/30 rows; restart owed for builds; tests 2 (J-5608, J-5634); founder 1 (J-5609 needs_input); lab 1 (J-5842); switches `not_done_record`, `noted_match`, `stand_batches` already True in flow_switches | `jq J-4870`; `jq J-5609` |
| cat_dux1_subject | waiting on founder, ORPHAN | No (standing: still to build) | one unruled question (`refers_to` on his records) with no open decision and no job (J-5398 done, F-6650) | `est cat_dux1_subject`; `jq J-5398` |
| cat_hole | waiting on founder, ORPHAN | Yes (state) | founder reads `docs/reviews/cat_hole_replay_read_2026-12-08.md`, then `cat_hole_live` flip (absent from life_flags.json, code default False); no decision or job records it | `ls docs/reviews/cat_hole_replay_read_2026-12-08.md`; grep cat_hole_live core/cat_hole.py |
| cat_observations | stale-wrong, orphaned | No (standing: waiting on evidence) | J-5457 closed 12-08 19:47 with no note; no open job, no gate; shadow has 363 rows; F-6822 says rows now carry the house cat | `jq J-5457`; `wc -l data/activity_sighting_shadow.jsonl` |
| cat_overhaul | waiting on evidence | No (standing: switched off; `cat_tom_visit_shape` is already True in `data/life_flags.json`) | J-2492 150.1/336 live-hr, J-2498 186.4/336 live-hr (build), J-2496 0/20 rows, J-5772 1/7 live days; J-5290 "flip" is moot (stale job) | `jq J-5290`; grep tom data/life_flags.json |
| challenge_comes_back | waiting on evidence | MISSING from standing | 0/10 rows (J-5830); switches `challenge_keep`, `challenge_show` True, load at restart; Du running Y | `jq J-5830` |
| closure_law | waiting on evidence (owns the flip) | Partly (standing: switched off) | 0/10 commitment-arm rows (J-5656) then flip `COMMITMENT_KIND_MATCH` (code False) | `jq J-5656`; grep COMMITMENT_KIND_MATCH core/closure.py |
| closure_producer | waiting on founder + evidence | Partly (standing: evidence) | founder 1 (J-5284 hand-grade 26 rows); read 1 (J-5285, `not_before` 12-14, no gate); switch `closing_words_recall` built, off (J-5738 done, no job holds the flip) | `jq J-5284`; `jq J-5285` |
| code_hand | waiting on evidence | Yes | 0/1 rows (J-5585); `NASCENCE_CODE_HAND=live` in launcher; Du running Y | `jq J-5585` |
| cognitive_geometry | waiting on founder | Yes | founder yes/no J-5755; evidence J-2658 0/6000 rows, J-4614 0/1 rows (lab) | `jq J-5755` |
| common_ground | waiting on evidence, gate suspect | Yes | 0/10 rows (J-5586) counting `method=llm_v1` in `data/common_ground_shadow.jsonl`; plan says `common_ground_llm_shadow.jsonl`, which does not exist: confirm the gate before trusting it | `jq J-5586`; `ls data/common_ground*` |
| condensed_thought | waiting on evidence; one read ready now | Partly (standing: switched off; `return_sittings` True in flow_switches) | J-2341 gate MET 245.7/168 live-hr (read can run now); J-4604 needs judge hubs free (lab); J-5604 needs hands after restart | `jq J-2341` |
| continuous_stream | waiting on evidence | Yes | J-4601 159.5/168 live-hr; build 1 (J-4721); founder/lab 1 (J-5714 needs_input). D-1324 is ruled, plan prose still calls it open | `jq J-4601`; `est continuous_stream` |
| conversational_action_bridge | waiting on evidence | Yes | J-5306 46.6/60 live-hr; build 1 needs_input (J-5686) | `jq J-5306` |
| conversational_redirect | finished | Yes | nothing: closable. J-4740 done (D-1336, merge 5fc8bc35); loads at next restart, no open job | `jq J-4740`; open jobs for plan = 0 |
| curiosity_goals_dreams | waiting on founder | No (standing: evidence) | decisions 1 (D-1400); evidence J-2353 548.2/720, J-4089 197.7/336, J-5762 6.7/24 live-hr; hands 2 (J-5761, J-5788: `essay_sections` already True so J-5788 is partly stale); labels/needs_input 2 (J-4875, J-5652); lab 1 (J-3349) | `decide.py show D-1400`; `jq J-5788` |
| curiosity_ignition_question | waiting on founder | No (standing: still to build/test) | founder blind labels J-5020; evidence 1/20 rows (J-5773); lab build 1 (J-5712). `WRITE_AHEAD_LIVE` ruled to stay False (J-5128 done "moot"); `restart_flip_queue_2026-12-07.md` still lists it on | `jq J-5128`; grep WRITE_AHEAD_LIVE core/curiosity_writeahead.py:38 |
| data_store_hygiene | waiting on evidence (long boot) | Yes | J-2242 35/120 rows, J-2645 0/3100, J-2651 0/3100; needs one long Du boot | `jq J-2645` |
| decoupled_judge_pattern | waiting on evidence + lab | Yes | J-4595 159.5/168 live-hr; J-4001 gate MET 8918/400 (ready now); lab 2 (J-5103, J-5104, judge hubs); `JUDGE_ORDER_SHADOW_ON` False, flip needs a new ruling | `jq J-4001`; grep JUDGE_ORDER_SHADOW_ON core/judge_panel.py |
| deed_reading | still to build or test | Yes | jobs 4: lab 2 (J-5374, J-5434), founder labels/needs_input 2 (J-5433, J-5372) | `jq J-5433` |
| design2_objection_test | still to test (lab) | MISSING from standing | lab job 1 (J-5822); D-1370 ruled; code `core/objection_answer.py` dormant, not imported | `jq J-5822` |
| dosed_coupling | switched off, awaiting flip (plus live evidence) | Yes | switches 1 (`COUPLING_RAISED_DOSE`, False, J-5239 doc job); evidence J-4555 137.7/168, J-4997 86/168 live-hr; J-4996 gate MET 86/48 (needs hands) | `jq J-5239`; `jq J-4996` |
| dosed_coupling_raised_dose | switched off, awaiting flip | Yes | same switch; owner job J-5239 sits under the parent plan | `jq J-5239` |
| drawing_hand | waiting on founder | Yes | launcher line `NASCENCE_DRAWING_GRADE=live` (absent, code default OFF); no decision id records it; jobs 2 (J-5768 build, J-5089 lab) | grep DRAWING_GRADE Nascence_Control_Panel.ps1 (0 hits) |
| dream_overhaul | waiting on evidence | No (standing: founder; D-1335 is ruled, option (a)) | J-4893 121.0/168 live-hr; Du running Y | `decide.py show D-1335`; `jq J-4893` |
| dream_redesign_collision | still to test | Yes | lab 1 (J-5215, Du down); founder labels 1 (J-5216 needs_input) | `jq J-5215` |
| du_prompt_model_benchmark | stale, ORPHAN | No (standing: still to build/test) | no job, no gate, no decision; plan-state says "no seat change; reconsider Critic prompt or label bank" | `est du_prompt_model_benchmark` |
| du_recall_lens_upgrades | parked (held shadow per D-1173), ORPHAN | No (standing: evidence) | no job or gate; only a defeater (>=200 `lens_usage` rows sign change); F-6558 says the re-ask is done | `est du_recall_lens_upgrades` |
| dux1_edge_writer | parked | Yes | nothing; reopen only on D-1129's condition | `est dux1_edge_writer` |
| dux1_entities_beyond_cat | parked | Yes | nothing; lab only after finishing push | `est dux1_entities_beyond_cat` |
| dux1_live_essay_box | waiting on founder, ORPHAN | MISSING from standing | founder answers to the plan's questions; no open decision, no job | `est dux1_live_essay_box` |
| dux1_stream_harvest | parked | Yes | nothing (`percept_ledger` already True) | `est dux1_stream_harvest` |
| emissary_lane2 | waiting on founder | Yes | founder blind labels, about 60 cues (J-5566 needs_input) | `jq J-5566` |
| emotion_rethink | switched off, awaiting flip | Yes (state); flip has no owner | switches 1 (`NASCENCE_EMOTION_PRIOR_CLEAN`, not in launcher, code default "0", D-1311 queued; J-5377 done); lab 1 (J-5718) | `jq J-5718`; grep EMOTION_PRIOR_CLEAN core/emotion_prior_clean.py |
| epistemics_phase_c | waiting on evidence | Y | J-5243 361.6/1440 live-hours; J-2581 1/6 retractions; plan gate tier3_model rows 5/50. Du up: Y | `jq J-5243`; `grep -c tier3_model data/accuracy_observations.jsonl` |
| error_pathway | waiting on evidence | Y | J-5692 4/15 non-stale rows. Du up: Y | `jq J-5692` |
| executive_world_grounding | waiting on evidence | Y | J-4307 5249/5500 rows of data/training/executive.jsonl (251 to go). Du up: Y | `wc -l data/training/executive.jsonl` |
| factory_flow_plan | waiting on evidence, plus 17 switches still off (5 named by plan: obs_grades, own_prior, hold_filter, stand_span, tension_reopen) | Y | J-5735 gate MET 7.1/4.0 (readable now); J-5739 7.0/96 live-hours; J-5737 needs hands, Du down; J-5386 restart + flips (needs hands); J-5387 design talks (founder). 5 open jobs. Plan-state says 33 ON, file has 67 | `JQ factory_flow_plan`; `python -c "import json;print(sum(json.load(open('data/flow_switches.json')).values()))"` |
| follow_line | still to build or test | Y | Lab/replay: J-5715, J-4983, J-5551 (ready, no gate); gates J-3568 0/40 rows, J-5553 13/200 rows. 5 jobs. return_sittings is ON in flow_switches (plan-state says off) | `JQ follow_line` |
| friction_and_self_evidence_plan | still to build or test, partly evidence | Y | J-5115 lab (cur_mixtral run), J-5771 cold-item check; gates J-3433 361.6/480 live-hours, J-1983 0/1 organic claim. 4 jobs. J-5743 (B3 lesson) is DONE; why_lesson switch OFF | `JQ friction_and_self_evidence_plan` |
| garden_upgrade | switched off, awaiting flip | Y | 1 launcher line: NASCENCE_PLANT_CAUSE_SHADOW (J-5668; absent from launcher, code default off); then J-4972 89.2/168 live-hours | `grep -c PLANT_CAUSE_SHADOW Nascence_Control_Panel.ps1` (0) |
| god_function_split | parked; ORPHAN | Y (parked) | nothing owned: no open job, no gate. Gate is qualitative (real uses of scripts/think_equivalence.py on `_think` edits) | `JQ god_function_split` (empty) |
| guidance_learning | still to build or test | N (standing: waiting on founder) | D-1279 is RULED (try another way first), so no founder decision. Ready lab jobs J-5141, J-5765, J-5779; gates J-3545 3/10 days, J-3549 8/20 rows; J-5111 founder (deferred to second_voice_judge). 6 jobs | `decide.py list --open`; `JQ guidance_learning` |
| hands_friction | switched off, awaiting flip | Y (partly) | 1 flip: NASCENCE_WRIST_NAG_CAP (J-5729; not in launcher). WRIST_MISHEARD already "live" at launcher line 383, so J-5555 is only its read. J-5649 read. D-1030/D-1033 ruled, but D-1030's "read the older sketch family first" has no job (orphan item) | `grep -n WRIST_ Nascence_Control_Panel.ps1` |
| idle_prompt_first_person | waiting on evidence | N (standing: still to build) | Built and on 12-09; J-5808 0/300 idle thoughts. J-5117 (scope and replay-test) is stale-open. Du up: Y | `jq J-5808` |
| idle_thought_ask | waiting on founder | Y | Travis reads docs/reviews/J-5120_founder_read_20.md; J-5167 (needs_input). 1 job | `jq J-5167` |
| ignition_promotion_build | waiting on founder | Y | founder go for PROMOTION_LIVE (core/ignition_promotion.py:53 False); J-5723 needs_input. 1 job (J-5786 done) | `grep -n "PROMOTION_LIVE =" core/ignition_promotion.py` |
| item_and_population_factories | waiting on evidence | Y | J-4932 112.3/336 live-hours. Du up: Y | `jq J-4932` |
| journal_consolidation_pyramid | waiting on evidence | N (standing: switched off) | week_all_entries is already ON in flow_switches; J-5655 still open for the read; J-5264 36/50 rows (plan gate 20 rows MET, n=36 in file). Du up: Y | `python -c "import json;print(json.load(open('data/flow_switches.json'))['week_all_entries'])"` |
| jsondu | still to build or test | Y | lab: J-4742, J-5219, J-5406 (3 ready); J-5203 founder/needs_input. 4 jobs. J-5710/J-5711 are DONE (plan-state next line stale) | `JQ jsondu` |
| judge_seat_reliability | still to build or test | Y | J-4705 lab hub (Du down); J-5286 re-check, date-gated only (not_before 12-04, no gate). 2 jobs | `JQ judge_seat_reliability` |
| judgement_visitor | still to build or test | Y | J-5719 in progress (needs model hubs). 1 job | `jq J-5719` |
| lane2_curiosity | waiting on evidence | Y | J-5324 46.5/168 live-hours. Du up: Y | `jq J-5324` |
| lane2_the_witness | still to build or test | Y | 7 ready lab jobs (J-4518, J-5094, J-5097, J-5170, J-5198, J-5641, J-5704); gates J-3553 78.5/150 live-hours, J-3567 0/300 rows, J-4872 25/100 rows; J-3522 met, needs_input. 11 jobs | `JQ lane2_the_witness` |
| layered_goals | waiting on evidence | Y | J-4432 159.5/336 live-hours; J-5313 4/300 rows; J-5542 lab (needs judge hubs). 3 jobs | `JQ layered_goals` |
| learning_from_the_past | waiting on founder, plus restart | Y (partly) | founder: J-5436, J-5727 (needs_input); J-5726 watched restart (needs hands); J-5687 flip already done (DEEPMEM_FIRST_ASK=1, launcher line 381) so stale-open; gates J-5376 41.9/168 live-hours, J-5648 1.0/24; J-5766 gate MET | `JQ learning_from_the_past` |
| literal_will | still to build or test | N (standing: waiting on evidence) | Gate is NO-GO on judge accuracy 66% vs 80% (D-0021 holds Phase 0); 2 ready lab jobs J-5294, J-5091 first, then re-read. No evidence gate on any job | `JQ literal_will` |
| living_world_upgrade | waiting on evidence | Y | J-2087 74.0/168 live-hours; J-5702 0/1; J-4599 (tideline 4/40 arrivals, marked needs_input). 3 jobs | `jq J-2087` |
| maths_method_hints_levels_18_up_DRAFT | finished, closable | omitted | nothing: D-1379 ruled, J-5848 done, `HINT_AUTHORED_MAX_LEVEL = 40` (core/math_drill.py:48). J-5825 (founder approve) is stale-open. No plan-state block | `grep -n "HINT_AUTHORED_MAX_LEVEL =" core/math_drill.py` |
| maths_of_mind_atlas | waiting on a date (pre-registered), not evidence | Y | J-4025 not_before 2027-01-02, no gate; also open risk F-6565 (restart may end the window). 1 job | `jq J-4025` |
| measurement_to_action | waiting on evidence | Y | J-2189 7/60 rows; J-5569 16.6/336 live-hours; J-5730 founder (needs_input). 3 jobs | `JQ measurement_to_action` |
| memory_as_a_service | waiting on evidence | Y | J-3432 12/20 rows; J-5646 and J-5563 ready, no gate. FELT_RECALL_LIVE False (core/felt_recall.py:96) by ruling | `JQ memory_as_a_service` |
| memory_correctness_check | waiting on founder, plus 1 lab test | omitted | J-5831 founder read (needs_input); J-5847 lab planted-wrong-recall test. 2 jobs. No plan-state block | `JQ memory_correctness_check` |
| memory_knowledge | waiting on evidence, restart needed | N (standing: switched off) | no switch to flip; gates J-5664 0/30 days, J-5665 1.0/2.0 live-hours, J-2655 0/3100, J-3346 0/1, J-3663 83/100; J-5171 founder read; J-3344 lab. 7 jobs | `JQ memory_knowledge` |
| memory_levels_plan | waiting on evidence, 1 switch | Y | J-3441 53/60, J-3448 0/60, J-3633 0/20, J-3931 1879/2000, J-5749 0/200, J-5752 3/600 rows; switch NASCENCE_TIER_INDEX_SHADOW (J-5748; not in launcher). 7 jobs. J-5234, J-5666 done | `grep -c TIER_INDEX_SHADOW Nascence_Control_Panel.ps1` (0) |
| memory_multiway_linking | waiting on evidence | N (standing: switched off) | ASSOC_VERIFY=shadow already set (launcher line 376; plan-state says not set); J-5589 then flips shadow to 1 after read; J-2369 67/450 rows. 2 jobs | `grep -n ASSOC_VERIFY Nascence_Control_Panel.ps1` |
| memory_review_adoption | waiting on evidence | Y | J-4457 159.5/168 live-hours (8.5 h left); J-5742 6/30 rows; J-4598 lab judge arm. 3 jobs | `jq J-4457` |
| mineness_self_voice_centroid | still to build or test | Y | J-5279 replay lab (Du down, no model calls). 1 job | `jq J-5279` |
| moe_seat_benchmark | still to build or test | Y | J-5033 needs hands, Du down; incumbents stale (D-1038). 1 job | `jq J-5033` |
| music_learning | finished (running), no owner | N (standing: waiting on evidence) | nothing owed: no open job, no gate; D-0010 gate met (14 abc files). Drills only need Du awake at 12:00-12:45 | `JQ music_learning` (empty) |
| nature_observation_outside_the_study_design_J-3483 | waiting on evidence | Y | J-4283 126.1/720 live-hours; J-3513 (under social_world_school) founder. 1 job here | `jq J-4283` |
| object_epistemic_loop | waiting on evidence | Y | J-4451 and J-4452 159.5/336 live-hours; J-3439 date-gated 12-10, no gate. 3 jobs | `JQ object_epistemic_loop` |
| object_permanence | waiting on evidence | Y | J-4398 186.3/336 live-hours. NASCENCE_BELIEF_LEDGER=1 (launcher 349) | `jq J-4398` |
| own_act_grounding | still to build or test | Y | J-5798 reword and replay ask_back (switch ask_back OFF); gates J-5425 0/30 rows, J-5558 0/14 days. own_act_link and skip_pass3 are already ON, so J-5560 and J-5557 flips are done (jobs stale-open). 5 jobs | `JQ own_act_grounding` |
| pec1_entity_world | still to build; ORPHAN | Y (state) | Phase 1 (arms 1-3 and scorer) has no job; section 5 founder questions have no decision or job | `JQ pec1_entity_world` (empty) |
| peer_correspondence_plan | waiting on evidence | N (standing: switched off) | peer_notes already ON in flow_switches (J-5637 now just the read); gates J-5442 15/16, J-2138 1/2, J-2559 3/30, J-3376 0/3, J-3548 0/30 (needs_input). 6 jobs. J-5635, J-5636 done | `JQ peer_correspondence_plan` |
| perceptual_identity | waiting on evidence | yes | J-5331 54/100 scored re-encounters (rows) | JQ plan perceptual_identity |
| pre_speech_pipeline_latency | waiting on evidence | yes | J-5142 45/51 rows; J-5756 1/10 parts (needs a Du restart); J-5143 lab (1) | JQ plan pre_speech_pipeline_latency |
| prompt_manager | waiting on founder + lab | partly (listed "still to build") | J-5693 needs_input (1 founder pick); J-5231 lab (1); P1 build blocked on J-4604 (another plan) | JQ plan prompt_manager |
| prompt_program | parked (index only) | yes | nothing of its own; J-5638 needs_hands: founder restarts :11442, then check 16384 window (1) | JQ plan prompt_program |
| prompt_registry | live; umbrella for 18 open jobs | partly (evidence is only 1/3 of them) | 18 jobs: J-3605 gate MET 361.6/168 h (readable now); gated: J-3597 159.5/168 h, J-3933 245.7/672 h, J-5814 0/100 h, 9 row gates (0/30, 0/8, 0/50, 0/200, 0/17, 19/25, 0/20, 20/30, 0/20..); lab 5; build/test 2 (J-2829, J-5815) | JQ plan prompt_registry |
| prompt_seat_routing | still to build; ORPHAN | yes on state, but no owner | P2 shadow runner + scorer not queued: 0 open jobs, no gate; switch seat_resolver off (absent from flow_switches) | JQ plan prompt_seat_routing |
| prompt_writer_llm | still to build/test | yes | J-5326 lab (1), runs after J-5033 (moe_seat_benchmark, needs hands, Du down) | JQ plan prompt_writer_llm |
| pursuits | waiting on evidence + lab | yes | J-3377 (from 12-10, no gate declared); J-3367 60-day read (no gate declared); J-5101 lab (1) | JQ plan pursuits |
| question_cargo | waiting on founder | NO (listed "switched off") | J-5132 needs_input, founder answers (1). FOLLOW_LINE="live" (core/follow_line.py:67) and closure writes live; J-5595 named in plan `next` is DONE | JQ plan question_cargo; grep -n "^FOLLOW_LINE" core/follow_line.py |
| ramses_second_tier | waiting on founder | yes | J-4928 needs_input (1, Ramses side) | JQ plan ramses_second_tier |
| real_hearing | waiting on founder; NO OWNER | yes on state | founder go to bring microphone forward: no open decision, no job, 0 open jobs; its gate is another plan's Phase 0 extractor (strings_and_sheets) | JQ plan real_hearing; decide.py list --open |
| reasoning_battery | still to build/test | yes | J-5740 lab (1): run arms 1-3 on the frozen bank | JQ plan reasoning_battery |
| second_voice_judge | still to build/test | yes | J-5785 (in progress, lab) + J-5741 (lab), both Du down: 2 lab jobs | JQ plan second_voice_judge |
| second_voice_paths | waiting on evidence | NO (listed "switched off") | switches take_reads_state and second_look_record are TRUE in flow_switches.json; J-5676 read ~100 take rows (no gate declared); J-5677 (under shm_spine) needs_input | SW; JQ plan second_voice_paths |
| self_interrogation | still to build/test (stuck) | partly (listed evidence) | genuine judge pegged: J-2951 lab (1) needs a new grader idea; J-3450 0/30 rows; DOUBT_SEED=False (core/doubt_seed.py:36) | JQ plan self_interrogation |
| self_rating_redesign | waiting on founder (design only); NOT in standing | NO (absent) | J-5819 needs_input (1), but its plan field is empty so `--plan` finds nothing; doc has no plan-state block | JQ plan self_rating_redesign (empty); grep J-5819 in job_queue |
| shm_spine | still to build/test + founder flips | yes on group; its `next` line is stale | J-5677 needs_input read; J-5775 needs_input flip NASCENCE_CAPTURE_IDLE_PROMPTS (not in launcher); J-5746 lab (1); J-5839 0/24 live h. J-5751, J-5744, J-5651 named in `next` are DONE. "switches off" text stale: second_look_record is true | JQ plan shm_spine |
| sleep_as_a_mode | still to build/test (lab) | partly (listed "switched off") | J-5758 offline V4 vs V5 night-prompt test, Du down (1 lab). Night mind is ON; V5 built, NIGHT_PROMPT_VERSION=4 (core/night_mind.py:150); flip only after the test | JQ plan sleep_as_a_mode |
| sleep_dream_redesign | finished (stage live, 0 open jobs, 0 gates) | NO (listed "still to build") | nothing: closable. Its next line points to sleep_as_a_mode J-5653 (done there) | JQ plan sleep_dream_redesign; PS sleep_dream_redesign |
| social_world_school | waiting on evidence + 1 founder design | yes | J-3375 450.3/720 h; J-4873 137.7/720 h; J-3704 0/14 rows; J-5703 7/30 rows; J-5233 0/20 rows; J-3359 (no gate); J-3513 needs_input (1 founder) | JQ plan social_world_school |
| sound_world_expansion | waiting on evidence | yes | J-4250 159.5/168 live h (8.5 h left) | JQ plan sound_world_expansion |
| spark_and_loops | parked | yes | waits on deed_reading J-5372 (needs_input) and J-5374 (ready) in another plan; 0 own jobs | JQ plan deed_reading |
| spatial_perception | waiting on evidence + 1 founder flip | partly (listed "switched off") | J-5709 needs_input TIDE_MODE live (core/world_place.py:47 = "shadow") (1); J-3677 159.5/336 h; J-5309 46.5/96 h; J-5832 0/720 h; J-2668 0/20 rows. SKETCH_SHADOW_LIVE is already True in committed code (core/spatial_sketch.py:50), so J-5308 (open, needs_hands) is stale | JQ plan spatial_perception; grep -n SKETCH_SHADOW_LIVE core/spatial_sketch.py |
| stand_kinds_and_accumulation | waiting on evidence | NO (listed "switched off") | J-5706 7.6/48 live h decides the stand_view_integrity / stand_view_anchor flips (both absent = off); deed link J-4449 / J-4450 / J-4514 all 159.5/168 h; stand_scan_batches already TRUE (plan says off) | JQ plan stand_kinds_and_accumulation |
| strings_and_sheets | waiting on evidence | yes | J-5369 41.9/168 h; J-5733 61/200 rows; P5 needs 2 more recordings (no job) | JQ plan strings_and_sheets |
| study_note_purpose | still to build/test | yes | J-5359 lab (1), J-5099 lab (1); founder read of outputs afterwards (J-5023 done) | JQ plan study_note_purpose |
| t4_watershed | waiting on evidence + lab | yes | J-3917 245.7/720 h; J-3661 0/150; J-3864 0/3 days; J-4121 0/30; J-3879 0/1; lab J-5102, J-5533 (2) | JQ plan t4_watershed |
| t5_procedural | switched off, awaiting flip (then evidence) | partly (listed "still to build") | J-5701 needs_hands set NASCENCE_KNOWN_TEXT_ARM (not in launcher, core/procedures.py:535) (1 flip); then J-3675 0/6000 rows; lab J-3328, J-5544 (due 2027-01-06) | JQ plan t5_procedural |
| teacher_grade | switched on in flow_switches.json, awaiting Du restart; NO OWNER | partly (listed "switched off") | 0 open jobs, 0 gates. Needs: restart, then run scripts/teacher_challenges.py and teacher_checks.py (D-1348 defeater read has no job) | SW; JQ plan teacher_grade |
| technical_positioning_audit | still to build/test | yes | J-5275 needs_input, lab, Du down (1) | JQ plan technical_positioning_audit |
| test_coverage_characterisation | parked by ruling; steps 4-5 unowned | NO (listed "finished") | Step 3 not now (D-1326); steps 4-5 "not started", 0 open jobs; plan-state stage is partial, not shipped | PS test_coverage_characterisation |
| the_consciousness_program | waiting on evidence + founder | partly | J-2546 74/192 live h; J-5732 needs_input (downloads yes, Du down) (1); J-5248 DONE (plan next line stale) | JQ plan the_consciousness_program |
| tiny_bonsai_tricks_benchmark | waiting on evidence (date) + lab | partly | J-5587 near 200 judged pairs, not before 12-28 (no gate declared); J-5695 lab (1) | JQ plan tiny_bonsai_tricks_benchmark |
| train_split_merge | switched off, awaiting flip | yes | J-5673 needs_input: restart onto 7247c98a and switch train_fork_shadow (absent from flow_switches = off) (1 flip) | JQ plan train_split_merge; SW |
| transport_manager | waiting on evidence | NO (listed "switched off") | switch reflection_freight_record is TRUE; J-5720 0/150 rows (undeclared) | SW; JQ plan transport_manager |
| tuples_in_a_new_light | parked | yes | no job; reopens only on named reader (D-1341 defeater) | JQ plan tuples_in_a_new_light |
| web_hand | waiting on evidence | yes | J-4069 3/10 rows; J-4077 159.5/260 h | JQ plan web_hand |
| within_cycle_reentry | waiting on evidence | yes | J-3948 2/20; J-4520 8/30; J-5721 (date 12-18, no gate) | JQ plan within_cycle_reentry |
| witness_wonder_repetition_redesign | switched off, awaiting flip | yes | J-5292: WONDER_REASK=False (core/lane2_wonder_reask.py:31) flip at a watched restart (1) | JQ plan witness_wonder_repetition_redesign |
| wood_upgrade | waiting on evidence | yes | J-4934 112.3/336 live h | JQ plan wood_upgrade |
| world_shelf_gap | waiting on evidence | yes | J-4738 re-measure at 200 post-shelf queries (85 on 12-08, no gate declared) | JQ plan world_shelf_gap |
| wrist_device | waiting on a Du restart (flag already in launcher); NO OWN JOBS | partly (listed "switched off") | launcher line 383 sets NASCENCE_WRIST_MISHEARD="live" (committed), so J-5555 (under hands_friction, open) is stale; J-5649 reads after boot; Phases C and D unbuilt, no job | grep -n WRIST_MISHEARD Nascence_Control_Panel.ps1 |
