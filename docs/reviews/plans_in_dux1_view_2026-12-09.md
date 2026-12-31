# Plans and ideas seen with DuX1 in view, 2026-12-09

Founder ruling (chat): want all DuX1 strengths (linking, who said what, history) "and probably more"; look at all plans with DuX1 in view so we are not hamstringing ourselves.

Read from estate cards, plan-state `next:` lines, ledger findings and selected sections. Plan bodies were not read whole, code was not checked, closed plans in `docs/completed` and `docs/shelf` were not reviewed. Verdicts are Claude's (inferred). No status changed, nothing built.

Verdicts: **A** = unblocks something parked or limited by flat stores. **B** = improves a build; shape it for DuX1. **C** = no difference.

## What DuX1 does not do

- It does not enlarge the model window (`docs/staged/dux1_live_essay_box.md`, "What it gains").
- It does not retrieve better. F-6025: relation routes did not beat word match on word-answerable questions; the one gain came from the time window. F-6076: no relation passed the held-out rule in any stratum.
- It cannot recover a source nobody recorded. Only 12.45 percent of fragments had any lineage when measured (F-3314).
- It is lab only. Nothing in Du reads it, and a live reader still needs a ruling.
- Parent, subject and source links already fit in `memory_edges`. So most B items need ids and sources stamped **now, in a DuX1 shape**, and need not wait for DuX1 to go live.

Strictly, no plan is hard-blocked today. The A items are limited rather than stopped.

## Shortlist, ranked

| # | Plan | V | The limit (evidence) | Needs from DuX1 |
|---|---|---|---|---|
| 1 | shm_spine, one identity per drop (J-5696, J-5751) | B | An item cannot be a fragment, person and place at once outside the lab (F-6398); lineage is thin (F-3314). D-1272: identity first. | Permanent id minted at write; `derived_from` with order; reuse by reference. Make J-5751's resolver emit DuX1 ids. |
| 2 | question_cargo, closure_producer, curiosity_goals_dreams, web_hand, study_note_purpose | B | A finding is stored as text, title and time, with no source ids or confidence; his own study notes count as world grounds (F-5954). | Claim records with source, origin and claim status; `derived_from` to grounds; "retelling" distinct from "event". |
| 3 | memory_correctness_check (with measurement_to_action) | B | It must compare a claim with records of events, not later retellings. Current check cannot say wrong (F-6766). | Origin and `derived_from` so retellings can be excluded; served set as links; verdict as a rating hidden from Du. |
| 4 | cat_dux1_subject, cat_observations, perceptual_identity, object_permanence, dux1_entities_beyond_cat (parked), pec1_entity_world | A | Identity is untested: no sighting fell in a tom visit (F-6440). The world hands him object ids, so he never decides sameness. Entity design parked. | Entity key, two accounts (world truth hidden, his own), revision pin, may-be-same claims with no merge, one-door visibility. PEC-1 Phase 1 should show whether this beats SQLite before any live use. |
| 5 | object_epistemic_loop (with emissary_lane2) | A | A real hypothesis of his was unreachable from memory: nested in a world JSON file while nearby thoughts never linked to it (F-5294). | Hypothesis, observation and test records linked both ways; earned property labels with source. Gain is record keeping, not search (F-6025). |
| 6 | learning_from_the_past (ask ledger, I-0221) | B | Next ask should build on the last; measure is chain depth per question. | Ask, answer (labelled belief) and later thought as a chain with revisions. Shape the ledger this way from the start. |
| 7 | guidance_learning, challenge_comes_back (built), common_ground, error_pathway, epistemics_phase_c | B | "Suppress with history, never overwrite" is the stated rule; challenges sit in their own JSONL; a past read was one string overwritten in place (social_world_school). | Speaker on every claim; disputed, contradicted, withdrawn states; revisions. |
| 8 | memory_levels_plan, memory_multiway_linking, journal_consolidation_pyramid, dream_overhaul, dream_redesign_collision | B | Dreams kept no record of which tensions fed them (multiway doc; may be since fixed); dream retellings were fed back, one reversing its origin (F-3656). `memory_links` has no kind, id or provenance (F-6045). | Ordered brackets; gist-to-source links; generated origin that survives rewording. |
| 9 | Judging records: teacher_grade, decoupled_judge_pattern, judge_seat_reliability, second_voice_judge, second_voice_paths, design2_objection_test | B | A ruling's cycle_id does not identify the thought judged (F-3700); verdicts could not join training rows (F-3011). | One rating per rater, never averaged, hidden from Du; pinned to the exact revision judged. Founder side only (D-0434). |
| 10 | dux1_live_essay_box (I-0234) | B | None today; SQLite holds it. | Ordered membership and links on a passage. A cheap first live-shaped case, not an urgent one. |

Rulings that DuX1 alone does **not** reopen: D-1129 (edge writer; its defeater is a retest showing missing edges limit retrieval), D-1341 (no per-coordinate origin until a named reader wants it; item 3 or 5 could become one), D-0782 (model swap), D-1343 (broadcast trigger).

## What is needed, in order

1. Keep the lab sound: J-5833 (stale path, CHAPTER type; F-6788), J-5711 volume rebuild.
2. Stamp at write on Du's side: a permanent id, `derived_from`, speaker or process, event-or-retelling. Every day without this is history DuX1 cannot recover (items 1, 2, 3, 8). New writers in items 2, 6 and 7 should carry these fields.
3. Claim records with status and revision (items 2, 6, 7).
4. One read door that applies visibility; ratings by others never reach Du (items 3, 4, 9).
5. Entity key, tested by PEC-1 Phase 1 against SQLite and an event log (items 4, 5).
6. Only then ask the founder for a live reader or writer (D-0905: text journal is derived; D-1023: cold archive authoritative only on conditions).

## Strengths beyond linking, who said what and history

From `docs/reviews/jsondu_format_spec.md` sec 3.3 to 3.8 and the lab work. Some are built in the lab, some are design only; check the spec before relying on one.

- Confidence from several raters side by side, each with method, time and visibility.
- Uncertainty as a state: unknown, unobserved, disputed, contradicted.
- Per-record visibility, so one record can serve the world, Du and the auditors without copies.
- "As he knew it then": revision pins and separate event, experienced, recorded, revised times.
- Brackets: one item in many groups, ordered, without copying; a situation retrieved whole from any member.
- Same-thing and stands-for claims without merging (F-6316).
- Links about links; relation tiers (observed, precedes, influences, causes) never silently upgraded.
- An answer states what is missing or unreachable and why (F-6303).
- Validator rules, for example no graded prediction without an observation.
- Several spaces and embeddings per record, each naming its model, so a model swap is traceable.
- Tracing: what rests on this claim, and which products came from this factory (F-6304).
- Cold archive with checksummed restore (F-6047: hot database 26 to 29 percent smaller, total disk slightly larger).

## Every other plan, one line each

All verdicts below are C unless marked "b minor" (worth using DuX1 field names; no reason to wait).

- DEFERRED_PLANS: C (infrastructure, audit and index)
- J-4350_dreamer_ram_guard: C (infrastructure, audit and index)
- affect_drives: C (affect and body signal)
- affect_drives_item_c_somatic_note: C (affect and body signal)
- affect_drives_item_d_satisfaction_normalisation: C (affect and body signal)
- affect_drives_item_e_labeling_accessibility: C (affect and body signal)
- affect_drives_item_g_va_steering: C (affect and body signal)
- ambiguity_window: C (loop, pacing and runtime behaviour)
- arousal_carried_affect_build: C (affect and body signal)
- capacity_to_commit: b minor: stand revisions fit; existing ledger holds them
- cat_hole: C (world content and hands)
- cat_overhaul: C (world content and hands)
- closure_law: C (loop, pacing and runtime behaviour)
- code_hand: C (world content and hands)
- cognitive_geometry: geometry was limited by labels, not storage (I-0228)
- condensed_thought: model output quality, not storage
- continuous_stream: C (loop, pacing and runtime behaviour)
- conversational_action_bridge: C (loop, pacing and runtime behaviour)
- conversational_redirect: C (loop, pacing and runtime behaviour)
- curiosity_ignition_question: C (loop, pacing and runtime behaviour)
- data_store_hygiene: C (infrastructure, audit and index)
- deed_reading: model reading of intent; labels owed
- dosed_coupling: C (loop, pacing and runtime behaviour)
- dosed_coupling_raised_dose: C (loop, pacing and runtime behaviour)
- drawing_hand: C (world content and hands)
- du_prompt_model_benchmark: C (model, prompt and seat tests)
- du_recall_lens_upgrades: retrieval; F-6025, F-6076
- dux1_edge_writer: parked by D-1129; a format does not create the missing edges
- dux1_stream_harvest: parked; one lab converter, do after step 2
- emotion_rethink: C (affect and body signal)
- executive_world_grounding: prompt separation of now versus recalled
- factory_flow_plan: b minor: streams already stored as DuX1 records in lab (F-6304); fragments carry no source or confidence
- follow_line: prompt tuning; storage side is under question_cargo
- friction_and_self_evidence_plan: C (loop, pacing and runtime behaviour)
- garden_upgrade: C (world content and hands)
- god_function_split: code layout
- hands_friction: C (world content and hands)
- idle_prompt_first_person: C (model, prompt and seat tests)
- idle_thought_ask: C (model, prompt and seat tests)
- ignition_promotion_build: C (loop, pacing and runtime behaviour)
- item_and_population_factories: C (world content and hands)
- jsondu: the DuX1 plan itself; the order above applies to it
- judgement_visitor: C (loop, pacing and runtime behaviour)
- lane2_curiosity: C (loop, pacing and runtime behaviour)
- lane2_the_witness: b minor: percept records already provenance-stamped; align names
- layered_goals: b minor: goal wordings never overwritten; cycle id is not a lineage key
- literal_will: b minor: intent has its own key; no change needed
- living_world_upgrade: C (world content and hands)
- maths_method_hints_levels_18_up_DRAFT: C (world content and hands)
- maths_of_mind_atlas: pre-registered fit on existing logs; do not change the source mid-window
- memory_as_a_service: b minor: this is the one door a DuX1 read would go through; retrieval itself unchanged
- memory_knowledge: b minor: corrections as linked annotations suit revisions
- memory_review_adoption: b minor: edit logs come with revisions
- mineness_self_voice_centroid: C (affect and body signal)
- moe_seat_benchmark: C (model, prompt and seat tests)
- music_learning: C (world content and hands)
- nature_observation_outside_the_study_design_J-3483: C (world content and hands)
- own_act_grounding: C (loop, pacing and runtime behaviour)
- peer_correspondence_plan: C (loop, pacing and runtime behaviour)
- pre_speech_pipeline_latency: C (loop, pacing and runtime behaviour)
- prompt_manager: b minor: prompt version as the `via` of each product
- prompt_program: C (model, prompt and seat tests)
- prompt_registry: b minor: prompt id as factory identity
- prompt_seat_routing: C (model, prompt and seat tests)
- prompt_writer_llm: C (model, prompt and seat tests)
- pursuits: b minor: standing text is overwritten by design; history would be free
- ramses_second_tier: C (infrastructure, audit and index)
- real_hearing: C (world content and hands)
- reasoning_battery: C (model, prompt and seat tests)
- self_interrogation: b minor: "why this thought arose" is a lineage read
- self_rating_redesign: b minor: showing his own episodes whole needs item-answer-correction links; existing logs join on item_id
- sleep_as_a_mode: C (loop, pacing and runtime behaviour)
- sleep_dream_redesign: night prompt wording
- social_world_school: C (world content and hands)
- sound_world_expansion: C (world content and hands)
- spark_and_loops: waits on deed reading; not a storage limit
- spatial_perception: C (world content and hands)
- stand_kinds_and_accumulation: b minor: deed links (J-4449) should use permanent ids
- strings_and_sheets: C (world content and hands)
- t4_watershed: C (loop, pacing and runtime behaviour)
- t5_procedural: C (loop, pacing and runtime behaviour)
- technical_positioning_audit: C (infrastructure, audit and index)
- test_coverage_characterisation: C (infrastructure, audit and index)
- the_consciousness_program: index of builds; source tags covered by item 8 and step 2
- tiny_bonsai_tricks_benchmark: C (model, prompt and seat tests)
- train_split_merge: b minor: cargo is already typed entries with provenance; use the same ids
- transport_manager: b minor: delivery log cannot be joined to what was delivered (F-3900); a logged id fixes it
- tuples_in_a_new_light: parked (D-1341); no named reader yet
- within_cycle_reentry: C (loop, pacing and runtime behaviour)
- witness_wonder_repetition_redesign: C (loop, pacing and runtime behaviour)
- wood_upgrade: C (world content and hands)
- world_shelf_gap: C (world content and hands)
- wrist_device: C (world content and hands)

Note on `t4_watershed`, `t5_procedural`, `peer_correspondence_plan`, `own_act_grounding` and `closure_law`: C on the card; each keeps records that should take the step 2 fields when next touched.

## Open ideas (117)

| Verdict | Ideas |
|---|---|
| A (needs this kind of store) | I-0230 entities, I-0121 relationships as objects with interpretation history, I-0111 causal debt (limited by missing lineage, F-3314) |
| B (shape for DuX1) | I-0223 stream harvest, I-0234 essay chapters, I-0221 ask ledger, I-0226 provenance additions, I-0171 rerun register, I-0109 and I-0155 coalition and consequence tracing, I-0110 error-source attribution, I-0114 pathway diversity, I-0140 and I-0142 evidence ledger and deed audit, I-0194 contradiction audit, I-0093 remembered letters, I-0090 reading his identity estate, I-0144 remembered-versus-known, I-0169 degraded-epoch ledger |
| DuX1 design itself | I-0181, I-0182 (J-5502), I-0227, I-0228, I-0206 MK2 |
| Unchanged by a format | I-0218 (D-1129), I-0125 and I-0126 weave (need a writer, not a store), I-0145 RAM indexes, I-0078 and I-0076 recall (F-6076) |
| C | all remaining open ideas (world content, measurement lenses, perception, archaeology questions, tooling) |

The C row was judged from the one-line idea listing only.
