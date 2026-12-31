# Retire and merge proposal, 2026-12-20

Proposals only. Nothing was moved or edited. Basis: each A and B plan's `plan-state` block (headers too for most A plans; bodies not read whole), open jobs matched on the job `plan` field, and the cited decisions. "Retire" = move to `docs/completed/`. The 107 plans already in `completed/` need no retiring. Job lists are slug matches: a job filed under another slug would be missed. Several code comments point at these paths (e.g. `core/needle_triage.py:6`, `core/model_client.py:88`, `core/closure.py:94`), so fix pointers when moving.

## A. Retire outright (16)

| Plan | Why | Move or keep first |
|---|---|---|
| plans/emotion_rethink | Retired by Travis 12-19; `core_affect_and_appraisal` supersedes | Nothing open. `scripts/_test_j1316_mood_arousal_gate.py` names it |
| staged/stand_kinds_and_accumulation | Retired by Travis 12-19; `commitment_and_values` supersedes | J-4450 (still filed under this slug), J-6411; D-0810, D-0767, D-1318, D-1536 stay binding |
| staged/self_relate_pass_archived | Pass archived | Revive condition travels with the file; code removal is restart-gated |
| staged/condensed_thought | Parked by Travis (D-1553); twin off | D-1553 defeater stays in the ledger |
| staged/J-4350_dreamer_ram_guard | D-1520 retired its two jobs | Guard stays in code, default off; D-0761 defeater |
| staged/maths_method_hints_levels_18_up_DRAFT | Applied (D-1379) | J-5991; demotion defeater (line 47) |
| staged/conversational_redirect | Live, no open job, D-1152 defeater clean (F-6561) | Check restored-farewell fix loaded |
| staged/challenge_comes_back | Built and on | J-5830 (reads return rows) |
| plans/executive_world_grounding | Built and live since 09-02 | J-4307; D-0068 defeater never properly tested |
| plans/wood_upgrade | Live; only a read owed | J-4934 |
| plans/sound_world_expansion | Built; J-4250 done, though its block still says pending | D-0500 defeater (not triggered, F-4492) |
| staged/DEFERRED_PLANS | `shelf/` now does its job | First move each re-check trigger to its shelf plan, incl. idle self-loop reopen mark 0.754 and needle triage (now called) |
| shelf/judgement_docket | Closed by D-1552 | Nothing |
| shelf/pulse_manager_wiring_plan | Its own title says folded history | Note steps 3-4 (phase gate) in `sleep_as_a_mode` or `continuous_stream` |
| shelf/component_swap_identity | Already folded into `model_swap_aba_test` s.9b | J-5759; D-0782 |
| staged/pec1_entity_world | Test done: no gap shown (F-7143), no open job | One line in `jsondu`; Phase 2 (enforcement) undecided |

## B. Consolidate (ordered by how much it simplifies)

All sit under `self_direction_program` where they concern goals, affect or action. "Fold" = the named plan becomes a section, and the old file goes to `completed/`.

**B1. New `model_seats_and_judges`** (folds 10)
- For: which model sits in which seat, and whether a judge can be trusted.
- Built: seat table and resolver (off), benchmark harness, prompt-writer lab, record-only second voice; both seats are falcon3.
- Folds: moe_seat_benchmark, judge_seat_reliability, du_prompt_model_benchmark, tiny_bonsai_tricks_benchmark, prompt_writer_llm, prompt_seat_routing, second_voice_judge, design2_objection_test, followline_structured_judge, decoupled_judge_pattern.
- Carry: J-5033, J-5326, J-5587, J-5854, J-6344; D-1445, D-1530, D-1543, D-1370, D-1012. Ask whether D-1334's defeater has fired (F-7236). Mark the 14 leaked-answer fixtures void. J-5033 does **not** unblock the deferred second-voice jobs.
- Keep separate: prompt_registry (CLAUDE.md rule), prompt_manager, prompt_program (index).

**B2. `motor_system`** (folds 8)
- For: acting with a hand: trigger, knowledge, judge, act.
- Built: wrist, web, code, drawing, errand hands; motor_system itself is design only.
- Folds: maker_hands, drawing_hand, code_hand, bossyboots_hand, noticing_and_doing, hands_friction, wrist_device, web_hand.
- Carry: J-5585, J-6051, J-6243; hands_friction J-5729/J-5649; D-1535, D-1029, D-1030, D-1033, D-1001, D-1004, D-1005, D-1527. BossyBoots pairing is Travis's hands. Keep the built-hand facts as one "what exists" table.

**B3. `jsondu`** (folds 6)
- For: DuX1, the native file form and everything that would write it.
- Built: lab prototype and `dux1n_door` (switch off); nothing in Du reads it.
- Folds: cat_dux1_subject, dux1_edge_writer, dux1_entities_beyond_cat, dux1_live_essay_box, dux1_stream_harvest, record_built_prompts.
- Carry: J-4742, J-5203, J-5986, J-6072; D-1129 (no edge writer unless a retest shows the gap), D-1468..D-1475; three essay-box questions.

**B4. `affect_drives`** (folds 5)
- For: delivery of affect into Du (D-1610 keeps it beside core_affect; needs and theory stay there).
- Built: items A, B, C live; D, E shadow; G parked.
- Folds: items_c, d, e, g sub-plans, arousal_carried_affect_build.
- Carry: J-5787, J-6016, J-6017; D-1555 reopen condition, D-1485 (ruled; step-4 flip separate), D-0861, D-0871.

**B5. `sleep_as_a_mode`** (folds 4; retitle it sleep and dream)
- For: the night: sleep stages, night mind, dreams, night matching.
- Built: night mind and dormant layer on; collision dream and frontier offload live; night hook record-only.
- Folds: sleep_dream_redesign, dream_overhaul, dream_redesign_collision, arrival_hook.
- Carry: J-6113; J-6072 stays in jsondu; D-1303, D-1335, D-0399; arrival hand-read.

**B6. `sentence_reader_rollout`** (folds 4)
- For: reading one sentence of his, then deciding whether to act.
- Built: S3 reader drives his hands; deed vote live.
- Folds: sentence_meaning, deed_reading, literal_will, ambiguity_window.
- Carry: J-6332, J-6343; D-1603; **D-1440 (literal_will Phase 1 cleared, never built)** must be carried as owed or superseded by Travis; D-1320.

**B7. `follow_line`** (folds 2)
- For: returning to an open line. Built: live, closure writes live.
- Folds: question_cargo, follow_line_why_redesign.
- Carry: D-1563 (ruled), J-5595/J-5604 reads, the queued flip of FOLLOW_LINE to shadow (check it is still wanted), F-6895 wiring call.

**B8. `self_asking`** (folds 3)
- For: one channel and one rate limit for asking for what is missing.
- Built: S0, S1 record-only; ask_back built, off.
- Folds: ask_for_the_missing_argument, ask_what (A0 record), ask_back_live_trial; also the ask-back section (not the whole) of own_act_grounding.
- Carry: J-6324, J-6329, J-6079, J-6379; D-1430, D-1591.

**B9. `strings_and_sheets`** (folds 3)
- For: sound as measured strings, and whether they match an ear.
- Built: extractor, shadow mix, string columns.
- Folds: sound_likeness, real_hearing, shelf/fragment_carries_the_string.
- Carry: J-5369, D-1044, F-5661; microphone go (Travis); SOUND_COORD_MATCH stays off.

**B10. `knowledge`** (folds 3)
- For: claims, sources, confidence; one set of confidence words (D-1503).
- Built: K1 to K3 in lab; provenance phases 1, 2.
- Folds: provenance_labels, epistemics_phase_c, memory_correctness_check.
- Carry: J-2581, J-5243, J-6081, J-5847, D-0532. memory_knowledge stays until its Stage A and shadows are read (D-1503).

**B11. `lane2_the_witness`** (folds 2) and `shm_spine` (folds 1)
- Witness: observer only since 12-02. Folds lane2_curiosity, witness_wonder_repetition_redesign. Carry J-3522, J-3553, J-4518, J-4872, J-6182, J-5324, J-6074; D-0427 floor has tripped (0.336 vs 0.35); D-0909.
- shm_spine folds second_voice_paths (D-1314 design). Carry J-5676, J-5943, J-6422, J-6147; D-1547.

**B12. `cat_overhaul`** (folds 2): cat_hole, cat_observations. Carry J-2492, J-2496, J-2498, J-5772, J-6019, J-6075; cat_hole flip and food are Travis's calls (D-1497).

**B13. `closure_law`** (folds 1): closure_producer. One table: what closes, who says so, live or shadow. Carry J-5656, J-6258; D-1562 (ruled: clock restarts), D-1433, D-0614.

**B14. `dosed_coupling`** (folds 1): dosed_coupling_raised_dose. Carry J-4997, J-6423; D-1525 (keep rules and flag on).

Not proposed: a commitment merge (D-1609 already splits duties; only the capacity_to_commit tidy is owed), and merging core_affect with affect_drives (D-1610).

## C. Status block needs correcting only

| Plan | Fix |
|---|---|
| completed/deliberative_retrieval_plan | Only the probe exists |
| completed/affiliation_system_plan | Part B never built; give it to core_affect or close |
| completed/curiosity_burst_plan | Never built |
| completed/modulation_field_plan | Used only by a test |
| completed/two_lane_architecture_plan | Superseded |
| completed/world_material_consolidation_plan | Filing is fully on |
| plans/curiosity_goals_dreams | Item 2 returns a neutral score |
| plans/dosed_coupling | Raised dose on (D-1525); Witness cup off |
| plans/memory_multiway_linking | J-5589 and J-5538 done |
| staged/memory_as_a_service | J-5563, J-5646 done; only J-3432 left |
| staged/closure_law | No judge asked; his yes closes (D-1433) |
| staged/jsondu | Door built and merged, switch off |
| staged/own_act_grounding | On, not off; flip job J-5560 still open |
| staged/motor_system | Research review written, changes not applied |
| staged/self_asking | S0, S1 done |
| staged/mineness_self_voice_centroid | Built and logging |
| staged/item_recall | Live |
| staged/reasoning_battery | J-5740 open and ready though parked 12-09: set it needs_input |
| staged/second_voice_judge | J-6185 done |
| plans/self_interrogation | D-1557 ruled: keep two-family bar |
| staged/object_epistemic_loop | D-1558 ruled: stay log-only |
| staged/idle_prompt_first_person | open_decisions D-1560 is ruled |
| staged/self_rating_redesign | Check whether F-7304 already answers the trial |
| shelf/golden_spiral_recall | Theta is live |
| shelf/investigation_deepening | Recap line live; beachcombing is back |
| shelf/drowsiness_phase | Section 2 built |

## Only Travis can decide

1. literal_will Phase 1: build it, or replace D-1440.
2. Shelf plans you parked with reopen conditions: keep parked (assumed here) or retire, e.g. cognitive_ledger_plan, in_world_companion_mind, speech_thought_concurrency.
3. relation_vocabulary and investigation_deepening: their reopen conditions look met.
4. Keep both new master matrices (master_by_idea, master_by_psychology) beside self_direction_program, or one index only.
5. Has D-1334's defeater fired (second voice)?
