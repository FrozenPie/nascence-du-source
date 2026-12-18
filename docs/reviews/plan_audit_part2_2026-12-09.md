# Plan audit, part 2 of 3, 2026-12-09

Plans 43 to 84 of 127 (alphabetical, `docs/plans` + `docs/staged`, `epistemics_phase_c` to `peer_correspondence_plan`): 42 plans.
Read from: plan-state blocks, `job_queue.jsonl` (open jobs by `plan`, gate via `job_gate.gate_status`), `decisions.jsonl` (only 2 decisions open in the whole ledger, D-1371 and D-1400, neither on these plans), `data/flow_switches.json` (67 of 84 known switches true; off: hold_filter, obs_grades, stand_span, own_prior, give_back, tension_reopen, ask_back, stand_check, train_fork_shadow, noted_show, noted_move, stand_view_integrity, stand_view_anchor, closing_words_recall, why_lesson, book_bag_no_aim, seat_resolver), `Nascence_Control_Panel.ps1` env lines, code constants. Du is stopped, so live-hour and row gates are frozen. Nothing was changed.
Proof legend: `PS X` = `python ~/.claude/skills/plan-state/plan_state.py show X`; `JQ X` = `python ~/.claude/skills/job-queue/job_queue.py list --plan X`; `jq J-n` = `job_queue.py show J-n`. Gate numbers are have/need from `job_gate.gate_status`.

Key: S = standing doc right? (Y, N, partly, omitted).

| Plan | True state | S | Waiting for (number) | Proof |
|---|---|---|---|---|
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

## Counts by state (42 plans)

| State | Count | Plans |
|---|---|---|
| Finished / closable | 2 | maths_method_hints_levels_18_up_DRAFT, music_learning |
| Waiting on evidence | 21 | epistemics_phase_c, error_pathway, executive_world_grounding, factory_flow_plan, idle_prompt_first_person, item_and_population_factories, journal_consolidation_pyramid, lane2_curiosity, layered_goals, living_world_upgrade, maths_of_mind_atlas (a date), measurement_to_action, memory_as_a_service, memory_knowledge, memory_levels_plan, memory_multiway_linking, memory_review_adoption, nature_observation..._J-3483, object_epistemic_loop, object_permanence, peer_correspondence_plan |
| Switched off, awaiting flip | 2 | garden_upgrade, hands_friction |
| Waiting on founder | 4 | idle_thought_ask, ignition_promotion_build, learning_from_the_past, memory_correctness_check |
| Still to build or test | 12 | follow_line, friction_and_self_evidence_plan, guidance_learning, jsondu, judge_seat_reliability, judgement_visitor, lane2_the_witness, literal_will, mineness_self_voice_centroid, moe_seat_benchmark, own_act_grounding, pec1_entity_world |
| Parked | 1 | god_function_split |

## Corrections to plan_standing_2026-12-09.md

Wrong group (8): guidance_learning (founder -> test; D-1279 ruled), idle_prompt_first_person (to-build -> evidence; switched on 12-09), journal_consolidation_pyramid (off -> evidence; week_all_entries ON), literal_will (evidence -> lab test first), memory_knowledge (off -> evidence; nothing to flip), memory_multiway_linking (off -> evidence; ASSOC_VERIFY=shadow set), music_learning (evidence -> nothing owed), peer_correspondence_plan (off -> evidence; peer_notes ON).
Partly right (3): learning_from_the_past (J-5687 flip already made), hands_friction (WRIST_MISHEARD already set; only NAG_CAP left), factory_flow_plan (also 17 switches off).
Omitted entirely (2): maths_method_hints_levels_18_up_DRAFT, memory_correctness_check (the doc counted 121; 127 .md files exist).
Stale-open jobs whose work is already done (close candidates, not closed): J-5825, J-5117, J-5687, J-5555 (flip part), J-5560, J-5557, J-5655 (flip part), J-5637 (flip part).
Stale plan-state text: factory_flow_plan (33 vs 67 switches on), follow_line (return_sittings now ON), memory_multiway_linking (ASSOC_VERIFY set), memory_levels_plan (J-5234, J-5666 done), jsondu (J-5710, J-5711 done), friction (J-5743 done).
Gate-unit note: most row gates read "unit undeclared: counts rows" in job_gate; live-hour gates share one heartbeat count (361.6 h on some, 159.5 or 89.2 on others, since different `since` bases), so compare have/need per job, not across jobs.

## Plans with no owner (no open job, no gate, not waiting on anything)

- god_function_split (parked; its reopen test has no job)
- music_learning (running; nothing owed)
- pec1_entity_world (Phase 1 unbuilt and unowned; section 5 founder questions have no decision)
- hands_friction D-1030 "read the older sketch family first" (no job)
- maths_method_hints_levels_18_up_DRAFT (finished; only a stale founder job J-5825 left)
Date-gated rather than evidence-gated: maths_of_mind_atlas J-4025 (2027-01-02), object_epistemic_loop J-3439 (12-10), judge_seat_reliability J-5286 (12-04).
