# Retire and merge, version 2 (2026-12-20)

For a future session with no memory of today. Proposals only. Nothing was moved or edited.

Replaces `../plan_audit_2026-12-20/retire_and_merge.md` (v1), which was written before the founder's rule and before the area research in this folder.

**Rule used.** A failed test is never a reason to retire. A plan moves to `docs/completed/` only if:
- **FAILED**: the idea itself failed;
- **RECORD**: the file is purely a finished record; or
- **TAKEN OVER**: another plan holds all of it and carries the idea on.

Parking (a reopen condition, file stays on the shelf or staged) is not retiring.

**Labels.** V = I checked a file, code line or ledger row for this document. A = taken from an area file or v1, not re-checked. I = inferred. U = unknown.

## 0. Short answer

- **No plan is retired because its idea failed.** The area files find only narrow claims failed (for example, self-report proves a factual answer). No plan rests only on such a claim. (A)
- Of v1's 16 "retire outright": 8 can still move (some need something carried first), 2 become part of a merge, 6 stay where they are.
- v1's "consolidate" list folded many plans into a few large ones. The research mostly says: **give plans one shared question, record or test, and keep the files apart.** Several v1 folds are dropped or reversed.
- Before any move: copy what is listed, then fix code comments and tests that point at the old path (v1 names `core/needle_triage.py`, `core/model_client.py`, `core/closure.py`). (A)

## 1. v1 section A re-judged

### 1a. Can move

| Plan | Ground | Carry first | Change from v1 |
|---|---|---|---|
| plans/emotion_rethink | TAKEN OVER by `core_affect_and_appraisal` (retired by Travis 12-19) | core_affect says it supersedes this file (V); constructed emotion and the tension-judge row are already in core_affect (V). Carry the point that its experiments A to C cannot pass or fail the idea. `scripts/_test_j1316_mood_arousal_gate.py` names it (A) | None in outcome. The idea is unproven, not failed |
| staged/stand_kinds_and_accumulation | TAKEN OVER by `commitment_and_values` (Travis 12-19) | Rulings D-0810, D-0767, D-1318, D-1536 are already in the new plan (V). Put its still-running gates into `capacity_to_commit`'s state (goals area, A). J-4450 is still filed under this slug and deferred on the second voice judge (V). Add hard negatives (same topic, not done) to the achievement judge | J-6411 is filed under `layered_goals`, not here (V) |
| staged/self_relate_pass_archived | RECORD of an archived pass | The revive condition ("only with a form that can say no"). Note the idea (relate reading to himself) in the school "what reading leaves behind" plan. Code removal is restart-gated (A) | Now needs the idea noted elsewhere. It was never fairly tested |
| staged/J-4350_dreamer_ram_guard | RECORD: built, tested, off; D-1520 retired J-4937 and J-4938 (V) | Both revisit conditions: D-1520 (engine set back to yi, or a restart under 2 GB free with the 26B) and D-0761 (V). The guard stays in code | None. No area file covers it |

### 1b. Can move after something is written elsewhere

| Plan | Ground | Carry first | Change from v1 |
|---|---|---|---|
| staged/DEFERRED_PLANS | TAKEN OVER by the shelf files, once each trigger is in its own file | Idle executive (reopen mark 0.754, `scripts/idle_selfloop_defeater_check.py`), pulse manager trigger, modulation field (waits on the pulse manager), needle triage trigger, pursuits tiebreak note, and the 07-03 additions, including bond_to_travis's vanish test (V). Check v1's claim that needle triage is now called (U) | Longer carry list |
| shelf/pulse_manager_wiring_plan | TAKEN OVER, **not yet** | Steps 3 and 4 (phase gate) and their trigger. Neither `continuous_stream` nor `sleep_as_a_mode` mentions a phase gate today (V). Its own next line supersedes steps 3 and 4 only if sleep's switches go live and hold | v1 said retire outright. "Pace by state" is sound and untested |
| shelf/component_swap_identity | TAKEN OVER by `model_swap_aba_test`, **not yet** | Section 9b of that plan says the accepted pre-registration table **in this file** governs where they differ (V). Copy the table first. Also D-1178, D-0782, J-5759 (open); J-5361 is done (V) | v1 missed the dependency. Moving now would move the governing table |
| staged/pec1_entity_world | TAKEN OVER by `jsondu`, **not yet** | `jsondu` does not mention PEC-1 (V). Write in the four store rules, that they were never tested as enforced, the next test (generated attempts to break them), "DuX1 costs more", and the undecided Phase 2 | **v1's reason ("test done, no gap shown") is not allowed.** All stores were at ceiling, so the test could not separate them, and it tested lookup, not DuX1's purpose |

### 1c. Part of a merge, not a retirement on its own

| Plan | Now | Carry | Change from v1 |
|---|---|---|---|
| staged/maths_method_hints_levels_18_up_DRAFT | One "maths lessons" record with `arithmetic_lessons_spec` and the 10-17 hints (both in completed) | D-1379 defeater (stuck with no way back), the demotion rule, the offline ladder sweep. J-5991 is open though the flag is in the launcher (A) | "Harder items make error possible" is sound and untested live |
| staged/challenge_comes_back | Combine with `common_ground` into "what became of what was said" | J-5830 will not fill; the trigger sees only 14 held claims. One labelled set of human turns | Never fired, so the idea is unexercised |

### 1d. Keep where it is (v1 said retire)

| Plan | Why it stays | Do instead |
|---|---|---|
| staged/condensed_thought | Parked by Travis (D-1553) with a reopen condition (V). Parked is not finished; the phase 0 miss says little about the idea | Keep parked. Its return_sittings section is a separate live feature (A) |
| staged/conversational_redirect | The half about the earlier line resuming was never tested. This is the founder's test for the thought area | Keep live; its evidence goes to the "return" group. J-5366 is done (V) |
| plans/executive_world_grounding | The test is wrong: J-4307 waits for row count, not conflicts | Share one question with `object_permanence`; lab replay of made conflicts. D-0068 defeater stays |
| plans/wood_upgrade | Live, with a read owed (J-4934, open, V); deeds-with-cost is unproven | Keep; its hands go in the unused-hands table |
| plans/sound_world_expansion | Built; "gives him things to notice" is unproven and no target rates exist | Keep. J-4250 is done (V); the block still says pending. D-0500 defeater stays |
| shelf/judgement_docket | What closed was the sealed-ruling experiment (D-1552, Travis; blind drift 0.317 against a 0.30 line, F-7248) (V). The one-silent-queue idea was not tested by it (I) | Stay on the shelf. If moved later, carry the queue idea into the judge plans first. D-1552 revisit condition stays |

## 2. v1 section B re-judged

"Keep apart" means do not fold the files.

| v1 | Now | What changed and why | Carry |
|---|---|---|---|
| B1 one `model_seats_and_judges` (10 plans) | **Split into shared pieces.** (a) Seat evidence: prompt_seat_routing, du_prompt_model_benchmark, moe_seat_benchmark. (b) Judge cards: decoupled_judge_pattern, judge_seat_reliability, the look-alike test in du_capability_assessment. (c) Judge readings as records: followline_structured_judge, record_built_prompts. (d) One written judge and bank entry check used by all. Keep apart: prompt_writer_llm, second_voice_judge (identity question), design2_objection_test (hold and reshape), prompt_registry, prompt_manager | Ten plans asked different questions. tiny_bonsai is split: control vector to affect, held-rate to prediction, curvature walk to memory, trick work parked | J-5033 (score error overlap), J-5326, J-5587, J-5854, J-6344; D-1445, D-1530, D-1543, D-1370, D-1012. Do not treat Follow Line Phase 0 as passed. Old Defeater scores (before 12-20) stay void; the leaked answers are now out of the fixtures. D-1334 is Travis's |
| B2 fold 8 into `motor_system` | **Mostly dropped.** motor_system holds one shared labelled sheet (M0) and one unused-hands census. maker_hands takes the maker side of code_hand; code_hand stays for safety. drawing_hand, bossyboots_hand, web_hand, wrist_device stay. hands_friction is reshaped into the census. noticing_and_doing stays; only its part 3 (choosing) joins "attention choice" | Unused hands have different causes, and most were never tried | As v1: J-5585, J-6051, J-6243, J-5729, J-5649; D-1535, D-1029, D-1030, D-1033, D-1001, D-1004, D-1005, D-1527. Keep one "what exists" table. BossyBoots pairing is Travis's |
| B3 fold 6 into `jsondu` | **Fold 4 side notes** (dux1_entities_beyond_cat, dux1_edge_writer, dux1_live_essay_box, dux1_stream_harvest) plus pec1 (1b). Keep cat_dux1_subject as the test subject. record_built_prompts goes to B1(c) | Memory area; record_built_prompts is about judge and prompt records | J-4742, J-5203, J-5986, J-6072; D-1129, D-1468..D-1475; three essay-box questions. Name DuX1's purpose bar. The edge writer stays parked |
| B4 fold 5 into `affect_drives` | **Fold 4**: items c, d, e, g. arousal_carried stays separate, under core_affect | It changes what the number is, not how it reaches him | J-5787, J-6016, J-6017; D-1555, D-1485, D-0861, D-0871. Item d's wanting and liking question also goes to core_affect and commitment. Item e: no naming store before the persistence read |
| B5 fold 4 into `sleep_as_a_mode` | **Dropped.** Keep sleep_dream_redesign, dream_redesign_collision, sleep_as_a_mode; reshape dream_overhaul; arrival_hook becomes the candidate stage of the chain with sleep_as_a_mode 3.8. Add one shared plan, "what the night gives the day" | Each holds a different idea; none has a night-to-day test | J-6113; D-1303, D-1335, D-0399; arrival hand read. From completed/sleep_dream_plan: the outcome aim and the self-revision gates (not built, Travis) |
| B6 fold 4 into `sentence_reader_rollout` | **Keep, smaller.** One reading plan: rollout owns reading, deed_reading owns acting, literal_will keeps grammar and corpus. sentence_meaning becomes history; ambiguity_window becomes one question inside it | Deeds area agrees on one plan | J-6332, J-6343, J-6419; D-1603, D-1320; **D-1440** (cleared, never built: build or replace is Travis's). Keep the ambiguity replay figures |
| B7 fold question_cargo into `follow_line` | **Reversed.** question_cargo hosts "return to unfinished business"; follow_line stays as tuning record. follow_line_why_redesign can close as TAKEN OVER by his own WHY (D-1427), not as failed | Return is the untested founder question | D-1563, J-5595, J-5604, F-6895; D-1427 reopens a labelled second-voice remark if his own reasons prove thin. Check the queued FOLLOW_LINE flip is still wanted |
| B8 fold 3 plus own_act section into `self_asking` | **One asker and rate limit; two ideas kept.** ask_what and ask_for_the_missing_argument become cases; ask_back_live_trial stays its own trial with a random hold-out; own_act's ask-back section may move; investigative_action_loop's "what would settle this" joins | "How do I know?" and "who or where?" are different ideas | J-6324, J-6329, J-6079, J-6379; D-1430, D-1591 |
| B9 sounds into `strings_and_sheets` | **Agreed**: strings_and_sheets, sound_likeness, real_hearing; ear test first | Music listening (school) also belongs here. No area file judged shelf/fragment_carries_the_string (U) | J-5369, D-1044, F-5661; SOUND_COORD_MATCH off; microphone go is Travis's |
| B10 fold 3 into `knowledge` | **Different members.** memory_correctness_check with memory_knowledge improvements 1, 3, 4 (D-1503), and epistemic_state_spec, share knowledge's one claim record. provenance_labels **stays**. epistemics_phase_c **goes to school** with self_rating_redesign. own_act and object_epistemic_loop feed the record, files kept | Source labels are a memory question; "does he know what he does not know" is school | J-2581, J-5243, J-6081, J-5847, D-0532. epistemic_state's live ledger stays (read by other code, A). memory_knowledge stays until Stage A and shadows are read |
| B11 Witness absorbs 2; shm_spine absorbs 1 | **Dropped.** lane2_curiosity joins curiosity_ignition_question as one "curiosity" plan; witness_wonder_repetition_redesign joins "loops" with continuous_stream Rail C and loop_metabolism; the Witness stays alone and reshaped. second_voice_paths stays (shm_spine was not checked) | These are three questions | J-3522, J-3553, J-4518, J-4872, J-6182, J-5324, J-6074, J-5676, J-5943, J-6422, J-6147; D-0909, D-1547, D-1314. D-0427's floor has tripped |
| B12 fold 2 into `cat_overhaul` | **Fold cat_hole as parked** (D-1164 reopen condition). cat_observations may move for the record writer, but the "same cat" question stays with perceptual_identity; do not promote the writer yet | Promotion would hand him the cat's identity | J-2492, J-2496, J-2498, J-5772, J-6019, J-6075; D-1497 |
| B13 closure_producer into `closure_law` | **Agreed**: one table of what closes, who says, what evidence | | J-5656, J-6258; D-1562, D-1433, D-0614 |
| B14 raised_dose into `dosed_coupling` | **Unchanged, but not re-judged**: no area file covers it | The flag is True in `core/coupling_rides.py` (V); the sub-plan's block still says OFF | J-4997, J-6423 (open, V); D-1525 and its 60% revisit line |

v1's two non-merges stand: no commitment merge, and core_affect and affect_drives stay separate (D-1610).

## 3. Moves the area files add that v1 did not have

| Plan | Proposal | Ground | Carry |
|---|---|---|---|
| plans/curiosity_goals_dreams | Close as a container | TAKEN OVER once items 2, 3 are in the curiosity plan and item 4 in sleep and dream | Item 2's method failed, not the idea |
| plans/social_world_school | Close as a container | TAKEN OVER once items 1, 4 are in the peer plan, item 3 in school, item 2 is ruled on | Ask Travis first whether losing indoor world calls was meant. D-0220, D-0395, open jobs |
| completed records that need only a note | curriculum_grounding_40 ("replaced by"), prompt_flow_map (dated snapshot), prompt_manager_p0_provenance_coverage (closing note) | RECORD, already in completed | No move |
| plans/pursuits, later | Fold into layered_goals as "interest" at its next rewrite | TAKEN OVER later | 0 resolved is a fault of the end condition, not the idea |
| fieldcraft + practical_school; study_note_purpose + study_notes_plan threads; self_rating_redesign + epistemics_phase_c | Shared questions ("deeds from books", "what reading leaves behind", "does he know what he does not know") | Merges, not retirements | J-2491, J-4283; D-1094, D-1095; D-1377 |

Other shared items that are tests or records, not file moves: one with/without/swapped replay harness (memory J-6318, affect, thought, senses, social); "return to unfinished business"; "attention choice"; "percept reach and leak"; "claims against the record" (identity); "school held-out test"; "world truth and consequence"; "cue to deed". Details are in the area files. Where two areas propose a harness, build one.

## 4. v1 section C (status blocks): what changes

All of v1's list still reads as status fixes only, with these changes (A unless marked):

- affiliation_system_plan: partly built. **Do not close** Part B; it stays parked under its vanish-test condition, and core_affect holds the general bond question.
- curiosity_burst_plan: never built; keep the idea as a case inside spark_and_loops.
- modulation_field_plan: "built, not wired".
- deliberative_retrieval_plan: not completed; its idea folds into meaning_retrieval.
- self_rating_redesign: F-7304 does not answer it; two models, one wording.
- Add: dosed_coupling_raised_dose says flag OFF; code says True (V). sound_world block says J-4250 pending; it is done (V). memory_knowledge Stage B retired (D-1393). reasoning_battery: do not run J-5740.

## 5. Only Travis can decide

1. D-1440 (literal_will Phase 1): build or replace.
2. Shelf plans you parked with reopen conditions: assumed parked. Includes whether D-0055's condition for euclidean_memory_plan is met.
3. relation_vocabulary and investigation_deepening: v1 says reopen conditions look met. No area file checked this (U).
4. Keep both master matrices beside self_direction_program, or one index.
5. Has D-1334's defeater fired?
6. Whether the judgement docket's queue idea is still wanted.
7. social_world_school item 2: were indoor world calls meant to stop?

## Not checked

Plan bodies were not read whole. Job lists are those named in v1 and the area files; only a few dozen were re-read today. Plans not named in v1 or an area file (for example the code and process group, indexes) were not re-judged. Area-file figures were not re-run.
