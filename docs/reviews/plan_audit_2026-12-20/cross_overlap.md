# Cross-plan pass: overlaps, duplicates, contradictions (2026-12-20)

Read-only. Du was running. No model calls, no ledger or plan edits.

Labels: **[V]** verified by me in this pass (what I opened or ran is named). **[R]** taken from a group report in this folder, not re-checked by me. **[I]** my inference or proposal. Every merge, split or retire below is a proposal for Travis.

## 1. Short answer

The estate has fewer separate problems than plans. Most of the plans wait on one of four shared things:

1. An independent judge (both panel seats are one model).
2. A world or human signal that says "you were wrong" (almost none arrives).
3. A way to tell whether a change helped Du (no outcome measure).
4. A reliable reading of one sentence of his (being worked on, and the one cluster that is moving).

Building more plans around 1 to 3 will not move them. One test on each would.

## 2. Five cross-plan findings that no single group report joins

### 2.1 The repetition rise has two candidate causes that arrived on the same boot [V]

Read from `data/grounding_injection_shadow.jsonl` (my script), boot lines in `data/nascence.log`, `data/idle_prompt_samples.jsonl`, git log, the ollama params blob and `core/model_client.py`.

| Window | n | median cos_recent_max | circling | double_repeat |
|---|---|---|---|---|
| 11-29 to 12-02 | 2,279 | 0.616 | 0.0% | 0.6% |
| 12-02 to 12-09 | 1,229 | 0.624 | 0.2% | 1.4% |
| boot 12-10 22:23 | 248 | 0.675 | 2.0% | 4.0% |
| boot 12-11 21:31 | 924 | 0.681 | 4.3% | 11.0% |
| 12-13 to 12-18 | 411 | 0.671 | 3.6% | 10.9% |
| since 12-18 | 2,610 | 0.698 | 3.5% | 9.2% |

- The 12-10 boot was the first to load **both** the first-person idle prompt (commit 3f780212; system prompt hash 753a342d is the same at the 12-10 and 12-11 boots) **and** llama-server on the hot lane (commit 5df45e49, D-1422).
- ollama's `qwen3.5:9b` params are `presence_penalty 1.5, top_k 20, top_p 0.95`. `_hot_llama_payload` sends only temperature and max_tokens. I found no penalty set in `scripts/supervisor.py`.
- F-7041 (the live read behind the first-person worry) and F-7298 do not mention the engine. No finding or decision mentions `presence_penalty` for this; the only hits are the Ramses sampler items (F-7064, J-4657).
- Plans that see the same rise and explain it differently or not at all: idle_prompt_first_person, factory_flow_plan, train_split_merge (names the engine), loop_metabolism, deeds/actions (acting also jumped at 12-11, "no engine change found"), witness repetition, night thoughts. [R]
- What it does not show: which cause, or how much. Other changes rode the same boot. The effect of the sampler values is inferred.
- **One test answers several plans [I]:** replay the same idle prompts on llama-server with and without the three values. It also bears on the D-1217 defeater (concentration back within 5 points of 45.4): one group report re-built the measure and got 25.2 / 27.8 / 40.0 percent over the last three windows [R].

### 2.2 The "no readout" rule was relaxed; plans still design around the old one [V]

- D-1421 (Travis, 12-09): Du may be shown confidence and other gauge values that are his own. "D-0434 is under reconsideration: a gauge-by-gauge review is owed."
- 55 plan or staged docs cite D-0434. One cites D-1421 (`arrival_hook.md`). Counted by grep.
- I found no job for the owed review (grep for D-1421 and "gauge-by-gauge" in `job_queue.jsonl`).
- Affected designs: measurement_to_action (arm 1 dropped on D-0434), core_affect_and_appraisal (whether a need may reach him), teacher_grade, somatic note, second_voice_judge, self_rating_redesign.
- Proposal [I]: run that one review before any of these designs further.

### 2.3 Closure: the written law and the live path disagree [V]

- `closure_law.md` section 1 point 3: the judge stays separate from the writer; only an independent "met" writes a fragment.
- `judge_off_closure_gate` is on (D-1433, Travis): no model is asked and his own `settled: yes` closes. `core/closure.py` records `his_own_settling`.
- F-7581: of 26 earlier gate yeses, 9 truly answered, 8 echo (Claude labels).
- Six places own "what counts as finished": closure_law, closure_producer, pursuits (close judge retired, D-1273), measurement_to_action arm 3, dream_overhaul `dream_met`, question_cargo `settled`. capacity_to_commit holds a seventh for stands. [R for the list]
- Proposal [I]: fold closure_law and closure_producer into one plan with one table (loop type, who says met, live or shadow), and write D-1433 into the law. The other plans point at that table.

### 2.4 One model sits in both judge seats, and the plans queue behind each other [V]

- `core/judge_panel.py`: `JUDGE_1 == JUDGE_2 ==` :11440 falcon3:7b.
- Switched off in `data/flow_switches.json`: judge_off for active_imagination, closure_gate, curiosity_worth, dream_resolution, episodic_buffer, evidence, goal_conflict, lane2_coherence, lane2_metaphor, self_interrogation, voice_fidelity, what_changed.
- J-5033 (two different-family seats) is open, `needs_hands`, needs Du down.
- D-1334 (Travis): keep replacing the panel with a second voice. F-7236: that design misses both bars. So the judge items deferred until "the new plan is tried" have no exit unless Travis says the defeater has fired.
- Waiting on the seats: followline_structured_judge Phase 1, prompt_writer_llm, moe_seat_benchmark, judge_seat_reliability, D-1453's revisit, any two-voter agreement bar. [R]
- Proposal [I]: one lab window for J-5033 is the highest-reuse job here. Until then, stop writing bars that need two voters.

### 2.5 Boredom: the one lever that tested positive is one a ruling retires [V]

- F-6754 (rerun): the boredom felt-note raises move and world acts from 2.1 to 29.2 percent on mid-thread prompts. Naming hands does not make him choose them.
- D-0663 (Travis): adopt one world-cue mechanism; felt notes retire once shadow data is in. The felt-note code is still live (`nodes/inner_monologue_node.py` about line 3488).
- The work is spread over idle_executive_plan (on the shelf, with open J-6088), boredom_redirection_research (completed), continuous_stream Rail C, spark_and_loops, hands_friction.
- D-0663's defeater already lists "if retiring the felt note..." so the F-6754 result belongs in front of J-6088.
- Proposal [I]: one owner (spark_and_loops is the live plan) that carries D-0663, F-6754 and J-6088.

## 3. Overlap clusters and proposed duties

| Cluster | Plans | Proposal [I] | Evidence |
|---|---|---|---|
| Asking him for what is missing | ask_for_the_missing_argument, self_asking, ask_what, ask_back_live_trial, own_act_grounding s.8, D-1430 | One asking channel (the built `ask_back` seed line, one rate limit), owner self_asking. missing_argument is already "one family inside self_asking". ask_what keeps its record only (D-1591). | [V] plan text; `ask_back` is not in flow_switches; D-1430 has a design owner and no build job |
| Reading his sentence | sentence_meaning, sentence_reader_rollout, deed_reading, literal_will, ambiguity_window | sentence_reader_rollout owns reading; deed_reading owns the decision to act. Fold sentence_meaning in. Park literal_will Phase 1 and ambiguity_window B/C. D-1440 (clear Phase 0 to 1) then needs superseding, not silence. | [V] D-1440, D-1603; [R] overtaken-by claim |
| Acting with a hand | motor_system, volition, actions_manager_overhaul, actions_expansion, maker_hands, noticing_and_doing | motor_system is the only forward design; the built ones become its base record. | [R] |
| Closing loops | see 2.3 | Merge the two closure plans. | [V] |
| Claim, confidence, "was I wrong" | knowledge, provenance_labels, own_act_grounding, epistemic_state_spec, error_pathway, memory_correctness_check, recall_confidence_graded_loss, epistemics_phase_c, object_epistemic_loop | At least four confidence word sets exist: provenance words (`core/provenance.py`), KNOW/THINK/SUSPECT/GUESS (`core/epistemic_state.py`), own-act standings (`data/own_act_links.jsonl`), and the knowledge lab's confidence and conviction. Make knowledge the owner of one set (extends D-1503). Retire epistemic_state_spec. Park memory_correctness_check (its file is never written, F-7514 [R]). | [V] modules and files |
| Is memory useful | du_capability_assessment (J-6318), consciousness J-5732, reasoning_battery (J-5740), three_loop demo A, du_recall_lens_upgrades, memory_as_a_service, meaning_retrieval, cognitive_geometry | Two shared things only: one answer key (meaning_retrieval) and one memory-on/off harness (J-6318). Every retrieval variant is an arm on them. | [R]; [V] jobs open |
| Retrieval structures with no consumer | tuples_in_a_new_light, ghost_tuple_index, world_factories_P0 memory index, dux1_edge_writer | Retire ghost_tuple_index; F-4782 answers the chord idea. No new index until an arm beats wording. | [V] F-4782 |
| DuX1 | jsondu, pec1_entity_world, cat_dux1_subject, dux1_entities_beyond_cat, dux1_live_essay_box, dux1_stream_harvest, dux1_edge_writer, record_built_prompts, factory_flow W2 to W4 | Fold the design-only dux1 notes into jsondu as sections. `core/dux1n_door.py` has no caller but the switch table. First consumer stays J-6072. | [V] grep, F-7143 |
| Choosing what gets attention | transport_manager, ignition_promotion_build, inner_monologue_examination (idle_allocator), noticing_and_doing part 3 | Three selectors, none acting (`TRANSPORT_LIVE` and `PROMOTION_LIVE` False). Pick one to go live or park two. | [V] flags |
| Lane 2 name | lane2_the_witness, lane2_curiosity, emissary_lane2, lane2_lab, lane_architecture_FULL, second_voice_paths | `obs_lane2` is on, so the Witness verdict does not reach him. dosed_coupling's Witness cup and technical_positioning's planned Lane 2 consumer are dead as written. Update both. | [V] switch; [R] consumers |
| Needs and wants | core_affect_and_appraisal, affect_drives, affiliation_system_plan, layered_goals, commitment_and_values, self_direction_program | Ownership is already ruled (D-1609, D-1610). No merge. Move affiliation's unbuilt Part B under core_affect and mark the card. | [V] ruling text; [R] Part B |
| Stands | capacity_to_commit, commitment_and_values, stand_kinds, friction | commitment_and_values section 10 already splits duties well. Only the capacity_to_commit tidy (D-1609) is owed. stand_kinds code still runs under a retired doc. | [V] table |
| Sleep and dream | sleep_dream_plan, sleep_dream_redesign, dream_overhaul, dream_redesign_collision, sleep_as_a_mode, arrival_hook | Retire sleep_dream_plan. Fold redesign's still-live trigger text into sleep_as_a_mode. collision is the dream engine section of overhaul. arrival_hook to night pair to jsondu is one chain blocked on one re-test (J-6113, J-6072). | [R]; [V] jobs open |
| T4 and identity | t4_redesign_plan, t4_self_authoring_spec, t4_watershed, identity_estate, axiom_draft_v3 | t4_watershed is the one T4 plan; the two older ones become history. | [R] |
| Sounds | strings_and_sheets, sound_likeness, real_hearing, sound_causality | sound_likeness and real_hearing are phases of strings_and_sheets, both blocked on the same "do the six axes match an ear" test. | [R] |
| Prompts and seats | prompt_program, prompt_registry, prompt_manager, p0_provenance_coverage, prompt_flow_map, prompt_seat_routing, moe, du_prompt_model_benchmark, tiny_bonsai, prompt_writer | prompt_program is the index. Retire p0_provenance_coverage (built) and keep flow_map as data, not a plan. Merge the three benchmark plans' fixtures into one bank, and mark the leaked-answer fixtures void. | [R] |
| Master indexes | master_by_idea, master_by_psychology, self_direction_program, shm_spine, technical_positioning, INDEX, DEFERRED_PLANS, estate map | `docs/reviews/master_results.md` is 7 lines with no result rows. Keep the estate map (generated) and self_direction_program (the live one). Freeze the two master matrices until a row can be filled. | [V] file |
| Lookup routes | web_hand, encyclopedia object, wrist_device Phase C | Do not build the third route while lookups total 3 ever. | [R] |

## 4. A test from one plan that answers another

| Result | Answers |
|---|---|
| F-6975 / F-7132: record form with grammar parses 260 of 260, no accuracy gain [V] | moe grammar-loop worry, followline structured judge form, prompt_writer form enforcement. Do not expect better judgement from structure. |
| F-7557: the usage test fails because shared theme explains the apparent use [V] | Any "did he use the injected line" bar: train_courier freight, transport_manager, question_cargo uptake, guidance behaviour. All need a near-in-time mismatch control. |
| F-7568 (job J-6394): an "is this about this thought" step passes a shuffled control [V text] | Candidate fix for T4 and second-voice relevance. Run on falcon only; not tried on those [I]. |
| F-7143 PEC-1: plain stores answer as correctly as DuX1; DuX1 costs more at scale [V] | No retrieval case for dux1_entities_beyond_cat or cat_dux1_subject. DuX1's case must be its own stated purpose. |
| F-4782: whole-chord matching fails a shuffled null [V] | ghost_tuple_index, tuples Lens 4, D-0636's wait. |
| F-7304: all forced-choice self-rating arms fail [V] | self_rating_redesign is answered; do not use self-confidence in epistemics_phase_c or closure. |
| F-6754: felt-note moves him; named hands do not [V] | hands_friction, spark_and_loops, J-6088. |
| 2.1 sampler replay (not yet run) [I] | first-person, loop_metabolism, train length, witness repetition, D-1217 defeater. |
| F-2568: contention turns a 2 s query into 30 s [V text] | pre_speech lane waiting, data_store_hygiene. |

## 5. Is any of it unsolvable?

My reading [I]:

- **"A small local judge is the outside check."** Not solvable with one model in both seats, and weak with two small ones (F-7035, F-7236 [R]). Where code or a world fact can check (maths, deeds, a looked-up source), things close. Where only a model can, they do not.
- **"He learns he is wrong only by losing."** Sound as a law, but nearly nothing is at risk: no correction since July, wager measures a constant 0.5 [R]. That is a supply problem, not an unsolvable one. Deeds that can fail are the supply (motor_system, fallen tree, garden).
- **"Prove a change made him better."** No plan has this. Settle for named behaviour counts (deeds per running hour, repetition, causal wording) with a control, and say so once, centrally.

## 6. Housekeeping found while checking [V]

- J-5740 (reasoning battery) is `open` / `ready`, but `reasoning_battery.md` line 55 records the founder parking it on 12-09. A job run could pick it up.
- The deliberation grounder is off (`core/deliberation.py` `ENABLED = False`, D-1217). Plans that still describe it as running or plan on it (study_notes grounded mode, lane_architecture_FULL, emissary leak gate, thought_grounding status) should say so [R for the list].
- D-1430 is a general founder direction ("ask, do not fail") filed under a completed plan's ledger tag; its only design owner is staged and jobless.

## 7. Not checked

- I did not re-read the 31 group reports whole. Cluster rows marked [R] rest on them and on the digest.
- Shelf plans were not all audited by any group (cognitive_ledger_plan, drowsiness_phase, idle_executive_plan, geometry_tuple_index, speech_thought_concurrency and others). I opened only idle_executive_plan's ledger lines.
- The sampler replay in 2.1 was not run (no model calls allowed). The llama-server default values were not read from the running process.
- F-7041's causal-wording and "The" opener figures were not recomputed.
- I did not check whether any retire candidate has a code reader that would miss its doc.

## Refutation pass

Second agent, read-only, 2026-12-20. No model calls. One read-only GET of `http://127.0.0.1:11433/props` (server settings, no generation). **[V]** = I opened or ran it. **[I]** = my inference.

| # | Claim | Verdict |
|---|---|---|
| 1 | Repetition rise: two candidate causes | partly |
| 2 | D-1421 review owed, not queued | holds |
| 3 | Closure law against the live path | holds (with limits) |
| 4 | One judge model, deferred work has no exit | partly |
| 5 | Felt note is the one lever; no owner | partly |
| 6 | Asking designs duplicate | partly |
| 7 | Four confidence vocabularies | partly |
| 8 | Memory harnesses share key and harness | partly |
| 9 | DuX1 notes fold into jsondu | holds |
| 10 | Tests in one plan answer others | partly |
| 11 | J-5740 open and ready though parked | holds |
| 12 | Three selectors; retire list | partly |

**1. partly.**
- [V] Daily double_repeat from the shadow file: 0.2 to 3.3% up to 12-09, 4.3 to 11.5% from 12-11. Boots 12-09 07:30, 12-10 22:23, 12-11 21:31. Both commits fall between the first two.
- [V] Running llama-server settings: top_k 40, top_p 0.95, min_p 0.05, presence_penalty 0, repeat_penalty 1. ollama blob: presence_penalty 1.5, top_k 20, top_p 0.95. So **top_p did not change**. presence_penalty and top_k did, and min_p 0.05 is probably new (ollama default not checked).
- [V] 110 commits landed between the 12-09 07:30 and 12-10 22:23 boots (count limits lifted, whole-text changes, gauges hidden, others). "Two candidate causes" is a short list I cannot defend; F-7041 itself says the cause is not isolated. The replay is still a good test, but a null would leave many causes.

**2. holds.**
- [V] D-1421 text; 55 plan or staged docs cite D-0434, 1 cites D-1421; no job, finding or idea names the review.
- Limit: D-1421 is "for now", covers only Du's own values, and D-0434 still binds until the review. Citing D-0434 is not wrong by itself.

**3. holds, with limits.**
- [V] `judge_off_closure_gate` true; `core/closure_gate.py` settle_yes: judge off means no model, his yes resolves, mode "observer", and `record_line_settled` writes his own words. A lookup yes therefore now writes a line memory, not a lookup one.
- Limit: the line arm never blocked on a judge even before D-1433 (closure_law 4b; closure_producer line 39). The dream arm's computed judge is still independent (and shadow only).
- The merge is a proposal; I did not check each other "close owner".

**4. partly.**
- [V] Both seats are falcon3:7b :11440; 12 judge_off switches; J-5033 open, needs_hands.
- [V] Missed: **J-6185 is done** (F-7489). phi4 in the seat also fails (0 of 40 yes on real grounds). `second_voice_judge.md` `next:` still lists it as to do.
- "No exit" is too strong: the plan already carries a question for Travis (has D-1334's defeater fired). It is unanswered.
- J-5033 does not unblock the second-voice deferred jobs (J-3522, J-4278, J-4450, J-5087, J-5111), and judge_seat_reliability and decoupled_judge_pattern name other next steps. It does gate followline Phase 1, prompt_writer and moe. By F-7093 it also needs positive labels before it can pick seats.
- Several stations were paused for having no reader (D-1433, D-1457), not because of the single model.

**5. partly.**
- [V] F-6754 numbers hold (move and world 2.1 to 29.2%), offline, on the old system prompt.
- "The one lever" is not true as worded. F-3877/F-3878 (and D-0663's own text): the reading redirect goes with 50.6% read against 19.2% (observational). F-6754 E14: added lines, a neutral one too, raised all-kinds acts (+12.5).
- D-0663 retires the felt note only after shadow data, with a defeater about movement and reading. J-6088 is about repeat_record picks and a Stage 1 question, not the felt note itself. Neither spark_and_loops nor hands_friction names D-0663.

**6. partly.**
- [V] missing_argument says it is one family inside self_asking and already plans to use the ask_back channel. ask_back is built, off, and `data/ask_back.jsonl` does not exist.
- No live-ask build job for D-1430, but record-only work toward it is done (J-5906, J-6006, J-6032). self_asking S1 record-only is also built (J-6323) although its header says "nothing built".
- ask_back asks "how do I know", not for a missing slot, so the channel is shared but the question is not a duplicate.

**7. partly.**
- [V] The four word sets exist (own-act standings in the data: "checked by me once", "unchecked, mine", "told to me").
- `epistemic_state_spec` is already in `docs/completed/`, and its code is live (orchestrator ledger; recall_wager gates on SUSPECT and GUESS). Retiring the doc changes nothing.
- F-7514 is about part B's empty log only. Part A (J-5847) is still owed and J-6081 is the listed next step. "Park the plan" does not follow from it.

**8. partly.**
- [V] J-6318 and J-5740 open/ready; J-5732 needs_input and already says to reuse the J-5275 harness.
- They ask different things. J-6318 needs a key from event records (does behaviour change without memory). meaning_retrieval's key is claim-to-passage. The battery tests reasoning, with one memory arm. One harness may be shared; one answer key will not serve J-6318. [I]

**9. holds.** [V] No file in core or nodes uses `core/dux1n_door.py` except the `flow_switch.py` description (scripts and a test do). F-7143 as stated; it also says it does not show DuX1 adds nothing. The fold is a proposal.

**10. partly.** [V] The finding texts hold. The transfers are wider than the tests: F-6975 is one pair-reading task on 35 labels; F-4782 tests chords as predictors of valence and arousal, and ghost_tuple_index is already in `docs/completed/`; F-7304 is two small models and one wording, on self-rating picks, so it does not speak to closure by his settled yes. F-7557 keeps a small signal above chance.

**11. holds.** [V] status open, autonomy ready, plan line 55. The job briefing also carries "PARKED", so an agent that reads it whole would see it. The status is still wrong.

**12. partly.**
- [V] TRANSPORT_LIVE and PROMOTION_LIVE False; `core/idle_allocator.py` is shadow only. (TRANSPORT_LIVE gates nothing: there is no delivery code.) Other choosers do act (ignition, couriers).
- [V] **The retire list is stale:** sleep_dream_plan, t4_redesign_plan, t4_self_authoring_spec, ghost_tuple_index and prompt_manager_p0_provenance_coverage are all already in `docs/completed/`. A grep of core, nodes and scripts for the doc names found nothing.
- sound_likeness waits on a judge that can hear; real_hearing waits on a founder go for the microphone. Section 3's "both blocked on the same test" is not what their `next:` lines say.
