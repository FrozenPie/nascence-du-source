# Nascence — Plan Files & Evidence Audit

**Generated:** 2026-12-31 07:11 UTC, by
`C:\Users\USER\.claude\skills\plan-files-audit\plan_files_audit.py`. Read-only, deterministic
(no LLM) — regex extraction of every backtick-quoted `path/like/this.py[:NNN]`/`.jsonl`/`.json`
reference in each plan doc, resolved against the real filesystem. Companion to `plan_index.py`
(stage) and plan_overlap_audit_2026-08-23.md (cross-plan) — this is the plan-vs-codebase layer: does the file a plan
claims to have built actually exist, and does its claimed evidence log actually have data in it, or
is it empty?

**Status markers:** `[OK]` — confirmed on disk (data files also show a line-count/empty signal).
`[MISSING]` — claimed but not found anywhere in `core/`, `scripts/`, `nodes/`, `data/`, `hud/`,
`deploy/`, `tests/`. `[MISSING (proposed)]` — every mention of this filename in the plan is preceded
by "candidate" — the plan is floating a name, not claiming it was built; the real implementation may
have landed under a different name (check the plan's own disclaimer). `[AMBIGUOUS]` — the basename
exists in more than one non-backup/lab/archive location; candidates listed, not auto-resolved.
`[BACKUP-ONLY]` — exists only inside a backup/snapshot/profile copy, not live — treat its evidence
signal (if shown) as historical, not current.

**Idea** per plan is pulled from its memory file's frontmatter description (already written,
capturing the plan's thesis/problem statement) — not re-derived here.

---

# 163 plans scanned. 1213 code-file refs, 438 data-file refs.
# 42 claimed code files MISSING. 50 claimed data files MISSING.
# 0 data files exist but are EMPTY (built but never run/collected).
# 9 plans reference no code/data files at all (pure design docs).

## Claimed code files that don't exist
- `detector_v0.py` — claimed by **conversational_action_bridge**
- `core/curiosity_competence.py` — claimed by **curiosity_goals_dreams**
- `lab_env.py` — claimed by **data_store_hygiene**
- `core/memory/ghost_weaver.py` — claimed by **emissary_lane2**
- `core/witness_loop.py` — claimed by **lane2_the_witness**
- `nodes/witness_node.py` — claimed by **lane2_the_witness**
- `dynamics.py` — claimed by **memory_levels_plan**
- `core/reentry.py` — claimed by **self_interrogation**
- `core/dream_charge.py` — claimed by **sleep_dream_redesign**
- `core/world_calls.py` — claimed by **social_world_school**
- `core/reentry.py` — claimed by **the_consciousness_program**
- `core/device_sync.py` — claimed by **bossyboots_hand**
- `prompt_registry.py` — claimed by **curiosity_ignition_question**
- `idea_log.py` — claimed by **drawing_hand**
- `analyze_combined_J1119.py` — claimed by **dream_overhaul**
- `run_J-1148_judge_shadow.py` — claimed by **dream_overhaul**
- `run_J1125_judge_shadow.py` — claimed by **dream_overhaul**
- `test_J-1139_resume_helpers.py` — claimed by **dream_overhaul**
- `lab_env.py` — claimed by **du_capability_assessment**
- `test_p_deterministic_fact_anchoring.py` — claimed by **du_recall_lens_upgrades**
- `test_q_shape_constrained_prediction.py` — claimed by **du_recall_lens_upgrades**
- `scripts/think_split_equivalence.py` — claimed by **god_function_split**
- `seed_curiosity.py` — claimed by **god_function_split**
- `seed_founder.py` — claimed by **god_function_split**
- `seed_goals.py` — claimed by **god_function_split**
- `seed_knowledge.py` — claimed by **god_function_split**
- `seed_place.py` — claimed by **god_function_split**
- `seed_sound.py` — claimed by **god_function_split**
- `split_metrics.py` — claimed by **god_function_split**
- `nodes/idle_thought/attempt_action.py` — claimed by **hands_friction**
- `prompt_registry.py` — claimed by **item_recall**
- `scripts/du_pulse_reask.py` — claimed by **learning_from_the_past**
- `nodes/idle_thought/after_thought_outdoor_look.py` — claimed by **nature_observation_outside_the_study_design_J-3483**
- `core/epistemic_eval_shadow.py` — claimed by **object_epistemic_loop**
- `prompt_registry.py` — claimed by **prompt_manager**
- `scripts/_test_prompt_pools_lint.py` — claimed by **prompt_manager**
- `scripts/prompt_replay.py` — claimed by **prompt_manager**
- `nodes/idle_thought/seed_part_act_questions.py` — claimed by **questions_around_acts**
- `tests/test_self_relate_pin_j3341.py` — claimed by **self_relate_pass_archived**
- `clap_naming.py` — claimed by **sound_likeness**
- `ribbon_heavyweight.py` — claimed by **strings_and_sheets**
- `measure_J-4565.py` — claimed by **witness_wonder_repetition_redesign**

## Claimed data/evidence files that don't exist
- `labels.json` — claimed by **conversational_action_bridge**
- `findings.jsonl` — claimed by **data_store_hygiene**
- `job_queue.jsonl` — claimed by **data_store_hygiene**
- `witness_shadow.jsonl` — claimed by **lane2_the_witness**
- `memory_levels_evolution_shadow.jsonl` — claimed by **memory_knowledge**
- `supersession_shadow.jsonl` — claimed by **memory_knowledge**
- `data/world_calls.jsonl` — claimed by **social_world_school**
- `web_lookup_log.jsonl` — claimed by **web_hand**
- `_index.json` — claimed by **arrival_hook**
- `data/ask_back.jsonl` — claimed by **ask_back_live_trial**
- `data/ask_back.jsonl` — claimed by **ask_for_the_missing_argument**
- `data/ask_slot.jsonl` — claimed by **ask_for_the_missing_argument**
- `data/ask_back.jsonl` — claimed by **ask_what**
- `data/errand_log.jsonl` — claimed by **bossyboots_hand**
- `data/logs/cat_hole_shadow.jsonl` — claimed by **cat_hole**
- `data/code_hand_log.jsonl` — claimed by **code_hand**
- `T8_skim_key.jsonl` — claimed by **deed_reading**
- `data/drawing_log.jsonl` — claimed by **drawing_hand**
- `CHANGES.jsonl` — claimed by **factory_flow_plan**
- `prompt_flow_map.jsonl` — claimed by **factory_flow_plan**
- `data/code_hand_log.jsonl` — claimed by **hands_friction**
- `data/drawing_log.jsonl` — claimed by **hands_friction**
- `data/switches_loaded.json` — claimed by **launcher_tv**
- `data/talk_log.jsonl` — claimed by **launcher_tv**
- `data/ask_ledger.jsonl` — claimed by **learning_from_the_past**
- `code_hand_log.jsonl` — claimed by **maker_hands**
- `data/drawing_log.jsonl` — claimed by **maker_hands**
- `eye_log.jsonl` — claimed by **maker_hands**
- `image_engine_log.jsonl` — claimed by **maker_hands**
- `data/logs/self_gauge_shadow.jsonl` — claimed by **measurement_to_action**
- `data/logs/recall_world_check.jsonl` — claimed by **memory_correctness_check**
- `mineness_voice_shadow.jsonl` — claimed by **mineness_self_voice_centroid**
- `config.json` — claimed by **moe_seat_benchmark**
- `data/nature_look_log.jsonl` — claimed by **nature_observation_outside_the_study_design_J-3483**
- `data/epistemic_eval_shadow.jsonl` — claimed by **object_epistemic_loop**
- `data/logs/out_of_nowhere_shadow.jsonl` — claimed by **out_of_nowhere**
- `data/ask_back.jsonl` — claimed by **own_act_grounding**
- `data/consolidation_judge_revised_shadow.jsonl` — claimed by **post_restart_checks**
- `data/switches_loaded.json` — claimed by **post_restart_checks**
- `data/wrist_boxes_log.jsonl` — claimed by **post_restart_checks**
- `data/wrist_boxes.json` — claimed by **project_boxes**
- `data/wrist_boxes_log.jsonl` — claimed by **project_boxes**
- `data/prompt_seat_shadow.jsonl` — claimed by **prompt_seat_routing**
- `data/logs/act_question_answers.jsonl` — claimed by **questions_around_acts**
- `data/doubt_record.jsonl` — claimed by **second_voice_paths**
- `data/notice_record.jsonl` — claimed by **second_voice_paths**
- `data/remind_record.jsonl` — claimed by **second_voice_paths**
- `bonsai4b/phase1_outputs.json` — claimed by **tiny_bonsai_tricks_benchmark**
- `data/wrist_notices.jsonl` — claimed by **wrist_device**
- `prompt_registry.jsonl` — claimed by **wrist_device**

## Per-plan detail

### affect_drives (plans)
**Idea:** 🟢 LIVE (verified 2026-08-29): Item A (felt-state preamble) graduated to live 2026-07-06 — core/schema.py:1048 reads FELT_PREAMBLE=True, data/felt_preamble_log.jsonl actively growing, retroactive gate audit 2026-08-24 confirmed it holds. Item B (carried-state display) also graduated live 2026-08-29 per D-0069, riding Item A's flag. Items C (SOMATIC_NOTE), D, E, G remain unbuilt, matching the plan's own low-priority ranking for them.
**Code files:**
- [AMBIGUOUS] `affections.py` -> candidates: core/affections.py, data/_lab/J-5740/code/core/affections.py
- [AMBIGUOUS] `arousal.py` -> candidates: core/arousal.py, data/_lab/J-5740/code/core/arousal.py
- [OK] `core/affect_labeling.py`
- [OK] `core/climate_engine.py`
- [OK] `core/heavens.py`
- [OK] `core/left_lane.py`
- [OK] `core/mood.py`
- [OK] `core/node_base.py`
- [OK] `core/orchestrator.py`
- [OK] `core/schema.py`
- [OK] `core/sensorium.py`
- [OK] `core/world_clock.py`
- [AMBIGUOUS] `homeostasis.py` -> candidates: core/homeostasis.py, data/_lab/J-5740/code/core/homeostasis.py
- [AMBIGUOUS] `inner_monologue_node.py` -> candidates: nodes/inner_monologue_node.py, data/_lab/J-5740/code/nodes/inner_monologue_node.py
- [OK] `nodes/executive_node.py`
- [OK] `nodes/reflection_node.py`
- [AMBIGUOUS] `run_nascence.py` -> candidates: scripts/run_nascence.py, data/_lab/J-5740/code/scripts/run_nascence.py
- [AMBIGUOUS] `satisfaction.py` -> candidates: core/satisfaction.py, data/_lab/J-5740/code/core/satisfaction.py
- [AMBIGUOUS] `somatic.py` -> candidates: core/somatic.py, data/_lab/J-5740/code/core/somatic.py
**Data/evidence files:**
- [OK] `data/felt_preamble_log.jsonl` -> data/felt_preamble_log.jsonl (96360 lines)
- [OK] `data/satisfaction_log.jsonl` -> data/satisfaction_log.jsonl (215338 lines)
- [AMBIGUOUS] `satisfaction_state.json` -> candidates: data/satisfaction_state.json, data/_trash/20261229/labs/20261030_134626/satisfaction_state.json, data/_trash/20261229/labs/20261030_172716/satisfaction_state.json, data/_trash/20261229/labs/20261030_172720/satisfaction_state.json, data/_trash/20261227/labs/20261028_074834/satisfaction_state.json, data/_trash/20261227/labs/20261028_074853/satisfaction_state.json, data/_trash/20261227/labs/20261028_074911/satisfaction_state.json, data/_trash/20261227/labs/20261028_074916/satisfaction_state.json, data/_trash/20261227/labs/20261028_082823/satisfaction_state.json, data/_trash/20261227/labs/20261028_082828/satisfaction_state.json, data/_trash/20261227/labs/20261028_082915/satisfaction_state.json, data/_trash/20261227/labs/20261028_082919/satisfaction_state.json, data/_trash/20261227/labs/20261028_083106/satisfaction_state.json, data/_trash/20261227/labs/20261028_090434/satisfaction_state.json, data/_state_ring/20261217_234050/satisfaction_state.json, data/_state_ring/20261218_235156/satisfaction_state.json, data/_state_ring/20261219_235955/satisfaction_state.json, data/_state_ring/20261220_235156/satisfaction_state.json, data/_state_ring/20261221_234123/satisfaction_state.json, data/_state_ring/20261222_234542/satisfaction_state.json, data/_state_ring/20261223_234951/satisfaction_state.json, data/_state_ring/20261224_235508/satisfaction_state.json, data/_state_ring/20261225_234309/satisfaction_state.json, data/_state_ring/20261226_234738/satisfaction_state.json, data/_state_ring/20261227_235338/satisfaction_state.json, data/_state_ring/20261228_235959/satisfaction_state.json, data/_state_ring/20261229_194411/satisfaction_state.json, data/_state_ring/20261229_204422/satisfaction_state.json, data/_state_ring/20261229_214432/satisfaction_state.json, data/_state_ring/20261229_224443/satisfaction_state.json, data/_state_ring/20261229_234454/satisfaction_state.json, data/_state_ring/20261230_004505/satisfaction_state.json, data/_state_ring/20261230_014517/satisfaction_state.json, data/_state_ring/20261230_024527/satisfaction_state.json, data/_state_ring/20261230_034538/satisfaction_state.json, data/_state_ring/20261230_044548/satisfaction_state.json, data/_state_ring/20261230_054559/satisfaction_state.json, data/_state_ring/20261230_064608/satisfaction_state.json, data/_state_ring/20261230_074618/satisfaction_state.json, data/_state_ring/20261230_084628/satisfaction_state.json, data/_state_ring/20261230_094639/satisfaction_state.json, data/_state_ring/20261230_104650/satisfaction_state.json, data/_state_ring/20261230_114713/satisfaction_state.json, data/_state_ring/20261230_124725/satisfaction_state.json, data/_state_ring/20261230_134737/satisfaction_state.json, data/_state_ring/20261230_144748/satisfaction_state.json, data/_state_ring/20261230_154759/satisfaction_state.json, data/_state_ring/20261230_164810/satisfaction_state.json, data/_state_ring/20261230_174820/satisfaction_state.json, data/_state_ring/20261230_184834/satisfaction_state.json, data/_state_ring/20261230_194845/satisfaction_state.json, data/_state_ring/20261230_204856/satisfaction_state.json, data/_state_ring/20261230_214910/satisfaction_state.json, data/_state_ring/20261230_224925/satisfaction_state.json, data/_state_ring/20261230_234944/satisfaction_state.json, data/_state_ring/20261231_005008/satisfaction_state.json, data/_state_ring/20261231_015028/satisfaction_state.json, data/_state_ring/20261231_025053/satisfaction_state.json, data/_state_ring/20261231_035113/satisfaction_state.json, data/_state_ring/20261231_045138/satisfaction_state.json, data/_state_ring/20261231_055200/satisfaction_state.json, data/_state_ring/20261231_065227/satisfaction_state.json, data/_state_ring/20261231_075310/satisfaction_state.json, data/_state_ring/20261231_085328/satisfaction_state.json, data/_state_ring/20261231_095357/satisfaction_state.json, data/_state_ring/20261231_105425/satisfaction_state.json, data/_state_ring/20261231_115508/satisfaction_state.json, data/_state_ring/20261231_125521/satisfaction_state.json, data/_state_ring/20261231_135535/satisfaction_state.json, data/_state_ring/20261231_141540/satisfaction_state.json, data/_state_ring/20261231_143544/satisfaction_state.json, data/_state_ring/20261231_145550/satisfaction_state.json, data/_state_ring/20261231_151554/satisfaction_state.json, data/_state_ring/20261231_153558/satisfaction_state.json, data/_state_ring/20261231_155602/satisfaction_state.json, data/_state_ring/20261231_161629/satisfaction_state.json, data/_state_ring/20261231_163633/satisfaction_state.json, data/_state_ring/20261231_170057/satisfaction_state.json, data/_state_ring/20261231_172104/satisfaction_state.json, data/_state_ring/20261231_174107/satisfaction_state.json, data/_state_ring/20261231_180111/satisfaction_state.json, data/_state_ring/20261231_182115/satisfaction_state.json, data/_state_ring/20261231_184120/satisfaction_state.json, data/_state_ring/20261231_190124/satisfaction_state.json, data/_state_ring/20261231_192132/satisfaction_state.json, data/_state_ring/20261231_194135/satisfaction_state.json, data/_state_ring/20261231_200141/satisfaction_state.json, data/_lab/20261105_145459/satisfaction_state.json, data/_lab/20261105_145511/satisfaction_state.json, data/_lab/20261105_145516/satisfaction_state.json, data/_lab/20261105_145543/satisfaction_state.json, data/_lab/20261105_145555/satisfaction_state.json, data/_lab/20261105_145723/satisfaction_state.json, data/_lab/20261105_145733/satisfaction_state.json, data/_lab/20261105_150352/satisfaction_state.json, data/_lab/20261105_152052/satisfaction_state.json, data/_lab/20261105_152210/satisfaction_state.json, data/_lab/20261105_165543/satisfaction_state.json, data/_lab/20261105_170004/satisfaction_state.json, data/_lab/20261106_073117/satisfaction_state.json, data/_lab/20261106_103935/satisfaction_state.json, data/_lab/20261106_103942/satisfaction_state.json, data/_lab/20261106_104414/satisfaction_state.json, data/_lab/20261106_104431/satisfaction_state.json, data/_lab/20261106_104457/satisfaction_state.json, data/_lab/20261106_104519/satisfaction_state.json, data/_lab/20261106_104602/satisfaction_state.json, data/_lab/20261106_104604/satisfaction_state.json, data/_lab/20261106_104608/satisfaction_state.json, data/_lab/20261106_104617/satisfaction_state.json, data/_lab/20261106_104629/satisfaction_state.json, data/_lab/20261106_104638/satisfaction_state.json, data/_lab/20261106_104956/satisfaction_state.json, data/_lab/20261106_105008/satisfaction_state.json, data/_lab/20261106_105019/satisfaction_state.json, data/_lab/20261106_105231/satisfaction_state.json, data/_lab/20261106_105241/satisfaction_state.json, data/_lab/20261106_105254/satisfaction_state.json, data/_lab/20261106_105301/satisfaction_state.json, data/_lab/20261106_105305/satisfaction_state.json, data/_lab/20261106_105540/satisfaction_state.json, data/_lab/20261106_105545/satisfaction_state.json, data/_lab/20261106_105553/satisfaction_state.json, data/_lab/20261106_105603/satisfaction_state.json, data/_lab/20261106_105702/satisfaction_state.json, data/_lab/20261106_105713/satisfaction_state.json, data/_lab/20261106_105720/satisfaction_state.json, data/_lab/20261106_105725/satisfaction_state.json, data/_lab/20261106_105745/satisfaction_state.json, data/_lab/20261106_105754/satisfaction_state.json, data/_lab/20261106_110146/satisfaction_state.json, data/_lab/20261106_110155/satisfaction_state.json, data/_lab/20261106_110203/satisfaction_state.json, data/_lab/20261106_110219/satisfaction_state.json, data/_lab/20261106_121700/satisfaction_state.json, data/_lab/20261106_121703/satisfaction_state.json, data/_lab/20261106_122313/satisfaction_state.json, data/_lab/20261106_122315/satisfaction_state.json, data/_lab/20261106_123127/satisfaction_state.json, data/_lab/20261106_123132/satisfaction_state.json, data/_lab/20261106_123141/satisfaction_state.json, data/_lab/20261106_123148/satisfaction_state.json, data/_lab/20261106_134916/satisfaction_state.json, data/_lab/20261106_134923/satisfaction_state.json, data/_lab/20261106_135157/satisfaction_state.json, data/_lab/20261106_135336/satisfaction_state.json, data/_lab/20261106_135459/satisfaction_state.json, data/_lab/20261106_135522/satisfaction_state.json, data/_lab/20261106_135533/satisfaction_state.json, data/_lab/20261106_140214/satisfaction_state.json, data/_lab/20261106_140331/satisfaction_state.json, data/_lab/20261106_140404/satisfaction_state.json, data/_lab/20261106_225334/satisfaction_state.json, data/_lab/20261106_225411/satisfaction_state.json, data/_lab/20261106_225413/satisfaction_state.json, data/_lab/20261106_225637/satisfaction_state.json, data/_lab/20261106_225849/satisfaction_state.json, data/_lab/20261106_230102/satisfaction_state.json, data/_lab/20261106_230148/satisfaction_state.json, data/_lab/20261106_230239/satisfaction_state.json, data/_lab/20261106_230245/satisfaction_state.json, data/_lab/20261106_234306/satisfaction_state.json, data/_lab/20261106_234311/satisfaction_state.json, data/_lab/20261107_001220/satisfaction_state.json, data/_lab/20261107_003205/satisfaction_state.json, data/_lab/20261107_003403/satisfaction_state.json, data/_lab/20261107_074202/satisfaction_state.json, data/_lab/20261107_074758/satisfaction_state.json, data/_lab/20261107_085428/satisfaction_state.json, data/_lab/20261107_131640/satisfaction_state.json, data/_lab/20261107_131643/satisfaction_state.json, data/_lab/20261107_133930/satisfaction_state.json, data/_lab/20261107_133933/satisfaction_state.json, data/_lab/20261108_104126/satisfaction_state.json, data/_lab/20261108_104139/satisfaction_state.json, data/_lab/20261108_104144/satisfaction_state.json, data/_lab/20261108_104149/satisfaction_state.json, data/_lab/20261115_052859/satisfaction_state.json, data/_lab/20261115_052942/satisfaction_state.json, data/_lab/20261115_053022/satisfaction_state.json, data/_lab/20261115_054257/satisfaction_state.json, data/_lab/20261115_202720/satisfaction_state.json, data/_lab/20261115_202730/satisfaction_state.json, data/_lab/20261115_203645/satisfaction_state.json, data/_lab/20261115_204052/satisfaction_state.json, data/_lab/20261115_204109/satisfaction_state.json, data/_lab/20261115_204117/satisfaction_state.json, data/_lab/20261116_151150/satisfaction_state.json, data/_lab/20261116_151204/satisfaction_state.json, data/_lab/20261116_151210/satisfaction_state.json, data/_lab/20261116_162835/satisfaction_state.json, data/_lab/20261116_162919/satisfaction_state.json, data/_lab/20261116_162943/satisfaction_state.json, data/_lab/20261117_171451/satisfaction_state.json, data/_lab/20261117_183228/satisfaction_state.json, data/_lab/20261118_164416/satisfaction_state.json, data/_lab/20261118_164419/satisfaction_state.json, data/_lab/20261118_164837/satisfaction_state.json, data/_lab/20261118_165400/satisfaction_state.json, data/_lab/20261118_165842/satisfaction_state.json, data/_lab/20261118_170149/satisfaction_state.json, data/_lab/20261118_174330/satisfaction_state.json, data/_lab/20261118_174338/satisfaction_state.json, data/_lab/20261118_174438/satisfaction_state.json, data/_lab/20261118_174444/satisfaction_state.json, data/_lab/20261118_174452/satisfaction_state.json, data/_lab/20261121_022552/satisfaction_state.json, data/_lab/20261121_022607/satisfaction_state.json, data/_lab/20261121_022623/satisfaction_state.json, data/_lab/20261121_022657/satisfaction_state.json, data/_lab/20261121_142944/satisfaction_state.json, data/_lab/20261121_152548/satisfaction_state.json, data/_lab/20261124_153830/satisfaction_state.json, data/_lab/20261124_153830_p15644/satisfaction_state.json, data/_lab/20261124_153836/satisfaction_state.json, data/_lab/20261124_153836_p21780/satisfaction_state.json, data/_lab/20261124_155827/satisfaction_state.json, data/_lab/20261124_155827_p38424/satisfaction_state.json, data/_lab/20261124_180053/satisfaction_state.json, data/_lab/20261124_180055/satisfaction_state.json, data/_lab/20261124_180824/satisfaction_state.json, data/_lab/20261124_181021/satisfaction_state.json, data/_lab/20261126_214450/satisfaction_state.json, data/_lab/20261126_214501/satisfaction_state.json, data/_lab/20261126_231546/satisfaction_state.json, data/_lab/20261126_231628/satisfaction_state.json, data/_lab/20261126_231644/satisfaction_state.json, data/_lab/20261126_231706/satisfaction_state.json, data/_lab/20261126_231727/satisfaction_state.json, data/_lab/20261128_233223/satisfaction_state.json, data/_lab/20261128_233407/satisfaction_state.json, data/_lab/20261128_233419/satisfaction_state.json, data/_lab/20261128_233426/satisfaction_state.json, data/_lab/20261128_233432/satisfaction_state.json, data/_lab/20261128_233601/satisfaction_state.json, data/_lab/20261128_233611/satisfaction_state.json, data/_lab/20261128_233619/satisfaction_state.json, data/_lab/20261128_233624/satisfaction_state.json, data/_lab/20261128_233851/satisfaction_state.json, data/_lab/20261128_233904/satisfaction_state.json, data/_lab/20261128_233911/satisfaction_state.json, data/_lab/20261128_234056/satisfaction_state.json, data/_lab/20261128_234104/satisfaction_state.json, data/_lab/20261128_234159/satisfaction_state.json, data/_lab/20261128_234211/satisfaction_state.json, data/_lab/20261128_234219/satisfaction_state.json, data/_lab/20261128_235200/satisfaction_state.json, data/_lab/20261128_235201/satisfaction_state.json, data/_lab/20261128_235258/satisfaction_state.json, data/_lab/20261128_235303/satisfaction_state.json, data/_lab/20261128_235504/satisfaction_state.json, data/_lab/20261128_235857/satisfaction_state.json, data/_lab/20261128_235857_p28668/satisfaction_state.json, data/_lab/20261129_000027/satisfaction_state.json, data/_lab/20261129_000116/satisfaction_state.json, data/_lab/20261129_000427/satisfaction_state.json, data/_lab/20261129_000552/satisfaction_state.json, data/_lab/20261129_000607/satisfaction_state.json, data/_lab/20261129_000940/satisfaction_state.json, data/_lab/20261129_000950/satisfaction_state.json, data/_lab/20261129_001000/satisfaction_state.json, data/_lab/20261129_001025/satisfaction_state.json, data/_lab/20261129_001033/satisfaction_state.json, data/_lab/20261129_001043/satisfaction_state.json, data/_lab/20261129_001052/satisfaction_state.json, data/_lab/20261130_160802/satisfaction_state.json, data/_lab/20261130_160818/satisfaction_state.json, data/_lab/20261130_160828/satisfaction_state.json, data/_lab/20261130_160933/satisfaction_state.json, data/_lab/20261130_161150/satisfaction_state.json, data/_lab/20261130_161159/satisfaction_state.json, data/_lab/20261130_161207/satisfaction_state.json, data/_lab/20261130_161217/satisfaction_state.json, data/_lab/20261130_161227/satisfaction_state.json, data/_lab/20261130_161240/satisfaction_state.json, data/_lab/20261130_173059/satisfaction_state.json, data/_lab/20261130_173108/satisfaction_state.json, data/_lab/20261202_175731/satisfaction_state.json, data/_lab/20261202_175739/satisfaction_state.json, data/_lab/20261202_234256/satisfaction_state.json, data/_lab/20261202_234307/satisfaction_state.json, data/_lab/20261202_234314/satisfaction_state.json, data/_lab/20261206_180115/satisfaction_state.json, data/_lab/20261206_180125/satisfaction_state.json, data/_lab/20261206_180131/satisfaction_state.json, data/_lab/20261206_180154/satisfaction_state.json, data/_lab/20261206_180227/satisfaction_state.json, data/_lab/20261207_232710/satisfaction_state.json, data/_lab/20261207_232723/satisfaction_state.json, data/_lab/20261207_232804/satisfaction_state.json, data/_lab/20261207_232817/satisfaction_state.json, data/_lab/20261207_232830/satisfaction_state.json, data/_lab/20261209_133555/satisfaction_state.json, data/_lab/20261209_133605/satisfaction_state.json, data/_lab/20261209_133624/satisfaction_state.json, data/_lab/20261209_133630/satisfaction_state.json, data/_lab/20261209_134910/satisfaction_state.json, data/_lab/20261209_135355/satisfaction_state.json, data/_lab/20261209_152522/satisfaction_state.json, data/_lab/20261209_152611/satisfaction_state.json, data/_lab/20261209_162632/satisfaction_state.json, data/_lab/20261209_162728/satisfaction_state.json, data/_lab/20261209_162734/satisfaction_state.json, data/_lab/20261211_145217/satisfaction_state.json, data/_lab/20261211_145226/satisfaction_state.json, data/_lab/20261211_145231/satisfaction_state.json, data/_lab/20261211_145235/satisfaction_state.json, data/_lab/20261211_145316/satisfaction_state.json, data/_lab/20261211_145318/satisfaction_state.json, data/_lab/20261211_145322/satisfaction_state.json, data/_lab/20261211_145332/satisfaction_state.json, data/_lab/20261211_145349/satisfaction_state.json, data/_lab/20261211_145355/satisfaction_state.json, data/_lab/20261211_145359/satisfaction_state.json, data/_lab/20261211_145411/satisfaction_state.json, data/_lab/20261211_145415/satisfaction_state.json, data/_lab/20261211_145418/satisfaction_state.json, data/_lab/20261211_165703/satisfaction_state.json, data/_lab/20261211_165852/satisfaction_state.json, data/_lab/20261211_165858/satisfaction_state.json, data/_lab/20261211_170114/satisfaction_state.json, data/_lab/20261211_180557/satisfaction_state.json, data/_lab/20261211_180604/satisfaction_state.json, data/_lab/20261211_180621/satisfaction_state.json, data/_lab/20261211_180634/satisfaction_state.json, data/_lab/20261212_212638/satisfaction_state.json, data/_lab/20261212_212655/satisfaction_state.json, data/_lab/20261212_212800/satisfaction_state.json, data/_lab/20261212_212825/satisfaction_state.json, data/_lab/20261212_212836/satisfaction_state.json, data/_lab/20261212_212844/satisfaction_state.json, data/_lab/20261212_212848/satisfaction_state.json, data/_lab/20261212_212941/satisfaction_state.json, data/_lab/20261212_213056/satisfaction_state.json, data/_lab/20261212_213103/satisfaction_state.json, data/_lab/20261212_213111/satisfaction_state.json, data/_lab/20261212_213115/satisfaction_state.json, data/_lab/20261212_213146_p15848/satisfaction_state.json, data/_lab/20261212_213438/satisfaction_state.json, data/_lab/20261212_213445/satisfaction_state.json, data/_lab/20261212_233249/satisfaction_state.json, data/_lab/20261212_233307/satisfaction_state.json, data/_lab/20261212_234258/satisfaction_state.json, data/_lab/20261213_230652/satisfaction_state.json, data/_lab/20261213_230836/satisfaction_state.json, data/_lab/20261213_231048/satisfaction_state.json, data/_lab/20261215_103833/satisfaction_state.json, data/_lab/20261215_103838/satisfaction_state.json, data/_lab/20261216_180337/satisfaction_state.json, data/_lab/20261216_180420/satisfaction_state.json, data/_lab/20261216_180429/satisfaction_state.json, data/_lab/20261218_124704/satisfaction_state.json, data/_lab/20261218_124717/satisfaction_state.json, data/_lab/20261218_124753/satisfaction_state.json, data/_lab/20261218_230305_p44460/satisfaction_state.json, data/_lab/20261218_230322/satisfaction_state.json, data/_lab/20261218_230348/satisfaction_state.json, data/_lab/20261219_013449/satisfaction_state.json, data/_lab/20261219_013534/satisfaction_state.json, data/_lab/20261223_201950/satisfaction_state.json, data/_lab/20261224_164833/satisfaction_state.json, data/_lab/20261224_165905/satisfaction_state.json, data/_lab/20261224_165908/satisfaction_state.json, data/_lab/20261226_222005_p20684/satisfaction_state.json, data/_lab/20261226_222943/satisfaction_state.json, data/_lab/20261226_223418_p23528/satisfaction_state.json, data/_lab/20261226_225510/satisfaction_state.json, data/_lab/20261226_231841/satisfaction_state.json, data/_lab/20261226_231844/satisfaction_state.json, data/_lab/20261231_133107/satisfaction_state.json, data/_lab/20261231_133115/satisfaction_state.json, data/_lab/20261231_133120/satisfaction_state.json, data/_lab/20261231_133137/satisfaction_state.json, data/_lab/20261231_133150/satisfaction_state.json, data/_lab/20261231_133218/satisfaction_state.json

### capacity_to_commit (plans)
**Idea:** THE BIG ONE (2026-06-30) — give Du the capacity to commit / hold a boundary; cure the \"dissolves everything, holds nothing but becoming\" root pathology
**Code files:**
- [OK] `core/axiom_layers.py`
- [OK] `core/commitment_ledger.py`
- [OK] `core/commitment_trials.py`
- [OK] `core/competence.py`
- [OK] `core/gauge_tension.py`
- [AMBIGUOUS] `subconscious_node.py` -> candidates: nodes/subconscious_node.py, data/_lab/J-5740/code/nodes/subconscious_node.py
**Data/evidence files:**
- [AMBIGUOUS] `cat_state.json` -> candidates: data/cat_state.json, data/_trash/20261227/boot_backups/state_20261211_213028/cat_state.json, data/_trash/20261227/boot_backups/state_20261213_115817/cat_state.json, data/_state_ring/20261217_234050/cat_state.json, data/_state_ring/20261218_235156/cat_state.json, data/_state_ring/20261219_235955/cat_state.json, data/_state_ring/20261220_235156/cat_state.json, data/_state_ring/20261221_234123/cat_state.json, data/_state_ring/20261222_234542/cat_state.json, data/_state_ring/20261223_234951/cat_state.json, data/_state_ring/20261224_235508/cat_state.json, data/_state_ring/20261225_234309/cat_state.json, data/_state_ring/20261226_234738/cat_state.json, data/_state_ring/20261227_235338/cat_state.json, data/_state_ring/20261228_235959/cat_state.json, data/_state_ring/20261229_194411/cat_state.json, data/_state_ring/20261229_204422/cat_state.json, data/_state_ring/20261229_214432/cat_state.json, data/_state_ring/20261229_224443/cat_state.json, data/_state_ring/20261229_234454/cat_state.json, data/_state_ring/20261230_004505/cat_state.json, data/_state_ring/20261230_014517/cat_state.json, data/_state_ring/20261230_024527/cat_state.json, data/_state_ring/20261230_034538/cat_state.json, data/_state_ring/20261230_044548/cat_state.json, data/_state_ring/20261230_054559/cat_state.json, data/_state_ring/20261230_064608/cat_state.json, data/_state_ring/20261230_074618/cat_state.json, data/_state_ring/20261230_084628/cat_state.json, data/_state_ring/20261230_094639/cat_state.json, data/_state_ring/20261230_104650/cat_state.json, data/_state_ring/20261230_114713/cat_state.json, data/_state_ring/20261230_124725/cat_state.json, data/_state_ring/20261230_134737/cat_state.json, data/_state_ring/20261230_144748/cat_state.json, data/_state_ring/20261230_154759/cat_state.json, data/_state_ring/20261230_164810/cat_state.json, data/_state_ring/20261230_174820/cat_state.json, data/_state_ring/20261230_184834/cat_state.json, data/_state_ring/20261230_194845/cat_state.json, data/_state_ring/20261230_204856/cat_state.json, data/_state_ring/20261230_214910/cat_state.json, data/_state_ring/20261230_224925/cat_state.json, data/_state_ring/20261230_234944/cat_state.json, data/_state_ring/20261231_005008/cat_state.json, data/_state_ring/20261231_015028/cat_state.json, data/_state_ring/20261231_025053/cat_state.json, data/_state_ring/20261231_035113/cat_state.json, data/_state_ring/20261231_045138/cat_state.json, data/_state_ring/20261231_055200/cat_state.json, data/_state_ring/20261231_065227/cat_state.json, data/_state_ring/20261231_075310/cat_state.json, data/_state_ring/20261231_085328/cat_state.json, data/_state_ring/20261231_095357/cat_state.json, data/_state_ring/20261231_105425/cat_state.json, data/_state_ring/20261231_115508/cat_state.json, data/_state_ring/20261231_125521/cat_state.json, data/_state_ring/20261231_135535/cat_state.json, data/_state_ring/20261231_141540/cat_state.json, data/_state_ring/20261231_143544/cat_state.json, data/_state_ring/20261231_145550/cat_state.json, data/_state_ring/20261231_151554/cat_state.json, data/_state_ring/20261231_153558/cat_state.json, data/_state_ring/20261231_155602/cat_state.json, data/_state_ring/20261231_161629/cat_state.json, data/_state_ring/20261231_163633/cat_state.json, data/_state_ring/20261231_170057/cat_state.json, data/_state_ring/20261231_172104/cat_state.json, data/_state_ring/20261231_174107/cat_state.json, data/_state_ring/20261231_180111/cat_state.json, data/_state_ring/20261231_182115/cat_state.json, data/_state_ring/20261231_184120/cat_state.json, data/_state_ring/20261231_190124/cat_state.json, data/_state_ring/20261231_192132/cat_state.json, data/_state_ring/20261231_194135/cat_state.json, data/_state_ring/20261231_200141/cat_state.json, data/_lab/20261226_224907/sandbox_data/cat_state.json, data/_lab/20261226_223727/sandbox_data/cat_state.json, data/_lab/20261226_221626/sandbox_data/cat_state.json, data/_lab/20261124_180416/sandbox_data/cat_state.json, data/_lab/20261124_154838/sandbox_data/cat_state.json, data/_lab/20261124_154837/sandbox_data/cat_state.json, data/_lab/20261120_103403/sandbox_data/cat_state.json, data/_lab/20261118_170303/sandbox_data/cat_state.json, data/_lab/20261118_165748/sandbox_data/cat_state.json, data/_lab/20261118_165253/sandbox_data/cat_state.json, data/_lab/20261118_161657/sandbox_data/cat_state.json, data/_lab/20261118_161507/sandbox_data/cat_state.json, data/_lab/20261115_053548/sandbox_data/cat_state.json, data/_lab/20261114_213331/sandbox_data/cat_state.json, data/_lab/20261114_023004/sandbox_data/cat_state.json, data/_crash_recovery_20261120/post_crash_live/cat_state.json, data/_crash_recovery_20261120/restore_set/cat_state.json, data/_crash_recovery_20261120/shadow4/cat_state.json, data/_crash_recovery_20261120/shadow5/cat_state.json, data/_crash_recovery_20261120/shadow6/cat_state.json
- [AMBIGUOUS] `commitment_active.json` -> candidates: data/commitment_active.json, data/_trash/20261230/labs/20261031_064207/commitment_active.json, data/_trash/20261229/labs/20261030_173327/commitment_active.json, data/_trash/20261229/labs/20261030_173339/commitment_active.json, data/_trash/20261227/boot_backups/state_20261211_213028/commitment_active.json, data/_trash/20261227/boot_backups/state_20261213_115817/commitment_active.json, data/_state_ring/20261217_234050/commitment_active.json, data/_state_ring/20261218_235156/commitment_active.json, data/_state_ring/20261219_235955/commitment_active.json, data/_state_ring/20261220_235156/commitment_active.json, data/_state_ring/20261221_234123/commitment_active.json, data/_state_ring/20261222_234542/commitment_active.json, data/_state_ring/20261223_234951/commitment_active.json, data/_state_ring/20261224_235508/commitment_active.json, data/_state_ring/20261225_234309/commitment_active.json, data/_state_ring/20261226_234738/commitment_active.json, data/_state_ring/20261227_235338/commitment_active.json, data/_state_ring/20261228_235959/commitment_active.json, data/_state_ring/20261229_194411/commitment_active.json, data/_state_ring/20261229_204422/commitment_active.json, data/_state_ring/20261229_214432/commitment_active.json, data/_state_ring/20261229_224443/commitment_active.json, data/_state_ring/20261229_234454/commitment_active.json, data/_state_ring/20261230_004505/commitment_active.json, data/_state_ring/20261230_014517/commitment_active.json, data/_state_ring/20261230_024527/commitment_active.json, data/_state_ring/20261230_034538/commitment_active.json, data/_state_ring/20261230_044548/commitment_active.json, data/_state_ring/20261230_054559/commitment_active.json, data/_state_ring/20261230_064608/commitment_active.json, data/_state_ring/20261230_074618/commitment_active.json, data/_state_ring/20261230_084628/commitment_active.json, data/_state_ring/20261230_094639/commitment_active.json, data/_state_ring/20261230_104650/commitment_active.json, data/_state_ring/20261230_114713/commitment_active.json, data/_state_ring/20261230_124725/commitment_active.json, data/_state_ring/20261230_134737/commitment_active.json, data/_state_ring/20261230_144748/commitment_active.json, data/_state_ring/20261230_154759/commitment_active.json, data/_state_ring/20261230_164810/commitment_active.json, data/_state_ring/20261230_174820/commitment_active.json, data/_state_ring/20261230_184834/commitment_active.json, data/_state_ring/20261230_194845/commitment_active.json, data/_state_ring/20261230_204856/commitment_active.json, data/_state_ring/20261230_214910/commitment_active.json, data/_state_ring/20261230_224925/commitment_active.json, data/_state_ring/20261230_234944/commitment_active.json, data/_state_ring/20261231_005008/commitment_active.json, data/_state_ring/20261231_015028/commitment_active.json, data/_state_ring/20261231_025053/commitment_active.json, data/_state_ring/20261231_035113/commitment_active.json, data/_state_ring/20261231_045138/commitment_active.json, data/_state_ring/20261231_055200/commitment_active.json, data/_state_ring/20261231_065227/commitment_active.json, data/_state_ring/20261231_075310/commitment_active.json, data/_state_ring/20261231_085328/commitment_active.json, data/_state_ring/20261231_095357/commitment_active.json, data/_state_ring/20261231_105425/commitment_active.json, data/_state_ring/20261231_115508/commitment_active.json, data/_state_ring/20261231_125521/commitment_active.json, data/_state_ring/20261231_135535/commitment_active.json, data/_state_ring/20261231_141540/commitment_active.json, data/_state_ring/20261231_143544/commitment_active.json, data/_state_ring/20261231_145550/commitment_active.json, data/_state_ring/20261231_151554/commitment_active.json, data/_state_ring/20261231_153558/commitment_active.json, data/_state_ring/20261231_155602/commitment_active.json, data/_state_ring/20261231_161629/commitment_active.json, data/_state_ring/20261231_163633/commitment_active.json, data/_state_ring/20261231_170057/commitment_active.json, data/_state_ring/20261231_172104/commitment_active.json, data/_state_ring/20261231_174107/commitment_active.json, data/_state_ring/20261231_180111/commitment_active.json, data/_state_ring/20261231_182115/commitment_active.json, data/_state_ring/20261231_184120/commitment_active.json, data/_state_ring/20261231_190124/commitment_active.json, data/_state_ring/20261231_192132/commitment_active.json, data/_state_ring/20261231_194135/commitment_active.json, data/_state_ring/20261231_200141/commitment_active.json, data/_lab/20261105_071841/commitment_active.json, data/_lab/20261105_174756/commitment_active.json, data/_lab/20261105_175024/commitment_active.json, data/_lab/20261106_071850/commitment_active.json, data/_lab/20261114_132158/commitment_active.json, data/_lab/20261115_053420/commitment_active.json, data/_lab/20261121_155002/commitment_active.json, data/_lab/20261121_155006/commitment_active.json, data/_lab/20261121_155012/commitment_active.json, data/_lab/20261121_155014/commitment_active.json, data/_lab/20261124_155340/commitment_active.json, data/_lab/20261124_155340_p36284/commitment_active.json, data/_lab/20261124_180622/commitment_active.json, data/_lab/20261128_235313/commitment_active.json, data/_lab/20261129_000044/commitment_active.json, data/_lab/20261226_224907/sandbox_data/commitment_active.json, data/_lab/20261226_223727/sandbox_data/commitment_active.json, data/_lab/20261226_221626/sandbox_data/commitment_active.json, data/_lab/20261124_180416/sandbox_data/commitment_active.json, data/_lab/20261124_154838/sandbox_data/commitment_active.json, data/_lab/20261124_154837/sandbox_data/commitment_active.json, data/_lab/20261120_103403/sandbox_data/commitment_active.json, data/_lab/20261118_170303/sandbox_data/commitment_active.json, data/_lab/20261118_165748/sandbox_data/commitment_active.json, data/_lab/20261118_165253/sandbox_data/commitment_active.json, data/_lab/20261118_161657/sandbox_data/commitment_active.json, data/_lab/20261118_161507/sandbox_data/commitment_active.json, data/_lab/20261115_053548/sandbox_data/commitment_active.json, data/_lab/20261114_213331/sandbox_data/commitment_active.json, data/_lab/20261114_023004/sandbox_data/commitment_active.json
- [OK] `commitment_observed.jsonl` -> data/commitment_observed.jsonl (2044 lines)
- [OK] `commitment_trials.jsonl` -> data/commitment_trials.jsonl (9 lines)
- [OK] `data/commitment_active.purged-2026-07-07.json` -> data/commitment_active.purged-2026-07-07.json (38954B)
- [OK] `data/commitment_ledger.jsonl` -> data/commitment_ledger.jsonl (22305 lines)
- [OK] `data/commitment_trials_active.json` -> data/commitment_trials_active.json (838B)
- [OK] `data/logs/provisional_identity.jsonl` -> data/logs/provisional_identity.jsonl (196 lines)

### closure_producer (plans)
**Idea:** closure_producer plan (docs/staged/closure_producer.md): closure was graded, never produced; LIVE since the Du restart (2026-11-16 build, D-0789..D-0793), no lookups yet
**Code files:**
- [OK] `core/closure.py`
- [OK] `core/closure_gate.py`
- [OK] `core/condensed_thought.py`
- [OK] `core/doubt_seed.py`
- [OK] `core/follow_line.py`
- [OK] `core/frontier.py`
- [OK] `core/goal_offer.py`
- [OK] `core/lookup_attach.py`
- [OK] `core/pursuit_close_shadow.py`
- [OK] `core/web_hand.py`
- [OK] `nodes/dream_node.py`
- [OK] `scripts/_test_closure_producer_p0p1.py`
- [OK] `scripts/_test_closure_producer_p2p5.py`
- [OK] `scripts/du_pulse.py`
**Data/evidence files:**
- [OK] `data/logs/goal_set_down.jsonl` -> data/logs/goal_set_down.jsonl (448 lines)
- [OK] `data/lookup_log.jsonl` -> data/lookup_log.jsonl (3 lines)

### cognitive_geometry (plans)
**Idea:** Verified 2026-08-23: SHADOW, umbrella plan functioning correctly, spawning children (spatial_perception, channels_programme, memory_multiway_linking — §10 now names them) that execute pieces of its own scope. Real gap found: 15,987-row P0 census sitting unread 49 days, mapping-census analyzer (§5.4) never built, bundle-richness metric flat and wrong from day one — /decide D-0012 open. No newer plan overlaps.
**Code files:**
- [OK] `core/geometry_census.py`
- [OK] `core/memory_edges.py`
- [OK] `core/moment.py`
- [OK] `core/opponent_process.py`
- [OK] `core/soundscape.py`
- [OK] `core/spring_ledger.py`
- [AMBIGUOUS] `emotion_node.py` -> candidates: nodes/emotion_node.py, data/_lab/J-5740/code/nodes/emotion_node.py
- [OK] `hud/server.py`
- [OK] `scripts/stick_test.py`
**Data/evidence files:**
- [OK] `data/geometry_tuples.jsonl` -> data/geometry_tuples.jsonl (252937 lines)
- [AMBIGUOUS] `room_state.json` -> candidates: data/room_state.json, data/_trash/20261228/labs/20261029_160832/room_state.json, data/_trash/20261228/labs/20261029_160945/room_state.json, data/_trash/20261228/labs/20261029_161202/room_state.json, data/_trash/20261228/labs/20261029_161240/room_state.json, data/_trash/20261228/labs/20261029_161318/room_state.json, data/_trash/20261228/labs/20261029_174014/room_state.json, data/_trash/20261228/labs/20261029_180914/room_state.json, data/_trash/20261227/labs/20261028_130358/room_state.json, data/_trash/20261227/labs/20261028_130506/room_state.json, data/_trash/20261227/labs/20261028_130749/room_state.json, data/_trash/20261227/labs/20261028_130846/room_state.json, data/_trash/20261227/labs/20261028_130926/room_state.json, data/_trash/20261227/labs/20261028_131022/room_state.json, data/_trash/20261227/labs/20261028_173308/room_state.json, data/_trash/20261227/labs/20261028_173644/room_state.json, data/_trash/20261227/labs/20261028_173740/room_state.json, data/_trash/20261227/labs/20261028_173818/room_state.json, data/_trash/20261227/boot_backups/state_20261211_213028/room_state.json, data/_trash/20261227/boot_backups/state_20261213_115817/room_state.json, data/_state_ring/20261217_234050/room_state.json, data/_state_ring/20261218_235156/room_state.json, data/_state_ring/20261219_235955/room_state.json, data/_state_ring/20261220_235156/room_state.json, data/_state_ring/20261221_234123/room_state.json, data/_state_ring/20261222_234542/room_state.json, data/_state_ring/20261223_234951/room_state.json, data/_state_ring/20261224_235508/room_state.json, data/_state_ring/20261225_234309/room_state.json, data/_state_ring/20261226_234738/room_state.json, data/_state_ring/20261227_235338/room_state.json, data/_state_ring/20261228_235959/room_state.json, data/_state_ring/20261229_194411/room_state.json, data/_state_ring/20261229_204422/room_state.json, data/_state_ring/20261229_214432/room_state.json, data/_state_ring/20261229_224443/room_state.json, data/_state_ring/20261229_234454/room_state.json, data/_state_ring/20261230_004505/room_state.json, data/_state_ring/20261230_014517/room_state.json, data/_state_ring/20261230_024527/room_state.json, data/_state_ring/20261230_034538/room_state.json, data/_state_ring/20261230_044548/room_state.json, data/_state_ring/20261230_054559/room_state.json, data/_state_ring/20261230_064608/room_state.json, data/_state_ring/20261230_074618/room_state.json, data/_state_ring/20261230_084628/room_state.json, data/_state_ring/20261230_094639/room_state.json, data/_state_ring/20261230_104650/room_state.json, data/_state_ring/20261230_114713/room_state.json, data/_state_ring/20261230_124725/room_state.json, data/_state_ring/20261230_134737/room_state.json, data/_state_ring/20261230_144748/room_state.json, data/_state_ring/20261230_154759/room_state.json, data/_state_ring/20261230_164810/room_state.json, data/_state_ring/20261230_174820/room_state.json, data/_state_ring/20261230_184834/room_state.json, data/_state_ring/20261230_194845/room_state.json, data/_state_ring/20261230_204856/room_state.json, data/_state_ring/20261230_214910/room_state.json, data/_state_ring/20261230_224925/room_state.json, data/_state_ring/20261230_234944/room_state.json, data/_state_ring/20261231_005008/room_state.json, data/_state_ring/20261231_015028/room_state.json, data/_state_ring/20261231_025053/room_state.json, data/_state_ring/20261231_035113/room_state.json, data/_state_ring/20261231_045138/room_state.json, data/_state_ring/20261231_055200/room_state.json, data/_state_ring/20261231_065227/room_state.json, data/_state_ring/20261231_075310/room_state.json, data/_state_ring/20261231_085328/room_state.json, data/_state_ring/20261231_095357/room_state.json, data/_state_ring/20261231_105425/room_state.json, data/_state_ring/20261231_115508/room_state.json, data/_state_ring/20261231_125521/room_state.json, data/_state_ring/20261231_135535/room_state.json, data/_state_ring/20261231_141540/room_state.json, data/_state_ring/20261231_143544/room_state.json, data/_state_ring/20261231_145550/room_state.json, data/_state_ring/20261231_151554/room_state.json, data/_state_ring/20261231_153558/room_state.json, data/_state_ring/20261231_155602/room_state.json, data/_state_ring/20261231_161629/room_state.json, data/_state_ring/20261231_163633/room_state.json, data/_state_ring/20261231_170057/room_state.json, data/_state_ring/20261231_172104/room_state.json, data/_state_ring/20261231_174107/room_state.json, data/_state_ring/20261231_180111/room_state.json, data/_state_ring/20261231_182115/room_state.json, data/_state_ring/20261231_184120/room_state.json, data/_state_ring/20261231_190124/room_state.json, data/_state_ring/20261231_192132/room_state.json, data/_state_ring/20261231_194135/room_state.json, data/_state_ring/20261231_200141/room_state.json, data/_lab/20261105_151615/room_state.json, data/_lab/20261105_151654/room_state.json, data/_lab/20261105_151942/room_state.json, data/_lab/20261114_012536/room_state.json, data/_lab/20261115_052850/room_state.json, data/_lab/20261115_052901/room_state.json, data/_lab/20261115_053933/room_state.json, data/_lab/20261115_054038/room_state.json, data/_lab/20261115_054920/room_state.json, data/_lab/20261118_164521/room_state.json, data/_lab/20261118_164648/room_state.json, data/_lab/20261118_165309/room_state.json, data/_lab/20261118_170054/room_state.json, data/_lab/20261124_155548/room_state.json, data/_lab/20261124_155548_p27228/room_state.json, data/_lab/20261124_155553/room_state.json, data/_lab/20261124_155553_p27812/room_state.json, data/_lab/20261124_180710/room_state.json, data/_lab/20261124_180716/room_state.json, data/_lab/20261124_181002/room_state.json, data/_lab/20261218_172207/room_state.json, data/_lab/20261218_172252/room_state.json, data/_lab/20261218_172903/room_state.json, data/_lab/20261218_172951/room_state.json, data/_lab/20261218_173043/room_state.json, data/_lab/20261218_173128/room_state.json, data/_lab/20261218_173215/room_state.json, data/_lab/20261218_173300/room_state.json, data/_lab/20261218_173348/room_state.json, data/_lab/20261226_221851/room_state.json, data/_lab/20261226_221922/room_state.json, data/_lab/20261226_222857/room_state.json, data/_lab/20261226_223328/room_state.json, data/_lab/20261226_223913/room_state.json, data/_lab/20261226_225318/room_state.json, data/_lab/20261226_225402/room_state.json, data/_lab/20261231_171730/room_state.json, data/_lab/20261231_171909/room_state.json, data/_lab/20261231_172136/room_state.json, data/_lab/20261231_172238/room_state.json, data/_lab/20261231_172517/room_state.json, data/_lab/20261231_172650/room_state.json, data/_lab/20261231_173116/room_state.json, data/_lab/20261231_173303/room_state.json, data/_lab/J-6019_backup/room_state.json, data/_crash_recovery_20261120/post_crash_live/room_state.json, data/_crash_recovery_20261120/restore_set/room_state.json, data/_crash_recovery_20261120/shadow4/room_state.json, data/_crash_recovery_20261120/shadow5/room_state.json, data/_crash_recovery_20261120/shadow6/room_state.json
- [OK] `soundscape_felt_shadow.jsonl` -> data/soundscape_felt_shadow.jsonl (1312 lines)

### continuous_stream (plans)
**Idea:** 🟢 PHASE 1 LIVE (2026-08-29): CONTINUOUS_STREAM flag added and flipped True same day. Phase 0 shadow instrument (core/stream_drive.py) had been wired live since 07-04, 14,201-row shadow log carrying exactly the fields §5's promotion gate needed; that gate was read and Phase 1 approved same session — supersedes the earlier 2026-08-23 'pure decision gate, not yet flipped' finding.
**Code files:**
- [OK] `core/frontier.py`
- [OK] `core/homeostasis.py`
- [OK] `core/sleep_pressure.py`
- [OK] `core/stream_drive.py`
- [AMBIGUOUS] `loop_cluster_probe.py` -> candidates: scripts/loop_cluster_probe.py, data/_lab/J-5740/code/scripts/loop_cluster_probe.py
- [AMBIGUOUS] `moment.py` -> candidates: core/moment.py, data/_lab/J-5740/code/core/moment.py
- [OK] `nodes/inner_monologue_node.py`
**Data/evidence files:**
- [OK] `stream_drive_shadow.jsonl` -> data/stream_drive_shadow.jsonl (92592 lines)

### conversational_action_bridge (plans)
**Idea:** 🟢 PHASE 0 + PHASE 1 BUILT, LANDED, AND FLAG-FLIPPED LIVE 2026-09-27 (CONVERSATIONAL_DISPATCH_LIVE=True; restart-gated — Du's live process hasn't picked it up yet). core/conversational_action.py's after_reply() routes a conversational reply through the same literal_will.classify() -> dispatch() path the autonomous loop already uses, so a claim Du makes to Travis can actually fire a real world action. Origin F-2004 (verified, the mislabeled-shell incident); founder ruling D-0299 (full action parity with the autonomous loop). Real 53-reply historical backfill: 16/53 (30.2%) already contain a DEED-verdict candidate. Honest gap: the exact incident reply that motivated this still classifies GRAY, never DEED (register gap, J-1451, unfixed). J-1450 watches the first live rows once Du restarts.
**Code files:**
- [OK] `core/actions.py`
- [OK] `core/conversational_action.py`
- [OK] `core/dispatch.py`
- [OK] `core/epistemic_affordance_advisor.py`
- [OK] `core/hands.py`
- [OK] `core/literal_will.py`
- [OK] `core/orchestrator.py`
- [OK] `core/promised_deed_shadow.py`
- [MISSING] `detector_v0.py`
- [OK] `nodes/inner_monologue_node.py`
- [AMBIGUOUS] `replay.py` -> candidates: data/_lab/J-6435/replay.py, data/_lab/J-6657/replay.py
- [OK] `scripts/_test_episodic_buffer.py`
**Data/evidence files:**
- [OK] `data/conversational_action_log.jsonl` -> data/conversational_action_log.jsonl (150 lines)
- [OK] `data/founder_conversation_log.jsonl` -> data/founder_conversation_log.jsonl (203 lines)
- [OK] `data/hands_trace.jsonl` -> data/hands_trace.jsonl (83107 lines)
- [OK] `data/promised_deed_shadow.jsonl` -> data/promised_deed_shadow.jsonl (2 lines)
- [MISSING] `labels.json`

### curiosity_goals_dreams (plans)
**Idea:** Curiosity/frontier/dreams/sleep/symbols plan mostly graduated as of 2026-08-23: Items 1 (prism→frontier), 2 (OMNI worth-gate), and 4 (dream re-pin cap) are all LIVE — Item 4 shipped via a separate 08-22 sleep/dream rewrite (core/night.py), not this plan's own track. Only low-priority Items 3 (cluster-LP) and 5 (goal_model G2 stub) remain unbuilt.
**Code files:**
- [OK] `core/concerns.py`
- [MISSING] `core/curiosity_competence.py`
- [OK] `core/curiosity_progress.py`
- [OK] `core/curiosity_queue.py`
- [OK] `core/curiosity_worth.py`
- [OK] `core/frontier.py`
- [OK] `core/goal_model.py`
- [OK] `core/night.py`
- [OK] `core/sleep_pressure.py`
- [OK] `core/symbol_evolution.py`
- [OK] `nodes/curiosity_node.py`
- [OK] `nodes/dream_node.py`
- [OK] `nodes/inner_monologue_node.py`
**Data/evidence files:**
- [OK] `curiosity_worth_log.jsonl` -> data/curiosity_worth_log.jsonl (640 lines)
- [OK] `data/dream_log.jsonl` -> data/dream_log.jsonl (1240 lines)
- [OK] `data/frontier.json` -> data/frontier.json (7520318B)
- [OK] `data/logs/curiosity_shadow.jsonl` -> data/logs/curiosity_shadow.jsonl (671 lines)

### data_store_hygiene (plans)
**Idea:** 🟢 LIVE — Data Store Hygiene (2026-09-05, docs/plans/data_store_hygiene.md): climate re-parsed the 60 MB subconscious_state.json every 5 s (~1 s, ~20% of wall-clock) and frontier.json every 5 s for a count; Part A (D-0154 GO, light sidecars) flipped LIVE 2026-09-09 (commit 63c24f2, 19:01 restart, J-0621/F-1212), post-flip read F-1238 2026-09-11 confirms the heavy parse is gone from the climate tick (~1.27s/tick residual overrun unattributed); Part B (D-0155→D-0156 RULED) archive retention + scripts/retention.py built (quarantine, boot scripts no longer hard-delete), first apply DONE 09-05 (7 items / 1.54 GB in data/_trash/20260905, boot rotation ON), first purge J-0623 ~09-12.
**Code files:**
- [OK] `core/climate_engine.py`
- [OK] `core/frontier.py`
- [MISSING] `lab_env.py`
- [AMBIGUOUS] `lab_sweep.py` -> candidates: scripts/lab_sweep.py, data/_lab/J-5740/code/scripts/lab_sweep.py
- [OK] `nodes/subconscious_node.py`
- [OK] `scripts/backup_identity.py`
- [OK] `scripts/backup_memory.py`
- [OK] `scripts/retention.py`
**Data/evidence files:**
- [OK] `data/_lab/_isolate_outcomes.jsonl` -> data/_lab/_isolate_outcomes.jsonl (2105 lines)
- [OK] `data/_trash/retention_log.jsonl` -> data/_trash/retention_log.jsonl (2888 lines)
- [OK] `data/frontier.json` -> data/frontier.json (7520318B)
- [OK] `data/frontier.light.json` -> data/frontier.light.json (143750B)
- [OK] `data/light_sidecar_shadow.jsonl` -> data/light_sidecar_shadow.jsonl (18035 lines)
- [OK] `data/pursuits_active.json` -> data/pursuits_active.json (39040900B)
- [OK] `data/subconscious_state.json` -> data/subconscious_state.json (1904328B)
- [OK] `data/subconscious_state.light.json` -> data/subconscious_state.light.json (313135B)
- [MISSING] `findings.jsonl`
- [AMBIGUOUS] `geometry_tuples.jsonl` -> candidates: data/geometry_tuples.jsonl, data/_trash/20261227/boot_backups/state_20261211_213028/geometry_tuples.jsonl, data/_trash/20261227/boot_backups/state_20261213_115817/geometry_tuples.jsonl, data/_state_ring/20261217_234050/geometry_tuples.jsonl, data/_state_ring/20261218_235156/geometry_tuples.jsonl, data/_state_ring/20261219_235955/geometry_tuples.jsonl, data/_state_ring/20261220_235156/geometry_tuples.jsonl, data/_state_ring/20261221_234123/geometry_tuples.jsonl, data/_state_ring/20261222_234542/geometry_tuples.jsonl, data/_state_ring/20261223_234951/geometry_tuples.jsonl, data/_state_ring/20261224_235508/geometry_tuples.jsonl, data/_state_ring/20261225_234309/geometry_tuples.jsonl, data/_state_ring/20261226_234738/geometry_tuples.jsonl, data/_state_ring/20261227_235338/geometry_tuples.jsonl, data/_state_ring/20261228_235959/geometry_tuples.jsonl, data/_state_ring/20261229_194411/geometry_tuples.jsonl, data/_state_ring/20261229_204422/geometry_tuples.jsonl, data/_state_ring/20261229_214432/geometry_tuples.jsonl, data/_state_ring/20261229_224443/geometry_tuples.jsonl, data/_state_ring/20261229_234454/geometry_tuples.jsonl, data/_state_ring/20261230_004505/geometry_tuples.jsonl, data/_state_ring/20261230_014517/geometry_tuples.jsonl, data/_state_ring/20261230_024527/geometry_tuples.jsonl, data/_state_ring/20261230_034538/geometry_tuples.jsonl, data/_state_ring/20261230_044548/geometry_tuples.jsonl, data/_state_ring/20261230_054559/geometry_tuples.jsonl, data/_state_ring/20261230_064608/geometry_tuples.jsonl, data/_state_ring/20261230_074618/geometry_tuples.jsonl, data/_state_ring/20261230_084628/geometry_tuples.jsonl, data/_state_ring/20261230_094639/geometry_tuples.jsonl, data/_state_ring/20261230_104650/geometry_tuples.jsonl, data/_state_ring/20261230_114713/geometry_tuples.jsonl, data/_state_ring/20261230_124725/geometry_tuples.jsonl, data/_state_ring/20261230_134737/geometry_tuples.jsonl, data/_state_ring/20261230_144748/geometry_tuples.jsonl, data/_state_ring/20261230_154759/geometry_tuples.jsonl, data/_state_ring/20261230_164810/geometry_tuples.jsonl, data/_state_ring/20261230_174820/geometry_tuples.jsonl, data/_state_ring/20261230_184834/geometry_tuples.jsonl, data/_state_ring/20261230_194845/geometry_tuples.jsonl, data/_state_ring/20261230_204856/geometry_tuples.jsonl, data/_state_ring/20261230_214910/geometry_tuples.jsonl, data/_state_ring/20261230_224925/geometry_tuples.jsonl, data/_state_ring/20261230_234944/geometry_tuples.jsonl, data/_state_ring/20261231_005008/geometry_tuples.jsonl, data/_state_ring/20261231_015028/geometry_tuples.jsonl, data/_state_ring/20261231_025053/geometry_tuples.jsonl, data/_state_ring/20261231_035113/geometry_tuples.jsonl, data/_state_ring/20261231_045138/geometry_tuples.jsonl, data/_state_ring/20261231_055200/geometry_tuples.jsonl, data/_state_ring/20261231_065227/geometry_tuples.jsonl, data/_state_ring/20261231_075310/geometry_tuples.jsonl, data/_state_ring/20261231_085328/geometry_tuples.jsonl, data/_state_ring/20261231_095357/geometry_tuples.jsonl, data/_state_ring/20261231_105425/geometry_tuples.jsonl, data/_state_ring/20261231_115508/geometry_tuples.jsonl, data/_state_ring/20261231_125521/geometry_tuples.jsonl, data/_state_ring/20261231_135535/geometry_tuples.jsonl, data/_state_ring/20261231_141540/geometry_tuples.jsonl, data/_state_ring/20261231_143544/geometry_tuples.jsonl, data/_state_ring/20261231_145550/geometry_tuples.jsonl, data/_state_ring/20261231_151554/geometry_tuples.jsonl, data/_state_ring/20261231_153558/geometry_tuples.jsonl, data/_state_ring/20261231_155602/geometry_tuples.jsonl, data/_state_ring/20261231_161629/geometry_tuples.jsonl, data/_state_ring/20261231_163633/geometry_tuples.jsonl, data/_state_ring/20261231_170057/geometry_tuples.jsonl, data/_state_ring/20261231_172104/geometry_tuples.jsonl, data/_state_ring/20261231_174107/geometry_tuples.jsonl, data/_state_ring/20261231_180111/geometry_tuples.jsonl, data/_state_ring/20261231_182115/geometry_tuples.jsonl, data/_state_ring/20261231_184120/geometry_tuples.jsonl, data/_state_ring/20261231_190124/geometry_tuples.jsonl, data/_state_ring/20261231_192132/geometry_tuples.jsonl, data/_state_ring/20261231_194135/geometry_tuples.jsonl, data/_state_ring/20261231_200141/geometry_tuples.jsonl
- [MISSING] `job_queue.jsonl`
- [OK] `logs/idle_shadow.jsonl` -> data/logs/idle_shadow.jsonl (107181 lines)
- [OK] `moments.jsonl` -> data/moments.jsonl (92593 lines)

### decoupled_judge_pattern (plans)
**Idea:** Per-subsystem audit (J-0362, 2026-08-29, decision:D-0071) of where Nascence's decoupled-judge design law is genuinely still missing. Confirms T4 (2026-08-19) and curiosity LP already fixed; finds dream resolution scoring and active-imagination novelty scoring still self-referential/self-reported with concrete build call sites spawned (J-0375, J-0376); finds provenance importance-from-storage is a real gap that doesn't fit the judge_panel/deliberative_judge pattern, opened as D-0084 instead.
**Code files:**
- [OK] `core/associative_recall.py`
- [OK] `core/curiosity_worth.py`
- [OK] `core/deliberative_judge.py`
- [OK] `core/essay_lesson.py`
- [OK] `core/judge_panel.py`
- [OK] `core/left_lane.py`
- [OK] `core/loop_metabolism.py`
- [OK] `core/memory/store.py`
- [OK] `core/memory_edges.py`
- [OK] `core/wandering.py`
- [AMBIGUOUS] `journal_grounding_shadow.py` -> candidates: core/journal_grounding_shadow.py, data/_lab/J-5740/code/core/journal_grounding_shadow.py
- [OK] `nodes/dream_node.py`
- [OK] `nodes/inner_monologue_node.py`
- [OK] `nodes/subconscious_node.py`
- [OK] `scripts/du_pulse.py`
- [AMBIGUOUS] `watershed_promote.py` -> candidates: core/watershed_promote.py, data/_lab/J-5740/code/core/watershed_promote.py
**Data/evidence files:**
- [OK] `data/active_imagination_judge_shadow.jsonl` -> data/active_imagination_judge_shadow.jsonl (4722 lines)
- [OK] `data/logs/dream_resolution_shadow.jsonl` -> data/logs/dream_resolution_shadow.jsonl (522 lines)
- [OK] `data/read_count_importance_shadow.jsonl` -> data/read_count_importance_shadow.jsonl (131164 lines)

### dosed_coupling (plans)
**Idea:** 🟢 LIVE — ★★★ DOSED COUPLING (2026-09-04) — founder: 'probably the most important thing we have on Du's cognitive side; all future designs must be designed with it in mind if it is a go.' Staged plan docs/plans/dosed_coupling.md; Phase 0+Phase 1 (publish + ride log) both LIVE, running 22+ days (38.6k publish rows, still 0 ride rows — no reader wired yet); Phase 1's genuine 7-day read PASSED (F-1304). §4b Phase 2 (residual cups, hub tuple, speech/thought concurrency) DRAFTED 2026-09-27, not yet ruled — J-1462 needs a founder answer before any Phase 2 code. Loops publish typed coordinate tuples; reading is dosed per stop (cup/bucket/hose), dispatched by surprise vs the line's own history, habituated by squishy springs; never a mesh.
**Code files:**
- [OK] `core/climate_engine.py`
- [OK] `core/competence.py`
- [OK] `core/coupling_rides.py`
- [OK] `core/lane2_break_habituation.py`
- [OK] `core/orchestrator.py`
- [OK] `core/prediction_error.py`
- [OK] `core/schema.py`
- [OK] `core/transport_manager.py`
- [OK] `nodes/perception_node.py`
**Data/evidence files:**
- [AMBIGUOUS] `commitment_active.json` -> candidates: data/commitment_active.json, data/_trash/20261230/labs/20261031_064207/commitment_active.json, data/_trash/20261229/labs/20261030_173327/commitment_active.json, data/_trash/20261229/labs/20261030_173339/commitment_active.json, data/_trash/20261227/boot_backups/state_20261211_213028/commitment_active.json, data/_trash/20261227/boot_backups/state_20261213_115817/commitment_active.json, data/_state_ring/20261217_234050/commitment_active.json, data/_state_ring/20261218_235156/commitment_active.json, data/_state_ring/20261219_235955/commitment_active.json, data/_state_ring/20261220_235156/commitment_active.json, data/_state_ring/20261221_234123/commitment_active.json, data/_state_ring/20261222_234542/commitment_active.json, data/_state_ring/20261223_234951/commitment_active.json, data/_state_ring/20261224_235508/commitment_active.json, data/_state_ring/20261225_234309/commitment_active.json, data/_state_ring/20261226_234738/commitment_active.json, data/_state_ring/20261227_235338/commitment_active.json, data/_state_ring/20261228_235959/commitment_active.json, data/_state_ring/20261229_194411/commitment_active.json, data/_state_ring/20261229_204422/commitment_active.json, data/_state_ring/20261229_214432/commitment_active.json, data/_state_ring/20261229_224443/commitment_active.json, data/_state_ring/20261229_234454/commitment_active.json, data/_state_ring/20261230_004505/commitment_active.json, data/_state_ring/20261230_014517/commitment_active.json, data/_state_ring/20261230_024527/commitment_active.json, data/_state_ring/20261230_034538/commitment_active.json, data/_state_ring/20261230_044548/commitment_active.json, data/_state_ring/20261230_054559/commitment_active.json, data/_state_ring/20261230_064608/commitment_active.json, data/_state_ring/20261230_074618/commitment_active.json, data/_state_ring/20261230_084628/commitment_active.json, data/_state_ring/20261230_094639/commitment_active.json, data/_state_ring/20261230_104650/commitment_active.json, data/_state_ring/20261230_114713/commitment_active.json, data/_state_ring/20261230_124725/commitment_active.json, data/_state_ring/20261230_134737/commitment_active.json, data/_state_ring/20261230_144748/commitment_active.json, data/_state_ring/20261230_154759/commitment_active.json, data/_state_ring/20261230_164810/commitment_active.json, data/_state_ring/20261230_174820/commitment_active.json, data/_state_ring/20261230_184834/commitment_active.json, data/_state_ring/20261230_194845/commitment_active.json, data/_state_ring/20261230_204856/commitment_active.json, data/_state_ring/20261230_214910/commitment_active.json, data/_state_ring/20261230_224925/commitment_active.json, data/_state_ring/20261230_234944/commitment_active.json, data/_state_ring/20261231_005008/commitment_active.json, data/_state_ring/20261231_015028/commitment_active.json, data/_state_ring/20261231_025053/commitment_active.json, data/_state_ring/20261231_035113/commitment_active.json, data/_state_ring/20261231_045138/commitment_active.json, data/_state_ring/20261231_055200/commitment_active.json, data/_state_ring/20261231_065227/commitment_active.json, data/_state_ring/20261231_075310/commitment_active.json, data/_state_ring/20261231_085328/commitment_active.json, data/_state_ring/20261231_095357/commitment_active.json, data/_state_ring/20261231_105425/commitment_active.json, data/_state_ring/20261231_115508/commitment_active.json, data/_state_ring/20261231_125521/commitment_active.json, data/_state_ring/20261231_135535/commitment_active.json, data/_state_ring/20261231_141540/commitment_active.json, data/_state_ring/20261231_143544/commitment_active.json, data/_state_ring/20261231_145550/commitment_active.json, data/_state_ring/20261231_151554/commitment_active.json, data/_state_ring/20261231_153558/commitment_active.json, data/_state_ring/20261231_155602/commitment_active.json, data/_state_ring/20261231_161629/commitment_active.json, data/_state_ring/20261231_163633/commitment_active.json, data/_state_ring/20261231_170057/commitment_active.json, data/_state_ring/20261231_172104/commitment_active.json, data/_state_ring/20261231_174107/commitment_active.json, data/_state_ring/20261231_180111/commitment_active.json, data/_state_ring/20261231_182115/commitment_active.json, data/_state_ring/20261231_184120/commitment_active.json, data/_state_ring/20261231_190124/commitment_active.json, data/_state_ring/20261231_192132/commitment_active.json, data/_state_ring/20261231_194135/commitment_active.json, data/_state_ring/20261231_200141/commitment_active.json, data/_lab/20261105_071841/commitment_active.json, data/_lab/20261105_174756/commitment_active.json, data/_lab/20261105_175024/commitment_active.json, data/_lab/20261106_071850/commitment_active.json, data/_lab/20261114_132158/commitment_active.json, data/_lab/20261115_053420/commitment_active.json, data/_lab/20261121_155002/commitment_active.json, data/_lab/20261121_155006/commitment_active.json, data/_lab/20261121_155012/commitment_active.json, data/_lab/20261121_155014/commitment_active.json, data/_lab/20261124_155340/commitment_active.json, data/_lab/20261124_155340_p36284/commitment_active.json, data/_lab/20261124_180622/commitment_active.json, data/_lab/20261128_235313/commitment_active.json, data/_lab/20261129_000044/commitment_active.json, data/_lab/20261226_224907/sandbox_data/commitment_active.json, data/_lab/20261226_223727/sandbox_data/commitment_active.json, data/_lab/20261226_221626/sandbox_data/commitment_active.json, data/_lab/20261124_180416/sandbox_data/commitment_active.json, data/_lab/20261124_154838/sandbox_data/commitment_active.json, data/_lab/20261124_154837/sandbox_data/commitment_active.json, data/_lab/20261120_103403/sandbox_data/commitment_active.json, data/_lab/20261118_170303/sandbox_data/commitment_active.json, data/_lab/20261118_165748/sandbox_data/commitment_active.json, data/_lab/20261118_165253/sandbox_data/commitment_active.json, data/_lab/20261118_161657/sandbox_data/commitment_active.json, data/_lab/20261118_161507/sandbox_data/commitment_active.json, data/_lab/20261115_053548/sandbox_data/commitment_active.json, data/_lab/20261114_213331/sandbox_data/commitment_active.json, data/_lab/20261114_023004/sandbox_data/commitment_active.json
- [OK] `commitment_ledger.jsonl` -> data/commitment_ledger.jsonl (22305 lines)
- [OK] `data/coupling_rides.jsonl` -> data/coupling_rides.jsonl (402448 lines)
- [OK] `deliberation_log.jsonl` -> data/deliberation_log.jsonl (47570 lines)
- [OK] `pursuits_active.json` -> data/pursuits_active.json (39040900B)
- [OK] `stream_drive_shadow.jsonl` -> data/stream_drive_shadow.jsonl (92592 lines)
- [AMBIGUOUS] `subconscious_state.json` -> candidates: data/subconscious_state.json, data/_trash/20261227/snapshots/20261211/subconscious_state.json, data/_trash/20261227/labs/20261028_090331/subconscious_state.json, data/_trash/20261227/labs/20261028_090558/subconscious_state.json, data/_trash/20261227/labs/20261028_090745/subconscious_state.json, data/_trash/20261227/boot_backups/state_20261211_213028/subconscious_state.json, data/_trash/20261227/boot_backups/state_20261213_115817/subconscious_state.json, data/_state_ring/20261217_234050/subconscious_state.json, data/_state_ring/20261218_235156/subconscious_state.json, data/_state_ring/20261219_235955/subconscious_state.json, data/_state_ring/20261220_235156/subconscious_state.json, data/_state_ring/20261221_234123/subconscious_state.json, data/_state_ring/20261222_234542/subconscious_state.json, data/_state_ring/20261223_234951/subconscious_state.json, data/_state_ring/20261224_235508/subconscious_state.json, data/_state_ring/20261225_234309/subconscious_state.json, data/_state_ring/20261226_234738/subconscious_state.json, data/_state_ring/20261227_235338/subconscious_state.json, data/_state_ring/20261228_235959/subconscious_state.json, data/_state_ring/20261229_194411/subconscious_state.json, data/_state_ring/20261229_204422/subconscious_state.json, data/_state_ring/20261229_214432/subconscious_state.json, data/_state_ring/20261229_224443/subconscious_state.json, data/_state_ring/20261229_234454/subconscious_state.json, data/_state_ring/20261230_004505/subconscious_state.json, data/_state_ring/20261230_014517/subconscious_state.json, data/_state_ring/20261230_024527/subconscious_state.json, data/_state_ring/20261230_034538/subconscious_state.json, data/_state_ring/20261230_044548/subconscious_state.json, data/_state_ring/20261230_054559/subconscious_state.json, data/_state_ring/20261230_064608/subconscious_state.json, data/_state_ring/20261230_074618/subconscious_state.json, data/_state_ring/20261230_084628/subconscious_state.json, data/_state_ring/20261230_094639/subconscious_state.json, data/_state_ring/20261230_104650/subconscious_state.json, data/_state_ring/20261230_114713/subconscious_state.json, data/_state_ring/20261230_124725/subconscious_state.json, data/_state_ring/20261230_134737/subconscious_state.json, data/_state_ring/20261230_144748/subconscious_state.json, data/_state_ring/20261230_154759/subconscious_state.json, data/_state_ring/20261230_164810/subconscious_state.json, data/_state_ring/20261230_174820/subconscious_state.json, data/_state_ring/20261230_184834/subconscious_state.json, data/_state_ring/20261230_194845/subconscious_state.json, data/_state_ring/20261230_204856/subconscious_state.json, data/_state_ring/20261230_214910/subconscious_state.json, data/_state_ring/20261230_224925/subconscious_state.json, data/_state_ring/20261230_234944/subconscious_state.json, data/_state_ring/20261231_005008/subconscious_state.json, data/_state_ring/20261231_015028/subconscious_state.json, data/_state_ring/20261231_025053/subconscious_state.json, data/_state_ring/20261231_035113/subconscious_state.json, data/_state_ring/20261231_045138/subconscious_state.json, data/_state_ring/20261231_055200/subconscious_state.json, data/_state_ring/20261231_065227/subconscious_state.json, data/_state_ring/20261231_075310/subconscious_state.json, data/_state_ring/20261231_085328/subconscious_state.json, data/_state_ring/20261231_095357/subconscious_state.json, data/_state_ring/20261231_105425/subconscious_state.json, data/_state_ring/20261231_115508/subconscious_state.json, data/_state_ring/20261231_125521/subconscious_state.json, data/_state_ring/20261231_135535/subconscious_state.json, data/_state_ring/20261231_141540/subconscious_state.json, data/_state_ring/20261231_143544/subconscious_state.json, data/_state_ring/20261231_145550/subconscious_state.json, data/_state_ring/20261231_151554/subconscious_state.json, data/_state_ring/20261231_153558/subconscious_state.json, data/_state_ring/20261231_155602/subconscious_state.json, data/_state_ring/20261231_161629/subconscious_state.json, data/_state_ring/20261231_163633/subconscious_state.json, data/_state_ring/20261231_170057/subconscious_state.json, data/_state_ring/20261231_172104/subconscious_state.json, data/_state_ring/20261231_174107/subconscious_state.json, data/_state_ring/20261231_180111/subconscious_state.json, data/_state_ring/20261231_182115/subconscious_state.json, data/_state_ring/20261231_184120/subconscious_state.json, data/_state_ring/20261231_190124/subconscious_state.json, data/_state_ring/20261231_192132/subconscious_state.json, data/_state_ring/20261231_194135/subconscious_state.json, data/_state_ring/20261231_200141/subconscious_state.json, data/_lab/20261105_151216/subconscious_state.json, data/_lab/20261105_151225/subconscious_state.json, data/_lab/20261105_151436/subconscious_state.json, data/_lab/20261105_151438/subconscious_state.json, data/_lab/20261105_151854/subconscious_state.json, data/_lab/20261105_151905/subconscious_state.json, data/_lab/20261105_151947/subconscious_state.json, data/_lab/20261105_165539/subconscious_state.json, data/_lab/20261105_200919/subconscious_state.json, data/_lab/20261105_200932/subconscious_state.json, data/_lab/20261106_225634/subconscious_state.json, data/_lab/20261106_225649/subconscious_state.json, data/_lab/20261106_225656/subconscious_state.json, data/_lab/20261106_225834/subconscious_state.json, data/_lab/20261106_230057/subconscious_state.json, data/_lab/20261106_230059/subconscious_state.json, data/_lab/20261106_230235/subconscious_state.json, data/_lab/20261106_230237/subconscious_state.json, data/_lab/20261106_230310/subconscious_state.json, data/_lab/20261106_230723/subconscious_state.json, data/_lab/20261114_235427/subconscious_state.json, data/_lab/20261114_235433/subconscious_state.json, data/_lab/20261115_053736/subconscious_state.json, data/_lab/20261115_202318/subconscious_state.json, data/_lab/20261115_202323/subconscious_state.json, data/_lab/20261116_162923/subconscious_state.json, data/_lab/20261116_162947/subconscious_state.json, data/_lab/20261117_171500/subconscious_state.json, data/_lab/20261118_164545/subconscious_state.json, data/_lab/20261124_155027/subconscious_state.json, data/_lab/20261124_155027_p28712/subconscious_state.json, data/_lab/20261124_180440/subconscious_state.json, data/_lab/20261126_140838/subconscious_state.json, data/_lab/20261126_141222/subconscious_state.json, data/_lab/20261211_162213/subconscious_state.json, data/_lab/20261214_161328/subconscious_state.json, data/_lab/20261214_161414/subconscious_state.json, data/_lab/20261214_162812/subconscious_state.json, data/_lab/20261226_221811/subconscious_state.json, data/_lab/20261226_222802/subconscious_state.json, data/_lab/20261226_223638/subconscious_state.json, data/_lab/20261226_223659/subconscious_state.json, data/_lab/20261226_225144/subconscious_state.json, data/_crash_recovery_20261125/candidate/subconscious_state.json, data/_crash_recovery_20261125/parked_live/subconscious_state.json

### emissary_lane2 (plans)
**Idea:** ⚪ PARTIAL — the Emissary's deterministic, zero-LLM fact-graph (core/object_graph.py) tracking what Du has actually been exposed to and how — per-property epistemic history, windowed trend shapes, coreference held uncertain — originally called 'Lane 2' until renamed 08-19 once it became clear it was a ledger, not a standing voice. BUILT index/produce-only 2026-08-29 (J-0363) but not wired into any consumer/read path; the related grounding leak-gate (D-0153) is LIVE since 2026-09-05 and validated (F-1575).
**Code files:**
- [OK] `core/competence.py`
- [OK] `core/emissary.py`
- [OK] `core/emissary_tension.py`
- [OK] `core/epistemic_state.py`
- [OK] `core/left_lane.py`
- [MISSING] `core/memory/ghost_weaver.py`
- [OK] `core/memory_edges.py`
- [OK] `core/object_graph.py`
- [OK] `core/prediction_error.py`
- [OK] `core/source_model.py`
- [AMBIGUOUS] `ghost_tuples.py` -> candidates: core/ghost_tuples.py, data/_lab/J-5740/code/core/ghost_tuples.py
- [AMBIGUOUS] `inner_monologue_node.py` -> candidates: nodes/inner_monologue_node.py, data/_lab/J-5740/code/nodes/inner_monologue_node.py
- [AMBIGUOUS] `judge_panel.py` -> candidates: core/judge_panel.py, data/_lab/J-5740/code/core/judge_panel.py
- [AMBIGUOUS] `librarian.py` -> candidates: core/librarian.py, scripts/librarian.py, data/_lab/J-5740/code/core/librarian.py, data/_lab/J-5740/code/scripts/librarian.py
- [AMBIGUOUS] `peers.py` -> candidates: core/peers.py, data/_lab/J-5740/code/core/peers.py
- [OK] `scripts/lane2_lab.py`
- [AMBIGUOUS] `soundscape.py` -> candidates: core/soundscape.py, data/_lab/J-5740/code/core/soundscape.py
- [AMBIGUOUS] `subconscious_node.py` -> candidates: nodes/subconscious_node.py, data/_lab/J-5740/code/nodes/subconscious_node.py
- [AMBIGUOUS] `world_manifest.py` -> candidates: core/world_manifest.py, data/_lab/J-5740/code/core/world_manifest.py

### emotion_rethink (plans)
**Idea:** ⛔ RETIRED 12-19, superseded by core_affect_and_appraisal. Inverts the affect stack so core valence/arousal are read from the grounded protoself (homeostasis.py) instead of invented by the LLM emotion_node from percept text; Phase 1 re-sourcing is BUILT and LIVE (AFFECT_SOURCE_PROTOSELF=True, flipped 2026-07-07), Phase 2 construction layer is shadow-built pending three experiment gates.
**Code files:**
- [AMBIGUOUS] `arousal.py` -> candidates: core/arousal.py, data/_lab/J-5740/code/core/arousal.py
- [AMBIGUOUS] `climate_engine.py` -> candidates: core/climate_engine.py, data/_lab/J-5740/code/core/climate_engine.py
- [AMBIGUOUS] `concerns.py` -> candidates: core/concerns.py, data/_lab/J-5740/code/core/concerns.py
- [OK] `core/affect_divergence.py`
- [OK] `core/emotion_construction.py`
- [OK] `core/schema.py`
- [AMBIGUOUS] `episodic_buffer_node.py` -> candidates: nodes/episodic_buffer_node.py, data/_lab/J-5740/code/nodes/episodic_buffer_node.py
- [AMBIGUOUS] `executive_node.py` -> candidates: nodes/executive_node.py, data/_lab/J-5740/code/nodes/executive_node.py
- [AMBIGUOUS] `homeostasis.py` -> candidates: core/homeostasis.py, data/_lab/J-5740/code/core/homeostasis.py
- [AMBIGUOUS] `inner_monologue_node.py` -> candidates: nodes/inner_monologue_node.py, data/_lab/J-5740/code/nodes/inner_monologue_node.py
- [AMBIGUOUS] `mood.py` -> candidates: core/mood.py, data/_lab/J-5740/code/core/mood.py
- [OK] `nodes/emotion_node.py`
- [AMBIGUOUS] `orchestrator.py` -> candidates: core/orchestrator.py, data/_lab/J-5740/code/core/orchestrator.py
- [AMBIGUOUS] `recall_node.py` -> candidates: nodes/recall_node.py, data/_lab/J-5740/code/nodes/recall_node.py
- [AMBIGUOUS] `reflection_node.py` -> candidates: nodes/reflection_node.py, data/_lab/J-5740/code/nodes/reflection_node.py
- [AMBIGUOUS] `satisfaction.py` -> candidates: core/satisfaction.py, data/_lab/J-5740/code/core/satisfaction.py
**Data/evidence files:**
- [OK] `data/affect_divergence_shadow.jsonl` -> data/affect_divergence_shadow.jsonl (17397 lines)
- [OK] `data/affect_log.jsonl` -> data/affect_log.jsonl (5381 lines)
- [OK] `data/emotion_construction_shadow.jsonl` -> data/emotion_construction_shadow.jsonl (3216 lines)
- [OK] `data/felt_preamble_log.jsonl` -> data/felt_preamble_log.jsonl (96360 lines)
- [OK] `data/homeostasis_shadow.jsonl` -> data/homeostasis_shadow.jsonl (11902 lines)

### epistemics_phase_c (plans)
**Idea:** 🟡 SHADOW — C0 Path 1 (contradiction-triggered Tier-3 witness probe) BUILT 2026-09-25 (J-1343, F-1899/F-1903) in core/competence.py + orchestrator.py startup wiring; verified via isolated unit tests only (27/27), restart-gated, never run against live Du. Path 2 (proactive sampling) and C1 (calibration consumption) remain design-only.
**Code files:**
- [AMBIGUOUS] `bootstrap_report.py` -> candidates: scripts/bootstrap_report.py, data/_lab/J-5740/code/scripts/bootstrap_report.py
- [OK] `core/competence.py`
- [OK] `core/source_model.py`
- [AMBIGUOUS] `nascence_cpu_server.py` -> candidates: scripts/nascence_cpu_server.py, data/_lab/J-5740/code/scripts/nascence_cpu_server.py, deploy/ramses/nascence_cpu_server.py
- [AMBIGUOUS] `orchestrator.py` -> candidates: core/orchestrator.py, data/_lab/J-5740/code/core/orchestrator.py
**Data/evidence files:**
- [OK] `data/accuracy_observations.jsonl` -> data/accuracy_observations.jsonl (47 lines)

### error_pathway (plans)
**Idea:** 🟢 LIVE — Nascence Error Pathway — the 4th memory pathway (retraction/correction). Six modules (detect/record/human-retract, architecture-fabrication conviction, separate retraction ledger, known-errors Recall-override) all genuinely wired into the live orchestrator, none behind a shadow flag.
**Code files:**
- [AMBIGUOUS] `competence.py` -> candidates: core/competence.py, data/_lab/J-5740/code/core/competence.py
- [OK] `core/conflict_trace.py`
- [OK] `core/error_pathway.py`
- [OK] `core/orchestrator.py`
- [OK] `core/recall_provenance.py`
- [OK] `core/retraction_ledger.py`
- [OK] `core/scholar.py`
- [OK] `core/task_constraints.py`
- [OK] `core/told.py`
- [OK] `nodes/inner_monologue_node.py`
- [AMBIGUOUS] `reflection_node.py` -> candidates: nodes/reflection_node.py, data/_lab/J-5740/code/nodes/reflection_node.py
- [OK] `scripts/du_pulse.py`
- [OK] `scripts/session_digest.py`
**Data/evidence files:**
- [OK] `conflict_trace.jsonl` -> data/conflict_trace.jsonl (4186 lines)
- [OK] `data/affect_log.jsonl` -> data/affect_log.jsonl (5381 lines)
- [OK] `data/error_patterns.jsonl` -> data/error_patterns.jsonl (1 lines)
- [OK] `data/error_records.jsonl` -> data/error_records.jsonl (18 lines)
- [OK] `data/founder_conversation_log.jsonl` -> data/founder_conversation_log.jsonl (203 lines)
- [OK] `data/logs/reply_discharge_shadow.jsonl` -> data/logs/reply_discharge_shadow.jsonl (28 lines)
- [OK] `data/prompt_budget_shadow.jsonl` -> data/prompt_budget_shadow.jsonl (86052 lines)
- [OK] `data/retractions.jsonl` -> data/retractions.jsonl (1 lines)
- [AMBIGUOUS] `dream_log.jsonl` -> candidates: data/dream_log.jsonl, data/_trash/20261227/labs/20261028_090331/dream_log.jsonl, data/_trash/20261227/labs/20261028_090558/dream_log.jsonl, data/_trash/20261227/labs/20261028_090745/dream_log.jsonl, data/_lab/20261105_151216/dream_log.jsonl, data/_lab/20261105_151225/dream_log.jsonl, data/_lab/20261105_151436/dream_log.jsonl, data/_lab/20261105_151438/dream_log.jsonl, data/_lab/20261105_151854/dream_log.jsonl, data/_lab/20261105_151905/dream_log.jsonl, data/_lab/20261105_151947/dream_log.jsonl, data/_lab/20261105_165539/dream_log.jsonl, data/_lab/20261105_200919/dream_log.jsonl, data/_lab/20261105_200932/dream_log.jsonl, data/_lab/20261106_225634/dream_log.jsonl, data/_lab/20261106_225649/dream_log.jsonl, data/_lab/20261106_225656/dream_log.jsonl, data/_lab/20261106_225834/dream_log.jsonl, data/_lab/20261106_230057/dream_log.jsonl, data/_lab/20261106_230059/dream_log.jsonl, data/_lab/20261106_230235/dream_log.jsonl, data/_lab/20261106_230237/dream_log.jsonl, data/_lab/20261106_230310/dream_log.jsonl, data/_lab/20261106_230723/dream_log.jsonl, data/_lab/20261114_235427/dream_log.jsonl, data/_lab/20261114_235433/dream_log.jsonl, data/_lab/20261115_202318/dream_log.jsonl, data/_lab/20261115_202323/dream_log.jsonl, data/_lab/20261116_162923/dream_log.jsonl, data/_lab/20261116_162947/dream_log.jsonl, data/_lab/20261117_171500/dream_log.jsonl, data/_lab/20261126_140838/dream_log.jsonl, data/_lab/20261126_141222/dream_log.jsonl, data/_lab/20261211_162213/dream_log.jsonl
- [OK] `recall_provenance_log.jsonl` -> data/recall_provenance_log.jsonl (3839 lines)
- [AMBIGUOUS] `satisfaction_state.json` -> candidates: data/satisfaction_state.json, data/_trash/20261229/labs/20261030_134626/satisfaction_state.json, data/_trash/20261229/labs/20261030_172716/satisfaction_state.json, data/_trash/20261229/labs/20261030_172720/satisfaction_state.json, data/_trash/20261227/labs/20261028_074834/satisfaction_state.json, data/_trash/20261227/labs/20261028_074853/satisfaction_state.json, data/_trash/20261227/labs/20261028_074911/satisfaction_state.json, data/_trash/20261227/labs/20261028_074916/satisfaction_state.json, data/_trash/20261227/labs/20261028_082823/satisfaction_state.json, data/_trash/20261227/labs/20261028_082828/satisfaction_state.json, data/_trash/20261227/labs/20261028_082915/satisfaction_state.json, data/_trash/20261227/labs/20261028_082919/satisfaction_state.json, data/_trash/20261227/labs/20261028_083106/satisfaction_state.json, data/_trash/20261227/labs/20261028_090434/satisfaction_state.json, data/_state_ring/20261217_234050/satisfaction_state.json, data/_state_ring/20261218_235156/satisfaction_state.json, data/_state_ring/20261219_235955/satisfaction_state.json, data/_state_ring/20261220_235156/satisfaction_state.json, data/_state_ring/20261221_234123/satisfaction_state.json, data/_state_ring/20261222_234542/satisfaction_state.json, data/_state_ring/20261223_234951/satisfaction_state.json, data/_state_ring/20261224_235508/satisfaction_state.json, data/_state_ring/20261225_234309/satisfaction_state.json, data/_state_ring/20261226_234738/satisfaction_state.json, data/_state_ring/20261227_235338/satisfaction_state.json, data/_state_ring/20261228_235959/satisfaction_state.json, data/_state_ring/20261229_194411/satisfaction_state.json, data/_state_ring/20261229_204422/satisfaction_state.json, data/_state_ring/20261229_214432/satisfaction_state.json, data/_state_ring/20261229_224443/satisfaction_state.json, data/_state_ring/20261229_234454/satisfaction_state.json, data/_state_ring/20261230_004505/satisfaction_state.json, data/_state_ring/20261230_014517/satisfaction_state.json, data/_state_ring/20261230_024527/satisfaction_state.json, data/_state_ring/20261230_034538/satisfaction_state.json, data/_state_ring/20261230_044548/satisfaction_state.json, data/_state_ring/20261230_054559/satisfaction_state.json, data/_state_ring/20261230_064608/satisfaction_state.json, data/_state_ring/20261230_074618/satisfaction_state.json, data/_state_ring/20261230_084628/satisfaction_state.json, data/_state_ring/20261230_094639/satisfaction_state.json, data/_state_ring/20261230_104650/satisfaction_state.json, data/_state_ring/20261230_114713/satisfaction_state.json, data/_state_ring/20261230_124725/satisfaction_state.json, data/_state_ring/20261230_134737/satisfaction_state.json, data/_state_ring/20261230_144748/satisfaction_state.json, data/_state_ring/20261230_154759/satisfaction_state.json, data/_state_ring/20261230_164810/satisfaction_state.json, data/_state_ring/20261230_174820/satisfaction_state.json, data/_state_ring/20261230_184834/satisfaction_state.json, data/_state_ring/20261230_194845/satisfaction_state.json, data/_state_ring/20261230_204856/satisfaction_state.json, data/_state_ring/20261230_214910/satisfaction_state.json, data/_state_ring/20261230_224925/satisfaction_state.json, data/_state_ring/20261230_234944/satisfaction_state.json, data/_state_ring/20261231_005008/satisfaction_state.json, data/_state_ring/20261231_015028/satisfaction_state.json, data/_state_ring/20261231_025053/satisfaction_state.json, data/_state_ring/20261231_035113/satisfaction_state.json, data/_state_ring/20261231_045138/satisfaction_state.json, data/_state_ring/20261231_055200/satisfaction_state.json, data/_state_ring/20261231_065227/satisfaction_state.json, data/_state_ring/20261231_075310/satisfaction_state.json, data/_state_ring/20261231_085328/satisfaction_state.json, data/_state_ring/20261231_095357/satisfaction_state.json, data/_state_ring/20261231_105425/satisfaction_state.json, data/_state_ring/20261231_115508/satisfaction_state.json, data/_state_ring/20261231_125521/satisfaction_state.json, data/_state_ring/20261231_135535/satisfaction_state.json, data/_state_ring/20261231_141540/satisfaction_state.json, data/_state_ring/20261231_143544/satisfaction_state.json, data/_state_ring/20261231_145550/satisfaction_state.json, data/_state_ring/20261231_151554/satisfaction_state.json, data/_state_ring/20261231_153558/satisfaction_state.json, data/_state_ring/20261231_155602/satisfaction_state.json, data/_state_ring/20261231_161629/satisfaction_state.json, data/_state_ring/20261231_163633/satisfaction_state.json, data/_state_ring/20261231_170057/satisfaction_state.json, data/_state_ring/20261231_172104/satisfaction_state.json, data/_state_ring/20261231_174107/satisfaction_state.json, data/_state_ring/20261231_180111/satisfaction_state.json, data/_state_ring/20261231_182115/satisfaction_state.json, data/_state_ring/20261231_184120/satisfaction_state.json, data/_state_ring/20261231_190124/satisfaction_state.json, data/_state_ring/20261231_192132/satisfaction_state.json, data/_state_ring/20261231_194135/satisfaction_state.json, data/_state_ring/20261231_200141/satisfaction_state.json, data/_lab/20261105_145459/satisfaction_state.json, data/_lab/20261105_145511/satisfaction_state.json, data/_lab/20261105_145516/satisfaction_state.json, data/_lab/20261105_145543/satisfaction_state.json, data/_lab/20261105_145555/satisfaction_state.json, data/_lab/20261105_145723/satisfaction_state.json, data/_lab/20261105_145733/satisfaction_state.json, data/_lab/20261105_150352/satisfaction_state.json, data/_lab/20261105_152052/satisfaction_state.json, data/_lab/20261105_152210/satisfaction_state.json, data/_lab/20261105_165543/satisfaction_state.json, data/_lab/20261105_170004/satisfaction_state.json, data/_lab/20261106_073117/satisfaction_state.json, data/_lab/20261106_103935/satisfaction_state.json, data/_lab/20261106_103942/satisfaction_state.json, data/_lab/20261106_104414/satisfaction_state.json, data/_lab/20261106_104431/satisfaction_state.json, data/_lab/20261106_104457/satisfaction_state.json, data/_lab/20261106_104519/satisfaction_state.json, data/_lab/20261106_104602/satisfaction_state.json, data/_lab/20261106_104604/satisfaction_state.json, data/_lab/20261106_104608/satisfaction_state.json, data/_lab/20261106_104617/satisfaction_state.json, data/_lab/20261106_104629/satisfaction_state.json, data/_lab/20261106_104638/satisfaction_state.json, data/_lab/20261106_104956/satisfaction_state.json, data/_lab/20261106_105008/satisfaction_state.json, data/_lab/20261106_105019/satisfaction_state.json, data/_lab/20261106_105231/satisfaction_state.json, data/_lab/20261106_105241/satisfaction_state.json, data/_lab/20261106_105254/satisfaction_state.json, data/_lab/20261106_105301/satisfaction_state.json, data/_lab/20261106_105305/satisfaction_state.json, data/_lab/20261106_105540/satisfaction_state.json, data/_lab/20261106_105545/satisfaction_state.json, data/_lab/20261106_105553/satisfaction_state.json, data/_lab/20261106_105603/satisfaction_state.json, data/_lab/20261106_105702/satisfaction_state.json, data/_lab/20261106_105713/satisfaction_state.json, data/_lab/20261106_105720/satisfaction_state.json, data/_lab/20261106_105725/satisfaction_state.json, data/_lab/20261106_105745/satisfaction_state.json, data/_lab/20261106_105754/satisfaction_state.json, data/_lab/20261106_110146/satisfaction_state.json, data/_lab/20261106_110155/satisfaction_state.json, data/_lab/20261106_110203/satisfaction_state.json, data/_lab/20261106_110219/satisfaction_state.json, data/_lab/20261106_121700/satisfaction_state.json, data/_lab/20261106_121703/satisfaction_state.json, data/_lab/20261106_122313/satisfaction_state.json, data/_lab/20261106_122315/satisfaction_state.json, data/_lab/20261106_123127/satisfaction_state.json, data/_lab/20261106_123132/satisfaction_state.json, data/_lab/20261106_123141/satisfaction_state.json, data/_lab/20261106_123148/satisfaction_state.json, data/_lab/20261106_134916/satisfaction_state.json, data/_lab/20261106_134923/satisfaction_state.json, data/_lab/20261106_135157/satisfaction_state.json, data/_lab/20261106_135336/satisfaction_state.json, data/_lab/20261106_135459/satisfaction_state.json, data/_lab/20261106_135522/satisfaction_state.json, data/_lab/20261106_135533/satisfaction_state.json, data/_lab/20261106_140214/satisfaction_state.json, data/_lab/20261106_140331/satisfaction_state.json, data/_lab/20261106_140404/satisfaction_state.json, data/_lab/20261106_225334/satisfaction_state.json, data/_lab/20261106_225411/satisfaction_state.json, data/_lab/20261106_225413/satisfaction_state.json, data/_lab/20261106_225637/satisfaction_state.json, data/_lab/20261106_225849/satisfaction_state.json, data/_lab/20261106_230102/satisfaction_state.json, data/_lab/20261106_230148/satisfaction_state.json, data/_lab/20261106_230239/satisfaction_state.json, data/_lab/20261106_230245/satisfaction_state.json, data/_lab/20261106_234306/satisfaction_state.json, data/_lab/20261106_234311/satisfaction_state.json, data/_lab/20261107_001220/satisfaction_state.json, data/_lab/20261107_003205/satisfaction_state.json, data/_lab/20261107_003403/satisfaction_state.json, data/_lab/20261107_074202/satisfaction_state.json, data/_lab/20261107_074758/satisfaction_state.json, data/_lab/20261107_085428/satisfaction_state.json, data/_lab/20261107_131640/satisfaction_state.json, data/_lab/20261107_131643/satisfaction_state.json, data/_lab/20261107_133930/satisfaction_state.json, data/_lab/20261107_133933/satisfaction_state.json, data/_lab/20261108_104126/satisfaction_state.json, data/_lab/20261108_104139/satisfaction_state.json, data/_lab/20261108_104144/satisfaction_state.json, data/_lab/20261108_104149/satisfaction_state.json, data/_lab/20261115_052859/satisfaction_state.json, data/_lab/20261115_052942/satisfaction_state.json, data/_lab/20261115_053022/satisfaction_state.json, data/_lab/20261115_054257/satisfaction_state.json, data/_lab/20261115_202720/satisfaction_state.json, data/_lab/20261115_202730/satisfaction_state.json, data/_lab/20261115_203645/satisfaction_state.json, data/_lab/20261115_204052/satisfaction_state.json, data/_lab/20261115_204109/satisfaction_state.json, data/_lab/20261115_204117/satisfaction_state.json, data/_lab/20261116_151150/satisfaction_state.json, data/_lab/20261116_151204/satisfaction_state.json, data/_lab/20261116_151210/satisfaction_state.json, data/_lab/20261116_162835/satisfaction_state.json, data/_lab/20261116_162919/satisfaction_state.json, data/_lab/20261116_162943/satisfaction_state.json, data/_lab/20261117_171451/satisfaction_state.json, data/_lab/20261117_183228/satisfaction_state.json, data/_lab/20261118_164416/satisfaction_state.json, data/_lab/20261118_164419/satisfaction_state.json, data/_lab/20261118_164837/satisfaction_state.json, data/_lab/20261118_165400/satisfaction_state.json, data/_lab/20261118_165842/satisfaction_state.json, data/_lab/20261118_170149/satisfaction_state.json, data/_lab/20261118_174330/satisfaction_state.json, data/_lab/20261118_174338/satisfaction_state.json, data/_lab/20261118_174438/satisfaction_state.json, data/_lab/20261118_174444/satisfaction_state.json, data/_lab/20261118_174452/satisfaction_state.json, data/_lab/20261121_022552/satisfaction_state.json, data/_lab/20261121_022607/satisfaction_state.json, data/_lab/20261121_022623/satisfaction_state.json, data/_lab/20261121_022657/satisfaction_state.json, data/_lab/20261121_142944/satisfaction_state.json, data/_lab/20261121_152548/satisfaction_state.json, data/_lab/20261124_153830/satisfaction_state.json, data/_lab/20261124_153830_p15644/satisfaction_state.json, data/_lab/20261124_153836/satisfaction_state.json, data/_lab/20261124_153836_p21780/satisfaction_state.json, data/_lab/20261124_155827/satisfaction_state.json, data/_lab/20261124_155827_p38424/satisfaction_state.json, data/_lab/20261124_180053/satisfaction_state.json, data/_lab/20261124_180055/satisfaction_state.json, data/_lab/20261124_180824/satisfaction_state.json, data/_lab/20261124_181021/satisfaction_state.json, data/_lab/20261126_214450/satisfaction_state.json, data/_lab/20261126_214501/satisfaction_state.json, data/_lab/20261126_231546/satisfaction_state.json, data/_lab/20261126_231628/satisfaction_state.json, data/_lab/20261126_231644/satisfaction_state.json, data/_lab/20261126_231706/satisfaction_state.json, data/_lab/20261126_231727/satisfaction_state.json, data/_lab/20261128_233223/satisfaction_state.json, data/_lab/20261128_233407/satisfaction_state.json, data/_lab/20261128_233419/satisfaction_state.json, data/_lab/20261128_233426/satisfaction_state.json, data/_lab/20261128_233432/satisfaction_state.json, data/_lab/20261128_233601/satisfaction_state.json, data/_lab/20261128_233611/satisfaction_state.json, data/_lab/20261128_233619/satisfaction_state.json, data/_lab/20261128_233624/satisfaction_state.json, data/_lab/20261128_233851/satisfaction_state.json, data/_lab/20261128_233904/satisfaction_state.json, data/_lab/20261128_233911/satisfaction_state.json, data/_lab/20261128_234056/satisfaction_state.json, data/_lab/20261128_234104/satisfaction_state.json, data/_lab/20261128_234159/satisfaction_state.json, data/_lab/20261128_234211/satisfaction_state.json, data/_lab/20261128_234219/satisfaction_state.json, data/_lab/20261128_235200/satisfaction_state.json, data/_lab/20261128_235201/satisfaction_state.json, data/_lab/20261128_235258/satisfaction_state.json, data/_lab/20261128_235303/satisfaction_state.json, data/_lab/20261128_235504/satisfaction_state.json, data/_lab/20261128_235857/satisfaction_state.json, data/_lab/20261128_235857_p28668/satisfaction_state.json, data/_lab/20261129_000027/satisfaction_state.json, data/_lab/20261129_000116/satisfaction_state.json, data/_lab/20261129_000427/satisfaction_state.json, data/_lab/20261129_000552/satisfaction_state.json, data/_lab/20261129_000607/satisfaction_state.json, data/_lab/20261129_000940/satisfaction_state.json, data/_lab/20261129_000950/satisfaction_state.json, data/_lab/20261129_001000/satisfaction_state.json, data/_lab/20261129_001025/satisfaction_state.json, data/_lab/20261129_001033/satisfaction_state.json, data/_lab/20261129_001043/satisfaction_state.json, data/_lab/20261129_001052/satisfaction_state.json, data/_lab/20261130_160802/satisfaction_state.json, data/_lab/20261130_160818/satisfaction_state.json, data/_lab/20261130_160828/satisfaction_state.json, data/_lab/20261130_160933/satisfaction_state.json, data/_lab/20261130_161150/satisfaction_state.json, data/_lab/20261130_161159/satisfaction_state.json, data/_lab/20261130_161207/satisfaction_state.json, data/_lab/20261130_161217/satisfaction_state.json, data/_lab/20261130_161227/satisfaction_state.json, data/_lab/20261130_161240/satisfaction_state.json, data/_lab/20261130_173059/satisfaction_state.json, data/_lab/20261130_173108/satisfaction_state.json, data/_lab/20261202_175731/satisfaction_state.json, data/_lab/20261202_175739/satisfaction_state.json, data/_lab/20261202_234256/satisfaction_state.json, data/_lab/20261202_234307/satisfaction_state.json, data/_lab/20261202_234314/satisfaction_state.json, data/_lab/20261206_180115/satisfaction_state.json, data/_lab/20261206_180125/satisfaction_state.json, data/_lab/20261206_180131/satisfaction_state.json, data/_lab/20261206_180154/satisfaction_state.json, data/_lab/20261206_180227/satisfaction_state.json, data/_lab/20261207_232710/satisfaction_state.json, data/_lab/20261207_232723/satisfaction_state.json, data/_lab/20261207_232804/satisfaction_state.json, data/_lab/20261207_232817/satisfaction_state.json, data/_lab/20261207_232830/satisfaction_state.json, data/_lab/20261209_133555/satisfaction_state.json, data/_lab/20261209_133605/satisfaction_state.json, data/_lab/20261209_133624/satisfaction_state.json, data/_lab/20261209_133630/satisfaction_state.json, data/_lab/20261209_134910/satisfaction_state.json, data/_lab/20261209_135355/satisfaction_state.json, data/_lab/20261209_152522/satisfaction_state.json, data/_lab/20261209_152611/satisfaction_state.json, data/_lab/20261209_162632/satisfaction_state.json, data/_lab/20261209_162728/satisfaction_state.json, data/_lab/20261209_162734/satisfaction_state.json, data/_lab/20261211_145217/satisfaction_state.json, data/_lab/20261211_145226/satisfaction_state.json, data/_lab/20261211_145231/satisfaction_state.json, data/_lab/20261211_145235/satisfaction_state.json, data/_lab/20261211_145316/satisfaction_state.json, data/_lab/20261211_145318/satisfaction_state.json, data/_lab/20261211_145322/satisfaction_state.json, data/_lab/20261211_145332/satisfaction_state.json, data/_lab/20261211_145349/satisfaction_state.json, data/_lab/20261211_145355/satisfaction_state.json, data/_lab/20261211_145359/satisfaction_state.json, data/_lab/20261211_145411/satisfaction_state.json, data/_lab/20261211_145415/satisfaction_state.json, data/_lab/20261211_145418/satisfaction_state.json, data/_lab/20261211_165703/satisfaction_state.json, data/_lab/20261211_165852/satisfaction_state.json, data/_lab/20261211_165858/satisfaction_state.json, data/_lab/20261211_170114/satisfaction_state.json, data/_lab/20261211_180557/satisfaction_state.json, data/_lab/20261211_180604/satisfaction_state.json, data/_lab/20261211_180621/satisfaction_state.json, data/_lab/20261211_180634/satisfaction_state.json, data/_lab/20261212_212638/satisfaction_state.json, data/_lab/20261212_212655/satisfaction_state.json, data/_lab/20261212_212800/satisfaction_state.json, data/_lab/20261212_212825/satisfaction_state.json, data/_lab/20261212_212836/satisfaction_state.json, data/_lab/20261212_212844/satisfaction_state.json, data/_lab/20261212_212848/satisfaction_state.json, data/_lab/20261212_212941/satisfaction_state.json, data/_lab/20261212_213056/satisfaction_state.json, data/_lab/20261212_213103/satisfaction_state.json, data/_lab/20261212_213111/satisfaction_state.json, data/_lab/20261212_213115/satisfaction_state.json, data/_lab/20261212_213146_p15848/satisfaction_state.json, data/_lab/20261212_213438/satisfaction_state.json, data/_lab/20261212_213445/satisfaction_state.json, data/_lab/20261212_233249/satisfaction_state.json, data/_lab/20261212_233307/satisfaction_state.json, data/_lab/20261212_234258/satisfaction_state.json, data/_lab/20261213_230652/satisfaction_state.json, data/_lab/20261213_230836/satisfaction_state.json, data/_lab/20261213_231048/satisfaction_state.json, data/_lab/20261215_103833/satisfaction_state.json, data/_lab/20261215_103838/satisfaction_state.json, data/_lab/20261216_180337/satisfaction_state.json, data/_lab/20261216_180420/satisfaction_state.json, data/_lab/20261216_180429/satisfaction_state.json, data/_lab/20261218_124704/satisfaction_state.json, data/_lab/20261218_124717/satisfaction_state.json, data/_lab/20261218_124753/satisfaction_state.json, data/_lab/20261218_230305_p44460/satisfaction_state.json, data/_lab/20261218_230322/satisfaction_state.json, data/_lab/20261218_230348/satisfaction_state.json, data/_lab/20261219_013449/satisfaction_state.json, data/_lab/20261219_013534/satisfaction_state.json, data/_lab/20261223_201950/satisfaction_state.json, data/_lab/20261224_164833/satisfaction_state.json, data/_lab/20261224_165905/satisfaction_state.json, data/_lab/20261224_165908/satisfaction_state.json, data/_lab/20261226_222005_p20684/satisfaction_state.json, data/_lab/20261226_222943/satisfaction_state.json, data/_lab/20261226_223418_p23528/satisfaction_state.json, data/_lab/20261226_225510/satisfaction_state.json, data/_lab/20261226_231841/satisfaction_state.json, data/_lab/20261226_231844/satisfaction_state.json, data/_lab/20261231_133107/satisfaction_state.json, data/_lab/20261231_133115/satisfaction_state.json, data/_lab/20261231_133120/satisfaction_state.json, data/_lab/20261231_133137/satisfaction_state.json, data/_lab/20261231_133150/satisfaction_state.json, data/_lab/20261231_133218/satisfaction_state.json
- [OK] `self_efficacy_log.jsonl` -> data/self_efficacy_log.jsonl (629 lines)

### executive_world_grounding (plans)
**Idea:** 🟢 LIVE ⚠ (2026-09-02, J-0462): D-0068 reopened by the J-0385 defeater (Executive still favored RECALL over concurrently-present PERCEIVE content on a current-state claim), then re-ruled same day — PERCEIVE overrides RECALL on conflict — and built live in nodes/executive_node.py. Not fully closed: D-0068's new defeater still needs a live re-read against a real day of PERCEIVE/RECALL-conflicting Executive prompts. Originated as an explore-only pass on whether Executive's prompt should tier fact vs memory vs inference by source certainty; the founder corrected an early draft that would have piped a world-manifest snapshot directly into Du's prompt as trusted ground truth, violating the tree-falls law, and the corrected proposal added zero new data sources.
**Code files:**
- [OK] `core/epistemic_state.py`
- [OK] `core/memory_edges.py`
- [OK] `core/source_model.py`
- [OK] `nodes/executive_node.py`
- [AMBIGUOUS] `orchestrator.py` -> candidates: core/orchestrator.py, data/_lab/J-5740/code/core/orchestrator.py
- [AMBIGUOUS] `world_manifest.py` -> candidates: core/world_manifest.py, data/_lab/J-5740/code/core/world_manifest.py
**Data/evidence files:**
- [OK] `data/training/executive.jsonl` -> data/training/executive.jsonl (5781 lines)
- [AMBIGUOUS] `room_state.json` -> candidates: data/room_state.json, data/_trash/20261228/labs/20261029_160832/room_state.json, data/_trash/20261228/labs/20261029_160945/room_state.json, data/_trash/20261228/labs/20261029_161202/room_state.json, data/_trash/20261228/labs/20261029_161240/room_state.json, data/_trash/20261228/labs/20261029_161318/room_state.json, data/_trash/20261228/labs/20261029_174014/room_state.json, data/_trash/20261228/labs/20261029_180914/room_state.json, data/_trash/20261227/labs/20261028_130358/room_state.json, data/_trash/20261227/labs/20261028_130506/room_state.json, data/_trash/20261227/labs/20261028_130749/room_state.json, data/_trash/20261227/labs/20261028_130846/room_state.json, data/_trash/20261227/labs/20261028_130926/room_state.json, data/_trash/20261227/labs/20261028_131022/room_state.json, data/_trash/20261227/labs/20261028_173308/room_state.json, data/_trash/20261227/labs/20261028_173644/room_state.json, data/_trash/20261227/labs/20261028_173740/room_state.json, data/_trash/20261227/labs/20261028_173818/room_state.json, data/_trash/20261227/boot_backups/state_20261211_213028/room_state.json, data/_trash/20261227/boot_backups/state_20261213_115817/room_state.json, data/_state_ring/20261217_234050/room_state.json, data/_state_ring/20261218_235156/room_state.json, data/_state_ring/20261219_235955/room_state.json, data/_state_ring/20261220_235156/room_state.json, data/_state_ring/20261221_234123/room_state.json, data/_state_ring/20261222_234542/room_state.json, data/_state_ring/20261223_234951/room_state.json, data/_state_ring/20261224_235508/room_state.json, data/_state_ring/20261225_234309/room_state.json, data/_state_ring/20261226_234738/room_state.json, data/_state_ring/20261227_235338/room_state.json, data/_state_ring/20261228_235959/room_state.json, data/_state_ring/20261229_194411/room_state.json, data/_state_ring/20261229_204422/room_state.json, data/_state_ring/20261229_214432/room_state.json, data/_state_ring/20261229_224443/room_state.json, data/_state_ring/20261229_234454/room_state.json, data/_state_ring/20261230_004505/room_state.json, data/_state_ring/20261230_014517/room_state.json, data/_state_ring/20261230_024527/room_state.json, data/_state_ring/20261230_034538/room_state.json, data/_state_ring/20261230_044548/room_state.json, data/_state_ring/20261230_054559/room_state.json, data/_state_ring/20261230_064608/room_state.json, data/_state_ring/20261230_074618/room_state.json, data/_state_ring/20261230_084628/room_state.json, data/_state_ring/20261230_094639/room_state.json, data/_state_ring/20261230_104650/room_state.json, data/_state_ring/20261230_114713/room_state.json, data/_state_ring/20261230_124725/room_state.json, data/_state_ring/20261230_134737/room_state.json, data/_state_ring/20261230_144748/room_state.json, data/_state_ring/20261230_154759/room_state.json, data/_state_ring/20261230_164810/room_state.json, data/_state_ring/20261230_174820/room_state.json, data/_state_ring/20261230_184834/room_state.json, data/_state_ring/20261230_194845/room_state.json, data/_state_ring/20261230_204856/room_state.json, data/_state_ring/20261230_214910/room_state.json, data/_state_ring/20261230_224925/room_state.json, data/_state_ring/20261230_234944/room_state.json, data/_state_ring/20261231_005008/room_state.json, data/_state_ring/20261231_015028/room_state.json, data/_state_ring/20261231_025053/room_state.json, data/_state_ring/20261231_035113/room_state.json, data/_state_ring/20261231_045138/room_state.json, data/_state_ring/20261231_055200/room_state.json, data/_state_ring/20261231_065227/room_state.json, data/_state_ring/20261231_075310/room_state.json, data/_state_ring/20261231_085328/room_state.json, data/_state_ring/20261231_095357/room_state.json, data/_state_ring/20261231_105425/room_state.json, data/_state_ring/20261231_115508/room_state.json, data/_state_ring/20261231_125521/room_state.json, data/_state_ring/20261231_135535/room_state.json, data/_state_ring/20261231_141540/room_state.json, data/_state_ring/20261231_143544/room_state.json, data/_state_ring/20261231_145550/room_state.json, data/_state_ring/20261231_151554/room_state.json, data/_state_ring/20261231_153558/room_state.json, data/_state_ring/20261231_155602/room_state.json, data/_state_ring/20261231_161629/room_state.json, data/_state_ring/20261231_163633/room_state.json, data/_state_ring/20261231_170057/room_state.json, data/_state_ring/20261231_172104/room_state.json, data/_state_ring/20261231_174107/room_state.json, data/_state_ring/20261231_180111/room_state.json, data/_state_ring/20261231_182115/room_state.json, data/_state_ring/20261231_184120/room_state.json, data/_state_ring/20261231_190124/room_state.json, data/_state_ring/20261231_192132/room_state.json, data/_state_ring/20261231_194135/room_state.json, data/_state_ring/20261231_200141/room_state.json, data/_lab/20261105_151615/room_state.json, data/_lab/20261105_151654/room_state.json, data/_lab/20261105_151942/room_state.json, data/_lab/20261114_012536/room_state.json, data/_lab/20261115_052850/room_state.json, data/_lab/20261115_052901/room_state.json, data/_lab/20261115_053933/room_state.json, data/_lab/20261115_054038/room_state.json, data/_lab/20261115_054920/room_state.json, data/_lab/20261118_164521/room_state.json, data/_lab/20261118_164648/room_state.json, data/_lab/20261118_165309/room_state.json, data/_lab/20261118_170054/room_state.json, data/_lab/20261124_155548/room_state.json, data/_lab/20261124_155548_p27228/room_state.json, data/_lab/20261124_155553/room_state.json, data/_lab/20261124_155553_p27812/room_state.json, data/_lab/20261124_180710/room_state.json, data/_lab/20261124_180716/room_state.json, data/_lab/20261124_181002/room_state.json, data/_lab/20261218_172207/room_state.json, data/_lab/20261218_172252/room_state.json, data/_lab/20261218_172903/room_state.json, data/_lab/20261218_172951/room_state.json, data/_lab/20261218_173043/room_state.json, data/_lab/20261218_173128/room_state.json, data/_lab/20261218_173215/room_state.json, data/_lab/20261218_173300/room_state.json, data/_lab/20261218_173348/room_state.json, data/_lab/20261226_221851/room_state.json, data/_lab/20261226_221922/room_state.json, data/_lab/20261226_222857/room_state.json, data/_lab/20261226_223328/room_state.json, data/_lab/20261226_223913/room_state.json, data/_lab/20261226_225318/room_state.json, data/_lab/20261226_225402/room_state.json, data/_lab/20261231_171730/room_state.json, data/_lab/20261231_171909/room_state.json, data/_lab/20261231_172136/room_state.json, data/_lab/20261231_172238/room_state.json, data/_lab/20261231_172517/room_state.json, data/_lab/20261231_172650/room_state.json, data/_lab/20261231_173116/room_state.json, data/_lab/20261231_173303/room_state.json, data/_lab/J-6019_backup/room_state.json, data/_crash_recovery_20261120/post_crash_live/room_state.json, data/_crash_recovery_20261120/restore_set/room_state.json, data/_crash_recovery_20261120/shadow4/room_state.json, data/_crash_recovery_20261120/shadow5/room_state.json, data/_crash_recovery_20261120/shadow6/room_state.json

### guidance_learning (plans)
**Idea:** ⚪ PARTIAL — episodic route LIVE (D-0134 2026-09-03: canonical [Travis said to me] fragments, cold-exempt, own route, backfilled to 2026-05-30, restart-gated) / semantic path PARTIAL: capture+integrate+read-back LIVE, behaviour judge SHADOW with 88 rows (unprompted 41.5%), contradiction scan off
**Code files:**
- [OK] `core/associative_recall.py`
- [OK] `core/grounded_learning.py`
- [OK] `core/guidance_behavior_judge.py`
- [OK] `core/guidance_learning.py`
- [OK] `core/social_model.py`
- [OK] `core/source_model.py`
- [AMBIGUOUS] `inner_monologue_node.py` -> candidates: nodes/inner_monologue_node.py, data/_lab/J-5740/code/nodes/inner_monologue_node.py
- [OK] `nodes/executive_node.py`
- [AMBIGUOUS] `smoke_test.py` -> candidates: scripts/smoke_test.py, data/_lab/J-5740/code/scripts/smoke_test.py
**Data/evidence files:**
- [OK] `data/founder_recall_log.jsonl` -> data/founder_recall_log.jsonl (4902 lines)
- [OK] `data/guidance_beliefs.json` -> data/guidance_beliefs.json (330226B)
- [OK] `data/guidance_shadow_log.jsonl` -> data/guidance_shadow_log.jsonl (433 lines)
- [OK] `guidance_contradictions_shadow.jsonl` -> data/guidance_contradictions_shadow.jsonl (9 lines)
- [OK] `guidance_injection_log.jsonl` -> data/guidance_injection_log.jsonl (4034 lines)
- [OK] `guidance_integration_log.jsonl` -> data/guidance_integration_log.jsonl (70 lines)

### item_and_population_factories (plans)
**Idea:** ⚪ PARTIAL — founder deepening (2026-08-16) of the factory model: distinguishes ITEM-grain factories (one tuple per individual, already fully embodied by world_substrate.py's per-object observation streams) from POPULATION-grain factories (one factory per species/kind producing a rate, not individuals, e.g. a flock of sparrows). Of the three graduation triggers (kept, given, repeatedly returned to), being kept and being GIVEN (built 2026-08-29, D-0067/J-0342) are now real code; repeated-return promotion is not yet wired.
**Code files:**
- [OK] `core/life.py`
- [AMBIGUOUS] `life_birds.py` -> candidates: core/life_birds.py, data/_lab/J-5740/code/core/life_birds.py
- [OK] `nodes/inner_monologue_node.py`
- [AMBIGUOUS] `world_substrate.py` -> candidates: core/world_substrate.py, data/_lab/J-5740/code/core/world_substrate.py
**Data/evidence files:**
- [OK] `data/life_state.json` -> data/life_state.json (71740B)

### journal_consolidation_pyramid (plans)
**Idea:** Corrected 2026-08-23: P1 (week roll-up) is BUILT and LIVE, not 'NEW, not yet built' as the plan/memory previously said — core/journal_rollup.py wired into inner_monologue_node.py lines 443-454, real output in WEEK_2026-W27/W32/W33.md with populated memory_links. P2 (moon) and P3 (solstice) genuinely unbuilt. P4 (retire chapters.py) hasn't happened — chapters.py unmodified since 06-22. Open founder decision before P2: soft vs Emissary-graded hard grounding enforcement.
**Code files:**
- [AMBIGUOUS] `chapters.py` -> candidates: core/chapters.py, data/_lab/J-5740/code/core/chapters.py
- [OK] `core/journal.py`
- [OK] `core/journal_grounding_shadow.py`
- [OK] `core/journal_rollup.py`
- [AMBIGUOUS] `heavens.py` -> candidates: core/heavens.py, data/_lab/J-5740/code/core/heavens.py
**Data/evidence files:**
- [OK] `data/Journal/.day_recap_state.json` -> data/Journal/.day_recap_state.json (30B)
- [OK] `data/journal_grounding_shadow.jsonl` -> data/journal_grounding_shadow.jsonl (45 lines)

### lane2_curiosity (plans)
**Idea:** Lane 2 Curiosity staged plan — SHADOW BUILT 2026-09-26 (J-1374, D-0282 ruled (a)); wonder field code-complete + unit-verified (F-1974), real 7-day read restart-gated (J-1409, not-before 2026-10-03)
**Code files:**
- [OK] `core/frontier.py`
- [OK] `core/lane2.py`
- [OK] `core/lane2_break_habituation.py`
**Data/evidence files:**
- [OK] `data/frontier.json` -> data/frontier.json (7520318B)
- [OK] `data/lane2_would_ask.jsonl` -> data/lane2_would_ask.jsonl (5127 lines)

### lane2_the_witness (plans)
**Idea:** Nascence — Lane 2 'the Witness', a third standing voice (grounded/literal, no metaphor) separate from Lane 1 (the Master) and the Emissary. Phase 0 shadow on command-r7b stopgap seat; D-0058 REOPENED 09-05 (echo disease confirmed) and its deepseek/:11444 alternative verified READY 09-07 — open founder /decide-review.
**Code files:**
- [OK] `core/climate_engine.py`
- [OK] `core/coupling_rides.py`
- [OK] `core/experienced_tuple.py`
- [OK] `core/homeostasis.py`
- [OK] `core/internal_cycle_habituation.py`
- [OK] `core/judge_panel.py`
- [OK] `core/lane2.py`
- [OK] `core/light.py`
- [OK] `core/mood.py`
- [OK] `core/night.py`
- [OK] `core/opponent_process.py`
- [OK] `core/orchestrator.py`
- [OK] `core/prediction_error.py`
- [OK] `core/smell.py`
- [OK] `core/somatic.py`
- [OK] `core/soundscape.py`
- [OK] `core/spatial.py`
- [OK] `core/stream_topic_habituation.py`
- [OK] `core/telemetry.py`
- [OK] `core/transport_manager.py`
- [MISSING (proposed)] `core/witness_loop.py`
- [OK] `core/world_model.py`
- [AMBIGUOUS] `epistemic_state.py` -> candidates: core/epistemic_state.py, data/_lab/J-5740/code/core/epistemic_state.py
- [AMBIGUOUS] `inner_monologue_node.py` -> candidates: nodes/inner_monologue_node.py, data/_lab/J-5740/code/nodes/inner_monologue_node.py
- [AMBIGUOUS] `left_lane.py` -> candidates: core/left_lane.py, data/_lab/J-5740/code/core/left_lane.py
- [MISSING (proposed)] `nodes/witness_node.py`
- [AMBIGUOUS] `object_graph.py` -> candidates: core/object_graph.py, data/_lab/J-5740/code/core/object_graph.py
- [OK] `scripts/lane2_prechecks.py`
- [AMBIGUOUS] `subconscious_node.py` -> candidates: nodes/subconscious_node.py, data/_lab/J-5740/code/nodes/subconscious_node.py
- [AMBIGUOUS] `world_objects.py` -> candidates: core/world_objects.py, data/_lab/J-5740/code/core/world_objects.py
- [AMBIGUOUS] `world_substrate.py` -> candidates: core/world_substrate.py, data/_lab/J-5740/code/core/world_substrate.py
**Data/evidence files:**
- [OK] `data/lane2_shadow.jsonl` -> data/lane2_shadow.jsonl (57587 lines)
- [OK] `data/lane2_would_ride.jsonl` -> data/lane2_would_ride.jsonl (256 lines)
- [OK] `hardware_load.jsonl` -> data/hardware_load.jsonl (721 lines)
- [AMBIGUOUS] `spatial_shadow.jsonl` -> candidates: data/spatial_shadow.jsonl, data/_trash/20261230/labs/20261031_113937/spatial_shadow.jsonl, data/_trash/20261230/labs/20261031_113938/spatial_shadow.jsonl, data/_trash/20261228/labs/20261029_160906/spatial_shadow.jsonl, data/_trash/20261228/labs/20261029_160908/spatial_shadow.jsonl, data/_trash/20261228/labs/20261029_174012/spatial_shadow.jsonl, data/_trash/20261228/labs/20261029_180911/spatial_shadow.jsonl, data/_trash/20261228/labs/20261029_180912/spatial_shadow.jsonl, data/_trash/20261227/labs/20261028_123654/spatial_shadow.jsonl, data/_trash/20261227/labs/20261028_123712/spatial_shadow.jsonl, data/_trash/20261227/labs/20261028_123717/spatial_shadow.jsonl, data/_trash/20261227/labs/20261028_123732/spatial_shadow.jsonl, data/_lab/20261105_151433/spatial_shadow.jsonl, data/_lab/20261105_151435/spatial_shadow.jsonl, data/_lab/20261105_151447/spatial_shadow.jsonl, data/_lab/20261105_151939/spatial_shadow.jsonl, data/_lab/20261105_151940/spatial_shadow.jsonl, data/_lab/20261106_105816/spatial_shadow.jsonl, data/_lab/20261106_105829/spatial_shadow.jsonl, data/_lab/20261114_190759/spatial_shadow.jsonl, data/_lab/20261114_190805/spatial_shadow.jsonl, data/_lab/20261114_190811/spatial_shadow.jsonl, data/_lab/20261115_054148/spatial_shadow.jsonl, data/_lab/20261115_054156/spatial_shadow.jsonl, data/_lab/20261115_054222/spatial_shadow.jsonl, data/_lab/20261117_212757/spatial_shadow.jsonl, data/_lab/20261118_162440/spatial_shadow.jsonl, data/_lab/20261118_162612/spatial_shadow.jsonl, data/_lab/20261118_164824/spatial_shadow.jsonl, data/_lab/20261118_164827/spatial_shadow.jsonl, data/_lab/20261118_164834/spatial_shadow.jsonl, data/_lab/20261118_165401/spatial_shadow.jsonl, data/_lab/20261118_165837/spatial_shadow.jsonl, data/_lab/20261118_170123/spatial_shadow.jsonl, data/_lab/20261124_155805/spatial_shadow.jsonl, data/_lab/20261124_155805_p30704/spatial_shadow.jsonl, data/_lab/20261124_155810/spatial_shadow.jsonl, data/_lab/20261124_155810_p34336/spatial_shadow.jsonl, data/_lab/20261124_155811/spatial_shadow.jsonl, data/_lab/20261124_155811_p41756/spatial_shadow.jsonl, data/_lab/20261124_180812/spatial_shadow.jsonl, data/_lab/20261124_180814/spatial_shadow.jsonl, data/_lab/20261124_180818/spatial_shadow.jsonl, data/_lab/20261124_181018/spatial_shadow.jsonl, data/_lab/20261216_184147/spatial_shadow.jsonl, data/_lab/20261216_184151/spatial_shadow.jsonl, data/_lab/20261216_184238/spatial_shadow.jsonl, data/_lab/20261216_184243/spatial_shadow.jsonl
- [MISSING] `witness_shadow.jsonl`
- [AMBIGUOUS] `world_objects.json` -> candidates: data/world_objects.json, data/_trash/20261228/labs/20261029_160832/world_objects.json, data/_trash/20261228/labs/20261029_160945/world_objects.json, data/_trash/20261228/labs/20261029_161202/world_objects.json, data/_trash/20261228/labs/20261029_161240/world_objects.json, data/_trash/20261228/labs/20261029_161318/world_objects.json, data/_trash/20261228/labs/20261029_174014/world_objects.json, data/_trash/20261228/labs/20261029_180914/world_objects.json, data/_trash/20261227/labs/20261028_130358/world_objects.json, data/_trash/20261227/labs/20261028_130506/world_objects.json, data/_trash/20261227/labs/20261028_130749/world_objects.json, data/_trash/20261227/labs/20261028_130846/world_objects.json, data/_trash/20261227/labs/20261028_130926/world_objects.json, data/_trash/20261227/labs/20261028_131022/world_objects.json, data/_trash/20261227/labs/20261028_173308/world_objects.json, data/_trash/20261227/labs/20261028_173644/world_objects.json, data/_trash/20261227/labs/20261028_173740/world_objects.json, data/_trash/20261227/labs/20261028_173818/world_objects.json, data/_state_ring/20261217_234050/world_objects.json, data/_state_ring/20261218_235156/world_objects.json, data/_state_ring/20261219_235955/world_objects.json, data/_state_ring/20261220_235156/world_objects.json, data/_state_ring/20261221_234123/world_objects.json, data/_state_ring/20261222_234542/world_objects.json, data/_state_ring/20261223_234951/world_objects.json, data/_state_ring/20261224_235508/world_objects.json, data/_state_ring/20261225_234309/world_objects.json, data/_state_ring/20261226_234738/world_objects.json, data/_state_ring/20261227_235338/world_objects.json, data/_state_ring/20261228_235959/world_objects.json, data/_state_ring/20261229_194411/world_objects.json, data/_state_ring/20261229_204422/world_objects.json, data/_state_ring/20261229_214432/world_objects.json, data/_state_ring/20261229_224443/world_objects.json, data/_state_ring/20261229_234454/world_objects.json, data/_state_ring/20261230_004505/world_objects.json, data/_state_ring/20261230_014517/world_objects.json, data/_state_ring/20261230_024527/world_objects.json, data/_state_ring/20261230_034538/world_objects.json, data/_state_ring/20261230_044548/world_objects.json, data/_state_ring/20261230_054559/world_objects.json, data/_state_ring/20261230_064608/world_objects.json, data/_state_ring/20261230_074618/world_objects.json, data/_state_ring/20261230_084628/world_objects.json, data/_state_ring/20261230_094639/world_objects.json, data/_state_ring/20261230_104650/world_objects.json, data/_state_ring/20261230_114713/world_objects.json, data/_state_ring/20261230_124725/world_objects.json, data/_state_ring/20261230_134737/world_objects.json, data/_state_ring/20261230_144748/world_objects.json, data/_state_ring/20261230_154759/world_objects.json, data/_state_ring/20261230_164810/world_objects.json, data/_state_ring/20261230_174820/world_objects.json, data/_state_ring/20261230_184834/world_objects.json, data/_state_ring/20261230_194845/world_objects.json, data/_state_ring/20261230_204856/world_objects.json, data/_state_ring/20261230_214910/world_objects.json, data/_state_ring/20261230_224925/world_objects.json, data/_state_ring/20261230_234944/world_objects.json, data/_state_ring/20261231_005008/world_objects.json, data/_state_ring/20261231_015028/world_objects.json, data/_state_ring/20261231_025053/world_objects.json, data/_state_ring/20261231_035113/world_objects.json, data/_state_ring/20261231_045138/world_objects.json, data/_state_ring/20261231_055200/world_objects.json, data/_state_ring/20261231_065227/world_objects.json, data/_state_ring/20261231_075310/world_objects.json, data/_state_ring/20261231_085328/world_objects.json, data/_state_ring/20261231_095357/world_objects.json, data/_state_ring/20261231_105425/world_objects.json, data/_state_ring/20261231_115508/world_objects.json, data/_state_ring/20261231_125521/world_objects.json, data/_state_ring/20261231_135535/world_objects.json, data/_state_ring/20261231_141540/world_objects.json, data/_state_ring/20261231_143544/world_objects.json, data/_state_ring/20261231_145550/world_objects.json, data/_state_ring/20261231_151554/world_objects.json, data/_state_ring/20261231_153558/world_objects.json, data/_state_ring/20261231_155602/world_objects.json, data/_state_ring/20261231_161629/world_objects.json, data/_state_ring/20261231_163633/world_objects.json, data/_state_ring/20261231_170057/world_objects.json, data/_state_ring/20261231_172104/world_objects.json, data/_state_ring/20261231_174107/world_objects.json, data/_state_ring/20261231_180111/world_objects.json, data/_state_ring/20261231_182115/world_objects.json, data/_state_ring/20261231_184120/world_objects.json, data/_state_ring/20261231_190124/world_objects.json, data/_state_ring/20261231_192132/world_objects.json, data/_state_ring/20261231_194135/world_objects.json, data/_state_ring/20261231_200141/world_objects.json, data/_lab/20261105_151615/world_objects.json, data/_lab/20261105_151654/world_objects.json, data/_lab/20261105_151942/world_objects.json, data/_lab/20261114_012536/world_objects.json, data/_lab/20261115_053933/world_objects.json, data/_lab/20261115_054038/world_objects.json, data/_lab/20261115_054920/world_objects.json, data/_lab/20261115_203950/world_objects.json, data/_lab/20261117_165327/world_objects.json, data/_lab/20261117_183542/world_objects.json, data/_lab/20261118_164648/world_objects.json, data/_lab/20261118_165309/world_objects.json, data/_lab/20261118_170054/world_objects.json, data/_lab/20261121_115328/world_objects.json, data/_lab/20261121_155437/world_objects.json, data/_lab/20261124_154936/world_objects.json, data/_lab/20261124_154936_p32016/world_objects.json, data/_lab/20261124_155548/world_objects.json, data/_lab/20261124_155548_p27228/world_objects.json, data/_lab/20261124_155553/world_objects.json, data/_lab/20261124_155553_p27812/world_objects.json, data/_lab/20261124_180411/world_objects.json, data/_lab/20261124_180710/world_objects.json, data/_lab/20261124_180716/world_objects.json, data/_lab/20261124_180900/world_objects.json, data/_lab/20261124_181002/world_objects.json, data/_lab/20261218_172207/world_objects.json, data/_lab/20261218_172252/world_objects.json, data/_lab/20261218_172903/world_objects.json, data/_lab/20261218_172951/world_objects.json, data/_lab/20261218_173043/world_objects.json, data/_lab/20261218_173128/world_objects.json, data/_lab/20261218_173215/world_objects.json, data/_lab/20261218_173300/world_objects.json, data/_lab/20261218_173348/world_objects.json, data/_lab/20261226_221706/world_objects.json, data/_lab/20261226_221851/world_objects.json, data/_lab/20261226_221922/world_objects.json, data/_lab/20261226_222644/world_objects.json, data/_lab/20261226_222857/world_objects.json, data/_lab/20261226_223328/world_objects.json, data/_lab/20261226_223459/world_objects.json, data/_lab/20261226_223913/world_objects.json, data/_lab/20261226_225005/world_objects.json, data/_lab/20261226_225318/world_objects.json, data/_lab/20261226_225402/world_objects.json, data/_lab/20261231_171730/world_objects.json, data/_lab/20261231_171909/world_objects.json, data/_lab/20261231_172136/world_objects.json, data/_lab/20261231_172238/world_objects.json, data/_lab/20261231_172517/world_objects.json, data/_lab/20261231_172650/world_objects.json, data/_lab/20261231_173116/world_objects.json, data/_lab/20261231_173303/world_objects.json

### literal_will (plans)
**Idea:** 🟡 PHASE 0 APPROVED — Deed-or-musing gate at the will->hand boundary — distinguishes when Du means an action literally vs. metaphorically/philosophically, replacing self-graded act declarations and 17 deaf phrase-latches; Phase 0 approved and built 2026-08-21, shadow stage.
**Code files:**
- [OK] `core/affordances.py`
- [OK] `core/deliberation.py`
- [OK] `core/left_lane.py`
- [OK] `core/literal_will.py`
- [AMBIGUOUS] `dispatch.py` -> candidates: core/dispatch.py, data/_lab/J-5740/code/core/dispatch.py
- [OK] `scripts/literal_will_retro.py`
- [AMBIGUOUS] `sensorium.py` -> candidates: core/sensorium.py, data/_lab/J-5740/code/core/sensorium.py
**Data/evidence files:**
- [OK] `data/lab/literal_will/corpus.jsonl` -> data/lab/literal_will/corpus.jsonl (48 lines)
- [OK] `data/literal_will_shadow.jsonl` -> data/literal_will_shadow.jsonl (420177 lines)

### living_world_upgrade (plans)
**Idea:** 🟢 LIVE since the 2026-09-09 flip (D-0166) — founder-scoped 2026-09-02 plan for every creature in Du's world to have a proper life (active hours, lifespan, how often seen, light, sound); parent of the garden chapter; L1-L4 all built and restart-gated, jobs J-0509..J-0513 done, a long defect-fix tail mostly closed.
**Code files:**
- [OK] `core/cat.py`
- [OK] `core/life.py`
- [AMBIGUOUS] `fieldcraft.py` -> candidates: core/fieldcraft.py, data/_lab/J-5740/code/core/fieldcraft.py
- [AMBIGUOUS] `garden_life.py` -> candidates: core/garden_life.py, data/_lab/J-5740/code/core/garden_life.py
- [OK] `hud/server.py`
- [AMBIGUOUS] `sensorium.py` -> candidates: core/sensorium.py, data/_lab/J-5740/code/core/sensorium.py
- [AMBIGUOUS] `shore_life.py` -> candidates: core/shore_life.py, data/_lab/J-5740/code/core/shore_life.py
- [AMBIGUOUS] `wood_life.py` -> candidates: core/wood_life.py, data/_lab/J-5740/code/core/wood_life.py

### memory_knowledge (plans)
**Idea:** As of 2026-08-23: Improvement 1 Stage A live+working, Stage B built but held OFF since 07-05 with a 161-row shadow log now sitting unreviewed against its own re-enable gate; Improvements 2-5 have zero code, and Improvement 2 looks superseded by memory_multiway_linking.md's M2.
**Code files:**
- [OK] `core/associative_recall.py`
- [OK] `core/epistemic_state.py`
- [OK] `core/memory/store.py`
- [OK] `core/memory_levels.py`
- [OK] `core/orchestrator.py`
- [AMBIGUOUS] `dream_node.py` -> candidates: nodes/dream_node.py, data/_lab/J-5740/code/nodes/dream_node.py
- [AMBIGUOUS] `essay_lesson.py` -> candidates: core/essay_lesson.py, data/_lab/J-5740/code/core/essay_lesson.py
- [AMBIGUOUS] `euclidean_recall.py` -> candidates: core/euclidean_recall.py, data/_lab/J-5740/code/core/euclidean_recall.py
- [AMBIGUOUS] `inner_monologue_node.py` -> candidates: nodes/inner_monologue_node.py, data/_lab/J-5740/code/nodes/inner_monologue_node.py
- [AMBIGUOUS] `schema.py` -> candidates: core/schema.py, scripts/dux1/schema.py, data/_lab/J-5740/code/core/schema.py, data/_lab/J-5740/code/scripts/dux1/schema.py
- [OK] `scripts/euclidean_recall_test.py`
**Data/evidence files:**
- [OK] `associative_recall_shadow.jsonl` -> data/associative_recall_shadow.jsonl (4985 lines)
- [AMBIGUOUS] `co_recall_ledger.jsonl` -> candidates: data/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_084605/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_084719/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_084808/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_084856/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085018/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085102/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085212/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085300/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085351/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085443/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085534/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085626/co_recall_ledger.jsonl, data/_trash/20261227/boot_backups/state_20261211_213028/co_recall_ledger.jsonl, data/_trash/20261227/boot_backups/state_20261213_115817/co_recall_ledger.jsonl, data/_state_ring/20261217_234050/co_recall_ledger.jsonl, data/_state_ring/20261218_235156/co_recall_ledger.jsonl, data/_state_ring/20261219_235955/co_recall_ledger.jsonl, data/_state_ring/20261220_235156/co_recall_ledger.jsonl, data/_state_ring/20261221_234123/co_recall_ledger.jsonl, data/_state_ring/20261222_234542/co_recall_ledger.jsonl, data/_state_ring/20261223_234951/co_recall_ledger.jsonl, data/_state_ring/20261224_235508/co_recall_ledger.jsonl, data/_state_ring/20261225_234309/co_recall_ledger.jsonl, data/_state_ring/20261226_234738/co_recall_ledger.jsonl, data/_state_ring/20261227_235338/co_recall_ledger.jsonl, data/_state_ring/20261228_235959/co_recall_ledger.jsonl, data/_state_ring/20261229_194411/co_recall_ledger.jsonl, data/_state_ring/20261229_204422/co_recall_ledger.jsonl, data/_state_ring/20261229_214432/co_recall_ledger.jsonl, data/_state_ring/20261229_224443/co_recall_ledger.jsonl, data/_state_ring/20261229_234454/co_recall_ledger.jsonl, data/_state_ring/20261230_004505/co_recall_ledger.jsonl, data/_state_ring/20261230_014517/co_recall_ledger.jsonl, data/_state_ring/20261230_024527/co_recall_ledger.jsonl, data/_state_ring/20261230_034538/co_recall_ledger.jsonl, data/_state_ring/20261230_044548/co_recall_ledger.jsonl, data/_state_ring/20261230_054559/co_recall_ledger.jsonl, data/_state_ring/20261230_064608/co_recall_ledger.jsonl, data/_state_ring/20261230_074618/co_recall_ledger.jsonl, data/_state_ring/20261230_084628/co_recall_ledger.jsonl, data/_state_ring/20261230_094639/co_recall_ledger.jsonl, data/_state_ring/20261230_104650/co_recall_ledger.jsonl, data/_state_ring/20261230_114713/co_recall_ledger.jsonl, data/_state_ring/20261230_124725/co_recall_ledger.jsonl, data/_state_ring/20261230_134737/co_recall_ledger.jsonl, data/_state_ring/20261230_144748/co_recall_ledger.jsonl, data/_state_ring/20261230_154759/co_recall_ledger.jsonl, data/_state_ring/20261230_164810/co_recall_ledger.jsonl, data/_state_ring/20261230_174820/co_recall_ledger.jsonl, data/_state_ring/20261230_184834/co_recall_ledger.jsonl, data/_state_ring/20261230_194845/co_recall_ledger.jsonl, data/_state_ring/20261230_204856/co_recall_ledger.jsonl, data/_state_ring/20261230_214910/co_recall_ledger.jsonl, data/_state_ring/20261230_224925/co_recall_ledger.jsonl, data/_state_ring/20261230_234944/co_recall_ledger.jsonl, data/_state_ring/20261231_005008/co_recall_ledger.jsonl, data/_state_ring/20261231_015028/co_recall_ledger.jsonl, data/_state_ring/20261231_025053/co_recall_ledger.jsonl, data/_state_ring/20261231_035113/co_recall_ledger.jsonl, data/_state_ring/20261231_045138/co_recall_ledger.jsonl, data/_state_ring/20261231_055200/co_recall_ledger.jsonl, data/_state_ring/20261231_065227/co_recall_ledger.jsonl, data/_state_ring/20261231_075310/co_recall_ledger.jsonl, data/_state_ring/20261231_085328/co_recall_ledger.jsonl, data/_state_ring/20261231_095357/co_recall_ledger.jsonl, data/_state_ring/20261231_105425/co_recall_ledger.jsonl, data/_state_ring/20261231_115508/co_recall_ledger.jsonl, data/_state_ring/20261231_125521/co_recall_ledger.jsonl, data/_state_ring/20261231_135535/co_recall_ledger.jsonl, data/_state_ring/20261231_141540/co_recall_ledger.jsonl, data/_state_ring/20261231_143544/co_recall_ledger.jsonl, data/_state_ring/20261231_145550/co_recall_ledger.jsonl, data/_state_ring/20261231_151554/co_recall_ledger.jsonl, data/_state_ring/20261231_153558/co_recall_ledger.jsonl, data/_state_ring/20261231_155602/co_recall_ledger.jsonl, data/_state_ring/20261231_161629/co_recall_ledger.jsonl, data/_state_ring/20261231_163633/co_recall_ledger.jsonl, data/_state_ring/20261231_170057/co_recall_ledger.jsonl, data/_state_ring/20261231_172104/co_recall_ledger.jsonl, data/_state_ring/20261231_174107/co_recall_ledger.jsonl, data/_state_ring/20261231_180111/co_recall_ledger.jsonl, data/_state_ring/20261231_182115/co_recall_ledger.jsonl, data/_state_ring/20261231_184120/co_recall_ledger.jsonl, data/_state_ring/20261231_190124/co_recall_ledger.jsonl, data/_state_ring/20261231_192132/co_recall_ledger.jsonl, data/_state_ring/20261231_194135/co_recall_ledger.jsonl, data/_state_ring/20261231_200141/co_recall_ledger.jsonl
- [OK] `data/epistemic_stageb_shadow.jsonl` -> data/epistemic_stageb_shadow.jsonl (391 lines)
- [MISSING] `memory_levels_evolution_shadow.jsonl`
- [OK] `provenance_log.jsonl` -> data/provenance_log.jsonl (4234 lines)
- [OK] `provenance_preassess.jsonl` -> data/provenance_preassess.jsonl (3634 lines)
- [MISSING] `supersession_shadow.jsonl`

### memory_levels_plan (plans)
**Idea:** Nascence - docs/plans/memory_levels_plan.md (moved from docs/memory_levels_plan.md, uncommitted as of 11-21): status pointer for the Memory Levels plan. P0 built 2026-06-17, P1 (link+gate+deep_recall) built and validated 2026-08-10, P2 (kind/grounding axes) in progress since 2026-08-29. Plan doc is 280 KB, over the 40 KB cap.
**Code files:**
- [AMBIGUOUS] `chapters.py` -> candidates: core/chapters.py, data/_lab/J-5740/code/core/chapters.py
- [OK] `core/memory/store.py`
- [OK] `core/memory_dynamics.py`
- [OK] `core/memory_levels.py`
- [OK] `core/night.py`
- [OK] `core/night_dormant.py`
- [OK] `core/orchestrator.py`
- [OK] `core/refinery.py`
- [MISSING] `dynamics.py`
- [AMBIGUOUS] `grounded_learning.py` -> candidates: core/grounded_learning.py, data/_lab/J-5740/code/core/grounded_learning.py
- [AMBIGUOUS] `left_lane.py` -> candidates: core/left_lane.py, data/_lab/J-5740/code/core/left_lane.py
**Data/evidence files:**
- [OK] `data/memory_levels_shadow.jsonl` -> data/memory_levels_shadow.jsonl (4785 lines)

### memory_multiway_linking (plans)
**Idea:** 🟢 LIVE — 2026-08-15 deep dive answering the founder's ask that memories connect more than one way, not just by cosine similarity or era group — a typed relational edge table (memory_edges) distinct from similarity spaces; M0 and M1 built+live 2026-08-15 (M1 expanded 1→9 callers 08-19); M2 (trail-engine upgrade) is now genuinely live too as of 2026-09-26 (co_recalled_developing writes live D-0215/J-1348, recall_trail_edge_aware live for mode=relational D-0287/J-1415, both restart-gated); M3 (retro re-indexing) not started.
**Code files:**
- [AMBIGUOUS] `associative_recall.py` -> candidates: core/associative_recall.py, data/_lab/J-5740/code/core/associative_recall.py
- [OK] `core/memory_edges.py`
- [AMBIGUOUS] `moment.py` -> candidates: core/moment.py, data/_lab/J-5740/code/core/moment.py
- [AMBIGUOUS] `study_note.py` -> candidates: core/study_note.py, data/_lab/J-5740/code/core/study_note.py
**Data/evidence files:**
- [AMBIGUOUS] `co_recall_ledger.jsonl` -> candidates: data/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_084605/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_084719/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_084808/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_084856/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085018/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085102/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085212/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085300/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085351/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085443/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085534/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085626/co_recall_ledger.jsonl, data/_trash/20261227/boot_backups/state_20261211_213028/co_recall_ledger.jsonl, data/_trash/20261227/boot_backups/state_20261213_115817/co_recall_ledger.jsonl, data/_state_ring/20261217_234050/co_recall_ledger.jsonl, data/_state_ring/20261218_235156/co_recall_ledger.jsonl, data/_state_ring/20261219_235955/co_recall_ledger.jsonl, data/_state_ring/20261220_235156/co_recall_ledger.jsonl, data/_state_ring/20261221_234123/co_recall_ledger.jsonl, data/_state_ring/20261222_234542/co_recall_ledger.jsonl, data/_state_ring/20261223_234951/co_recall_ledger.jsonl, data/_state_ring/20261224_235508/co_recall_ledger.jsonl, data/_state_ring/20261225_234309/co_recall_ledger.jsonl, data/_state_ring/20261226_234738/co_recall_ledger.jsonl, data/_state_ring/20261227_235338/co_recall_ledger.jsonl, data/_state_ring/20261228_235959/co_recall_ledger.jsonl, data/_state_ring/20261229_194411/co_recall_ledger.jsonl, data/_state_ring/20261229_204422/co_recall_ledger.jsonl, data/_state_ring/20261229_214432/co_recall_ledger.jsonl, data/_state_ring/20261229_224443/co_recall_ledger.jsonl, data/_state_ring/20261229_234454/co_recall_ledger.jsonl, data/_state_ring/20261230_004505/co_recall_ledger.jsonl, data/_state_ring/20261230_014517/co_recall_ledger.jsonl, data/_state_ring/20261230_024527/co_recall_ledger.jsonl, data/_state_ring/20261230_034538/co_recall_ledger.jsonl, data/_state_ring/20261230_044548/co_recall_ledger.jsonl, data/_state_ring/20261230_054559/co_recall_ledger.jsonl, data/_state_ring/20261230_064608/co_recall_ledger.jsonl, data/_state_ring/20261230_074618/co_recall_ledger.jsonl, data/_state_ring/20261230_084628/co_recall_ledger.jsonl, data/_state_ring/20261230_094639/co_recall_ledger.jsonl, data/_state_ring/20261230_104650/co_recall_ledger.jsonl, data/_state_ring/20261230_114713/co_recall_ledger.jsonl, data/_state_ring/20261230_124725/co_recall_ledger.jsonl, data/_state_ring/20261230_134737/co_recall_ledger.jsonl, data/_state_ring/20261230_144748/co_recall_ledger.jsonl, data/_state_ring/20261230_154759/co_recall_ledger.jsonl, data/_state_ring/20261230_164810/co_recall_ledger.jsonl, data/_state_ring/20261230_174820/co_recall_ledger.jsonl, data/_state_ring/20261230_184834/co_recall_ledger.jsonl, data/_state_ring/20261230_194845/co_recall_ledger.jsonl, data/_state_ring/20261230_204856/co_recall_ledger.jsonl, data/_state_ring/20261230_214910/co_recall_ledger.jsonl, data/_state_ring/20261230_224925/co_recall_ledger.jsonl, data/_state_ring/20261230_234944/co_recall_ledger.jsonl, data/_state_ring/20261231_005008/co_recall_ledger.jsonl, data/_state_ring/20261231_015028/co_recall_ledger.jsonl, data/_state_ring/20261231_025053/co_recall_ledger.jsonl, data/_state_ring/20261231_035113/co_recall_ledger.jsonl, data/_state_ring/20261231_045138/co_recall_ledger.jsonl, data/_state_ring/20261231_055200/co_recall_ledger.jsonl, data/_state_ring/20261231_065227/co_recall_ledger.jsonl, data/_state_ring/20261231_075310/co_recall_ledger.jsonl, data/_state_ring/20261231_085328/co_recall_ledger.jsonl, data/_state_ring/20261231_095357/co_recall_ledger.jsonl, data/_state_ring/20261231_105425/co_recall_ledger.jsonl, data/_state_ring/20261231_115508/co_recall_ledger.jsonl, data/_state_ring/20261231_125521/co_recall_ledger.jsonl, data/_state_ring/20261231_135535/co_recall_ledger.jsonl, data/_state_ring/20261231_141540/co_recall_ledger.jsonl, data/_state_ring/20261231_143544/co_recall_ledger.jsonl, data/_state_ring/20261231_145550/co_recall_ledger.jsonl, data/_state_ring/20261231_151554/co_recall_ledger.jsonl, data/_state_ring/20261231_153558/co_recall_ledger.jsonl, data/_state_ring/20261231_155602/co_recall_ledger.jsonl, data/_state_ring/20261231_161629/co_recall_ledger.jsonl, data/_state_ring/20261231_163633/co_recall_ledger.jsonl, data/_state_ring/20261231_170057/co_recall_ledger.jsonl, data/_state_ring/20261231_172104/co_recall_ledger.jsonl, data/_state_ring/20261231_174107/co_recall_ledger.jsonl, data/_state_ring/20261231_180111/co_recall_ledger.jsonl, data/_state_ring/20261231_182115/co_recall_ledger.jsonl, data/_state_ring/20261231_184120/co_recall_ledger.jsonl, data/_state_ring/20261231_190124/co_recall_ledger.jsonl, data/_state_ring/20261231_192132/co_recall_ledger.jsonl, data/_state_ring/20261231_194135/co_recall_ledger.jsonl, data/_state_ring/20261231_200141/co_recall_ledger.jsonl

### music_learning (plans)
**Idea:** 🟢 LIVE — Music domain BUILT+WIRED+LIVE (Tiers 1+2, 07-03/04) — the 08-23 stall finding below was investigated and RESOLVED by D-0010 (ruled 2026-08-23): sections_heard=0 traced to 5 of 6 catalog pieces carrying incompatible features.json (fixed 08-21, residual cap = no raw audio for those 5, not a code bug); drill-log level-1 plateau is legitimately short of the 30-sample promotion window, not stuck; composition hand fired at its expected rate given opportunities so far. See ROADMAP.md's music_learning entry and D-0010 for the full resolution — this file's body is kept as the original stall investigation that D-0010 answered.
**Code files:**
- [AMBIGUOUS] `competence.py` -> candidates: core/competence.py, data/_lab/J-5740/code/core/competence.py
- [OK] `core/audio_features.py`
- [OK] `core/listening.py`
- [OK] `core/music_drill.py`
- [AMBIGUOUS] `geometry_census.py` -> candidates: core/geometry_census.py, data/_lab/J-5740/code/core/geometry_census.py
- [AMBIGUOUS] `inner_monologue_node.py` -> candidates: nodes/inner_monologue_node.py, data/_lab/J-5740/code/nodes/inner_monologue_node.py
- [AMBIGUOUS] `object_graph.py` -> candidates: core/object_graph.py, data/_lab/J-5740/code/core/object_graph.py
- [AMBIGUOUS] `school.py` -> candidates: core/school.py, scripts/school.py, data/_lab/J-5740/code/core/school.py, data/_lab/J-5740/code/scripts/school.py
- [OK] `scripts/test_audio_features.py`
- [AMBIGUOUS] `soundscape.py` -> candidates: core/soundscape.py, data/_lab/J-5740/code/core/soundscape.py

### peer_correspondence_plan (plans)
**Idea:** 🟢 LIVE — re-graded 2026-09-10 (J-0854): both B5 tracks built 2026-08-24 and evidenced live (B5-A Buddha F-0631 09-02; B5-B marcus stance letters 08-31/09-06, F-1222). Open: mixed-stance letter carries no real disagreement (F-1223, J-0858); docs/plans/ move queued (J-0859). Earlier: RESCOPED 2026-08-23: COMPANY half split out as SHIPPED (docs/completed/peer_correspondence_company.md). Plan's remaining scope is the CHALLENGE half alone — decision D-0003. Checked against every newer plan same day: thought_grounding's Route 3 covers an adjacent, non-overlapping slice (Du-initiated question-testing, not unprompted peer-named blind spots) — does NOT close D-0003.
**Code files:**
- [OK] `core/affordances.py`
- [OK] `core/peers.py`
- [OK] `scripts/debate.py`
- [AMBIGUOUS] `social_model.py` -> candidates: core/social_model.py, data/_lab/J-5740/code/core/social_model.py
**Data/evidence files:**
- [OK] `data/Correspondence/marcus/thread.jsonl` -> data/Correspondence/marcus/thread.jsonl (15 lines)

### pursuits (plans)
**Idea:** ⚪ PARTIAL — Fixes Du's thinking being pulses-not-a-stream (~3 thoughts then cold reset, ~10 attractors recurring 5+ times but never building) by giving him a few persistent, accumulating cognitive projects his idle thinking returns to and advances; Phases 0-2(judge) built and fused 2026-08-15, restart-gated; Phase 2's authored-work resolution trigger still unbuilt.
**Code files:**
- [OK] `core/judge_panel.py`
- [OK] `core/pursuits.py`
**Data/evidence files:**
- [OK] `pursuits_active.json` -> data/pursuits_active.json (39040900B)
- [AMBIGUOUS] `pursuits_shadow.jsonl` -> candidates: data/pursuits_shadow.jsonl, data/_trash/20261229/labs/20261030_172720/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_074650/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_074742/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_074834/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_074853/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_074911/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_074916/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_082823/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_082828/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_082915/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_082919/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_083106/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_090434/pursuits_shadow.jsonl, data/_lab/20261105_145459/pursuits_shadow.jsonl, data/_lab/20261105_145511/pursuits_shadow.jsonl, data/_lab/20261105_145543/pursuits_shadow.jsonl, data/_lab/20261105_145555/pursuits_shadow.jsonl, data/_lab/20261105_145723/pursuits_shadow.jsonl, data/_lab/20261105_150352/pursuits_shadow.jsonl, data/_lab/20261105_165543/pursuits_shadow.jsonl, data/_lab/20261105_170004/pursuits_shadow.jsonl, data/_lab/20261106_073117/pursuits_shadow.jsonl, data/_lab/20261106_103935/pursuits_shadow.jsonl, data/_lab/20261106_104431/pursuits_shadow.jsonl, data/_lab/20261106_104457/pursuits_shadow.jsonl, data/_lab/20261106_104608/pursuits_shadow.jsonl, data/_lab/20261106_104629/pursuits_shadow.jsonl, data/_lab/20261106_104638/pursuits_shadow.jsonl, data/_lab/20261106_105008/pursuits_shadow.jsonl, data/_lab/20261106_105231/pursuits_shadow.jsonl, data/_lab/20261106_105254/pursuits_shadow.jsonl, data/_lab/20261106_105553/pursuits_shadow.jsonl, data/_lab/20261106_105702/pursuits_shadow.jsonl, data/_lab/20261106_105745/pursuits_shadow.jsonl, data/_lab/20261106_105754/pursuits_shadow.jsonl, data/_lab/20261106_110146/pursuits_shadow.jsonl, data/_lab/20261106_110219/pursuits_shadow.jsonl, data/_lab/20261106_123127/pursuits_shadow.jsonl, data/_lab/20261106_123141/pursuits_shadow.jsonl, data/_lab/20261106_123148/pursuits_shadow.jsonl, data/_lab/20261106_134916/pursuits_shadow.jsonl, data/_lab/20261106_135157/pursuits_shadow.jsonl, data/_lab/20261106_135336/pursuits_shadow.jsonl, data/_lab/20261106_135459/pursuits_shadow.jsonl, data/_lab/20261106_135522/pursuits_shadow.jsonl, data/_lab/20261106_135533/pursuits_shadow.jsonl, data/_lab/20261106_140214/pursuits_shadow.jsonl, data/_lab/20261106_140331/pursuits_shadow.jsonl, data/_lab/20261106_225334/pursuits_shadow.jsonl, data/_lab/20261106_225849/pursuits_shadow.jsonl, data/_lab/20261106_230102/pursuits_shadow.jsonl, data/_lab/20261106_230239/pursuits_shadow.jsonl, data/_lab/20261107_001220/pursuits_shadow.jsonl, data/_lab/20261107_085428/pursuits_shadow.jsonl, data/_lab/20261108_104126/pursuits_shadow.jsonl, data/_lab/20261108_104139/pursuits_shadow.jsonl, data/_lab/20261108_104144/pursuits_shadow.jsonl, data/_lab/20261108_104149/pursuits_shadow.jsonl, data/_lab/20261116_151150/pursuits_shadow.jsonl, data/_lab/20261116_151204/pursuits_shadow.jsonl, data/_lab/20261116_151210/pursuits_shadow.jsonl, data/_lab/20261116_162835/pursuits_shadow.jsonl, data/_lab/20261121_022552/pursuits_shadow.jsonl, data/_lab/20261121_022607/pursuits_shadow.jsonl, data/_lab/20261121_022623/pursuits_shadow.jsonl, data/_lab/20261121_022657/pursuits_shadow.jsonl, data/_lab/20261121_142944/pursuits_shadow.jsonl, data/_lab/20261121_152548/pursuits_shadow.jsonl, data/_lab/20261126_214450/pursuits_shadow.jsonl, data/_lab/20261126_214501/pursuits_shadow.jsonl, data/_lab/20261126_231546/pursuits_shadow.jsonl, data/_lab/20261126_231628/pursuits_shadow.jsonl, data/_lab/20261126_231644/pursuits_shadow.jsonl, data/_lab/20261126_231706/pursuits_shadow.jsonl, data/_lab/20261126_231727/pursuits_shadow.jsonl, data/_lab/20261128_233223/pursuits_shadow.jsonl, data/_lab/20261128_233407/pursuits_shadow.jsonl, data/_lab/20261128_233601/pursuits_shadow.jsonl, data/_lab/20261128_233851/pursuits_shadow.jsonl, data/_lab/20261128_234159/pursuits_shadow.jsonl, data/_lab/20261128_235201/pursuits_shadow.jsonl, data/_lab/20261128_235857_p28668/pursuits_shadow.jsonl, data/_lab/20261130_160802/pursuits_shadow.jsonl, data/_lab/20261130_160933/pursuits_shadow.jsonl, data/_lab/20261130_161207/pursuits_shadow.jsonl, data/_lab/20261130_161217/pursuits_shadow.jsonl, data/_lab/20261130_173059/pursuits_shadow.jsonl, data/_lab/20261202_175731/pursuits_shadow.jsonl, data/_lab/20261202_234256/pursuits_shadow.jsonl, data/_lab/20261206_180115/pursuits_shadow.jsonl, data/_lab/20261206_180154/pursuits_shadow.jsonl, data/_lab/20261206_180227/pursuits_shadow.jsonl, data/_lab/20261207_232710/pursuits_shadow.jsonl, data/_lab/20261207_232723/pursuits_shadow.jsonl, data/_lab/20261207_232804/pursuits_shadow.jsonl, data/_lab/20261207_232817/pursuits_shadow.jsonl, data/_lab/20261207_232830/pursuits_shadow.jsonl, data/_lab/20261209_133555/pursuits_shadow.jsonl, data/_lab/20261209_134910/pursuits_shadow.jsonl, data/_lab/20261209_135355/pursuits_shadow.jsonl, data/_lab/20261211_145217/pursuits_shadow.jsonl, data/_lab/20261211_145332/pursuits_shadow.jsonl, data/_lab/20261211_165858/pursuits_shadow.jsonl, data/_lab/20261211_180557/pursuits_shadow.jsonl, data/_lab/20261212_212655/pursuits_shadow.jsonl, data/_lab/20261212_212825/pursuits_shadow.jsonl, data/_lab/20261212_213056/pursuits_shadow.jsonl, data/_lab/20261212_213146_p15848/pursuits_shadow.jsonl, data/_lab/20261212_213445/pursuits_shadow.jsonl, data/_lab/20261212_233249/pursuits_shadow.jsonl, data/_lab/20261212_233307/pursuits_shadow.jsonl, data/_lab/20261212_234258/pursuits_shadow.jsonl, data/_lab/20261213_230652/pursuits_shadow.jsonl, data/_lab/20261213_230836/pursuits_shadow.jsonl, data/_lab/20261213_231048/pursuits_shadow.jsonl, data/_lab/20261216_180337/pursuits_shadow.jsonl, data/_lab/20261216_180420/pursuits_shadow.jsonl, data/_lab/20261216_180429/pursuits_shadow.jsonl, data/_lab/20261218_124704/pursuits_shadow.jsonl, data/_lab/20261218_124717/pursuits_shadow.jsonl, data/_lab/20261218_124753/pursuits_shadow.jsonl, data/_lab/20261218_230305_p44460/pursuits_shadow.jsonl, data/_lab/20261218_230322/pursuits_shadow.jsonl, data/_lab/20261218_230348/pursuits_shadow.jsonl, data/_lab/20261219_013449/pursuits_shadow.jsonl, data/_lab/20261219_013534/pursuits_shadow.jsonl, data/_lab/20261223_201950/pursuits_shadow.jsonl, data/_lab/20261224_164833/pursuits_shadow.jsonl, data/_lab/20261231_133107/pursuits_shadow.jsonl

### ramses_second_tier (plans)
**Idea:** FROZEN 2026-08-30 (D-0101) -- Ramses LLM tier stays exactly as deployed, no further reshuffling. Standing layout: falcon3:7b @ :11436 (reserve), granite3.1-moe:3b @ :11437 (tiebreak+worth-judge), mixtral:8x7b @ :11438 (defeater+dream), command-r7b @ :11441 (background lane + Lane2/Witness stopgap, D-0058).
**Code files:**
- [OK] `core/commitment_ledger.py`
- [OK] `core/curiosity_worth.py`
- [OK] `core/deliberation.py`
- [OK] `core/judge_panel.py`
- [OK] `core/lane2.py`
- [OK] `core/model_client.py`
- [OK] `core/schema.py`
- [AMBIGUOUS] `left_lane.py` -> candidates: core/left_lane.py, data/_lab/J-5740/code/core/left_lane.py
- [AMBIGUOUS] `nascence_cpu_server.py` -> candidates: scripts/nascence_cpu_server.py, data/_lab/J-5740/code/scripts/nascence_cpu_server.py, deploy/ramses/nascence_cpu_server.py
- [OK] `nodes/dream_node.py`
- [AMBIGUOUS] `resolve_blob.py` -> candidates: scripts/resolve_blob.py, data/_lab/J-5740/code/scripts/resolve_blob.py, deploy/ramses/resolve_blob.py
- [OK] `scripts/dream_arc_eval.py`
- [OK] `scripts/du_pulse.py`
- [OK] `scripts/lane2_model_lab.py`
**Data/evidence files:**
- [OK] `data/llm_latency.jsonl` -> data/llm_latency.jsonl (517029 lines)
- [AMBIGUOUS] `lane2_shadow.jsonl` -> candidates: data/lane2_shadow.jsonl, data/_lab/20261106_072236/lane2_shadow.jsonl, data/_lab/20261106_075117/lane2_shadow.jsonl, data/_lab/20261106_075131/lane2_shadow.jsonl, data/_lab/20261106_075145/lane2_shadow.jsonl, data/_lab/20261106_084612/lane2_shadow.jsonl, data/_lab/20261106_110206/lane2_shadow.jsonl, data/_lab/20261106_123354/lane2_shadow.jsonl, data/_lab/20261106_230624/lane2_shadow.jsonl, data/_lab/20261107_132632/lane2_shadow.jsonl, data/_lab/20261107_134932/lane2_shadow.jsonl, data/_lab/20261121_004520/lane2_shadow.jsonl, data/_lab/20261121_155815/lane2_shadow.jsonl, data/_lab/20261121_155830/lane2_shadow.jsonl, data/_lab/20261121_155848/lane2_shadow.jsonl

### self_interrogation (plans)
**Idea:** Phase 0 SHADOW instrument (2026-08-19) giving Du an in-the-moment doubting turn — pausing on a genuinely-developing thought to ask where it came from and whether it holds up, graded by a decoupled judge panel rather than himself; observe-only, no wiring to Voice or live behavior.
**Code files:**
- [OK] `core/decomposed_critic.py`
- [OK] `core/judge_panel.py`
- [MISSING] `core/reentry.py`
- [OK] `core/self_interrogation.py`
- [OK] `core/watershed.py`
- [OK] `nodes/inner_monologue_node.py`
**Data/evidence files:**
- [OK] `data/self_interrogation_shadow.jsonl` -> data/self_interrogation_shadow.jsonl (11862 lines)

### sleep_dream_redesign (plans)
**Idea:** 🟢 LIVE — Sleep & Dreams II ground-up redesign (docs/plans/sleep_dream_redesign.md) — split single sleep/dream pipeline into two coupled systems (Sleep=NREM consolidation, Dream=REM affective/generative); Stages 0-5 BUILT (2026-08-24 night), LIVE as of that session's edits, not yet run on a live Du process.
**Code files:**
- [MISSING] `core/dream_charge.py`
- [OK] `core/homeostasis.py`
- [OK] `core/lane2.py`
- [OK] `core/locomotion.py`
- [OK] `core/memory/store.py`
- [OK] `core/memory_edges.py`
- [OK] `core/mood.py`
- [OK] `core/night.py`
- [OK] `core/school.py`
- [OK] `core/sleep_pressure.py`
- [OK] `core/somatic.py`
- [OK] `core/tension_ledger.py`
- [OK] `nodes/dream_node.py`
- [OK] `nodes/inner_monologue_node.py`
- [AMBIGUOUS] `orchestrator.py` -> candidates: core/orchestrator.py, data/_lab/J-5740/code/core/orchestrator.py
- [AMBIGUOUS] `subconscious_node.py` -> candidates: nodes/subconscious_node.py, data/_lab/J-5740/code/nodes/subconscious_node.py
**Data/evidence files:**
- [OK] `docs/decisions.jsonl` -> docs/decisions.jsonl (1758 lines)
- [AMBIGUOUS] `dream_log.jsonl` -> candidates: data/dream_log.jsonl, data/_trash/20261227/labs/20261028_090331/dream_log.jsonl, data/_trash/20261227/labs/20261028_090558/dream_log.jsonl, data/_trash/20261227/labs/20261028_090745/dream_log.jsonl, data/_lab/20261105_151216/dream_log.jsonl, data/_lab/20261105_151225/dream_log.jsonl, data/_lab/20261105_151436/dream_log.jsonl, data/_lab/20261105_151438/dream_log.jsonl, data/_lab/20261105_151854/dream_log.jsonl, data/_lab/20261105_151905/dream_log.jsonl, data/_lab/20261105_151947/dream_log.jsonl, data/_lab/20261105_165539/dream_log.jsonl, data/_lab/20261105_200919/dream_log.jsonl, data/_lab/20261105_200932/dream_log.jsonl, data/_lab/20261106_225634/dream_log.jsonl, data/_lab/20261106_225649/dream_log.jsonl, data/_lab/20261106_225656/dream_log.jsonl, data/_lab/20261106_225834/dream_log.jsonl, data/_lab/20261106_230057/dream_log.jsonl, data/_lab/20261106_230059/dream_log.jsonl, data/_lab/20261106_230235/dream_log.jsonl, data/_lab/20261106_230237/dream_log.jsonl, data/_lab/20261106_230310/dream_log.jsonl, data/_lab/20261106_230723/dream_log.jsonl, data/_lab/20261114_235427/dream_log.jsonl, data/_lab/20261114_235433/dream_log.jsonl, data/_lab/20261115_202318/dream_log.jsonl, data/_lab/20261115_202323/dream_log.jsonl, data/_lab/20261116_162923/dream_log.jsonl, data/_lab/20261116_162947/dream_log.jsonl, data/_lab/20261117_171500/dream_log.jsonl, data/_lab/20261126_140838/dream_log.jsonl, data/_lab/20261126_141222/dream_log.jsonl, data/_lab/20261211_162213/dream_log.jsonl
- [AMBIGUOUS] `geometry_tuples.jsonl` -> candidates: data/geometry_tuples.jsonl, data/_trash/20261227/boot_backups/state_20261211_213028/geometry_tuples.jsonl, data/_trash/20261227/boot_backups/state_20261213_115817/geometry_tuples.jsonl, data/_state_ring/20261217_234050/geometry_tuples.jsonl, data/_state_ring/20261218_235156/geometry_tuples.jsonl, data/_state_ring/20261219_235955/geometry_tuples.jsonl, data/_state_ring/20261220_235156/geometry_tuples.jsonl, data/_state_ring/20261221_234123/geometry_tuples.jsonl, data/_state_ring/20261222_234542/geometry_tuples.jsonl, data/_state_ring/20261223_234951/geometry_tuples.jsonl, data/_state_ring/20261224_235508/geometry_tuples.jsonl, data/_state_ring/20261225_234309/geometry_tuples.jsonl, data/_state_ring/20261226_234738/geometry_tuples.jsonl, data/_state_ring/20261227_235338/geometry_tuples.jsonl, data/_state_ring/20261228_235959/geometry_tuples.jsonl, data/_state_ring/20261229_194411/geometry_tuples.jsonl, data/_state_ring/20261229_204422/geometry_tuples.jsonl, data/_state_ring/20261229_214432/geometry_tuples.jsonl, data/_state_ring/20261229_224443/geometry_tuples.jsonl, data/_state_ring/20261229_234454/geometry_tuples.jsonl, data/_state_ring/20261230_004505/geometry_tuples.jsonl, data/_state_ring/20261230_014517/geometry_tuples.jsonl, data/_state_ring/20261230_024527/geometry_tuples.jsonl, data/_state_ring/20261230_034538/geometry_tuples.jsonl, data/_state_ring/20261230_044548/geometry_tuples.jsonl, data/_state_ring/20261230_054559/geometry_tuples.jsonl, data/_state_ring/20261230_064608/geometry_tuples.jsonl, data/_state_ring/20261230_074618/geometry_tuples.jsonl, data/_state_ring/20261230_084628/geometry_tuples.jsonl, data/_state_ring/20261230_094639/geometry_tuples.jsonl, data/_state_ring/20261230_104650/geometry_tuples.jsonl, data/_state_ring/20261230_114713/geometry_tuples.jsonl, data/_state_ring/20261230_124725/geometry_tuples.jsonl, data/_state_ring/20261230_134737/geometry_tuples.jsonl, data/_state_ring/20261230_144748/geometry_tuples.jsonl, data/_state_ring/20261230_154759/geometry_tuples.jsonl, data/_state_ring/20261230_164810/geometry_tuples.jsonl, data/_state_ring/20261230_174820/geometry_tuples.jsonl, data/_state_ring/20261230_184834/geometry_tuples.jsonl, data/_state_ring/20261230_194845/geometry_tuples.jsonl, data/_state_ring/20261230_204856/geometry_tuples.jsonl, data/_state_ring/20261230_214910/geometry_tuples.jsonl, data/_state_ring/20261230_224925/geometry_tuples.jsonl, data/_state_ring/20261230_234944/geometry_tuples.jsonl, data/_state_ring/20261231_005008/geometry_tuples.jsonl, data/_state_ring/20261231_015028/geometry_tuples.jsonl, data/_state_ring/20261231_025053/geometry_tuples.jsonl, data/_state_ring/20261231_035113/geometry_tuples.jsonl, data/_state_ring/20261231_045138/geometry_tuples.jsonl, data/_state_ring/20261231_055200/geometry_tuples.jsonl, data/_state_ring/20261231_065227/geometry_tuples.jsonl, data/_state_ring/20261231_075310/geometry_tuples.jsonl, data/_state_ring/20261231_085328/geometry_tuples.jsonl, data/_state_ring/20261231_095357/geometry_tuples.jsonl, data/_state_ring/20261231_105425/geometry_tuples.jsonl, data/_state_ring/20261231_115508/geometry_tuples.jsonl, data/_state_ring/20261231_125521/geometry_tuples.jsonl, data/_state_ring/20261231_135535/geometry_tuples.jsonl, data/_state_ring/20261231_141540/geometry_tuples.jsonl, data/_state_ring/20261231_143544/geometry_tuples.jsonl, data/_state_ring/20261231_145550/geometry_tuples.jsonl, data/_state_ring/20261231_151554/geometry_tuples.jsonl, data/_state_ring/20261231_153558/geometry_tuples.jsonl, data/_state_ring/20261231_155602/geometry_tuples.jsonl, data/_state_ring/20261231_161629/geometry_tuples.jsonl, data/_state_ring/20261231_163633/geometry_tuples.jsonl, data/_state_ring/20261231_170057/geometry_tuples.jsonl, data/_state_ring/20261231_172104/geometry_tuples.jsonl, data/_state_ring/20261231_174107/geometry_tuples.jsonl, data/_state_ring/20261231_180111/geometry_tuples.jsonl, data/_state_ring/20261231_182115/geometry_tuples.jsonl, data/_state_ring/20261231_184120/geometry_tuples.jsonl, data/_state_ring/20261231_190124/geometry_tuples.jsonl, data/_state_ring/20261231_192132/geometry_tuples.jsonl, data/_state_ring/20261231_194135/geometry_tuples.jsonl, data/_state_ring/20261231_200141/geometry_tuples.jsonl
- [AMBIGUOUS] `sleep_pressure_log.jsonl` -> candidates: data/sleep_pressure_log.jsonl, data/_lab/20261209_230642/sleep_pressure_log.jsonl, data/_lab/20261219_121655/sleep_pressure_log.jsonl

### social_world_school (plans)
**Idea:** Verified 2026-08-23: Item 2's measurement half (the plan's own top priority) is BUILT and LIVE, but under core/social_moves.py / data/social_moves.jsonl — not the plan's own filenames (core/world_calls) — which is why doc-vs-code checks missed it. Item 1 (per-peer ToM, HIGH), Item 3 (pacing), Item 4, and Item 2's latch-loosening half are all still 0% built.
**Code files:**
- [AMBIGUOUS] `composition.py` -> candidates: core/composition.py, data/_lab/J-5740/code/core/composition.py
- [OK] `core/associative_recall.py`
- [OK] `core/peer_model.py`
- [OK] `core/peers.py`
- [OK] `core/sensorium.py`
- [OK] `core/social_moves.py`
- [MISSING] `core/world_calls.py`
- [AMBIGUOUS] `essay_lesson.py` -> candidates: core/essay_lesson.py, data/_lab/J-5740/code/core/essay_lesson.py
- [OK] `hud/server.py`
- [AMBIGUOUS] `math_drill.py` -> candidates: core/math_drill.py, data/_lab/J-5740/code/core/math_drill.py
- [AMBIGUOUS] `nature_study.py` -> candidates: core/nature_study.py, data/_lab/J-5740/code/core/nature_study.py
- [OK] `nodes/inner_monologue_node.py`
- [AMBIGUOUS] `peer_metrics.py` -> candidates: core/peer_metrics.py, data/_lab/J-5740/code/core/peer_metrics.py
- [AMBIGUOUS] `school.py` -> candidates: core/school.py, scripts/school.py, data/_lab/J-5740/code/core/school.py, data/_lab/J-5740/code/scripts/school.py
- [AMBIGUOUS] `social_model.py` -> candidates: core/social_model.py, data/_lab/J-5740/code/core/social_model.py
**Data/evidence files:**
- [OK] `data/peer_models.json` -> data/peer_models.json (10405B)
- [OK] `data/social_moves.jsonl` -> data/social_moves.jsonl (841 lines)
- [MISSING] `data/world_calls.jsonl`
- [AMBIGUOUS] `thread.jsonl` -> candidates: data/_lab/20261229_040557/corr_dir/darwin/thread.jsonl, data/_lab/20261229_040557/corr_dir/keats/thread.jsonl, data/_lab/20261229_040557/corr_dir/twain/thread.jsonl, data/_lab/20261229_035622/corr_dir/darwin/thread.jsonl, data/_lab/20261229_035622/corr_dir/keats/thread.jsonl, data/_lab/20261229_035622/corr_dir/twain/thread.jsonl, data/_lab/20261229_034630/corr_dir/darwin/thread.jsonl, data/_lab/20261229_034630/corr_dir/keats/thread.jsonl, data/_lab/20261229_034630/corr_dir/twain/thread.jsonl, data/_lab/20261229_033634/corr_dir/darwin/thread.jsonl, data/_lab/20261229_033634/corr_dir/keats/thread.jsonl, data/_lab/20261229_033634/corr_dir/twain/thread.jsonl, data/_lab/20261229_022831/corr_dir/darwin/thread.jsonl, data/_lab/20261229_022831/corr_dir/keats/thread.jsonl, data/_lab/20261229_022831/corr_dir/twain/thread.jsonl, data/_lab/20261229_022704/Correspondence/darwin/thread.jsonl, data/_lab/20261229_022704/Correspondence/keats/thread.jsonl, data/_lab/20261229_022704/Correspondence/twain/thread.jsonl, data/_lab/20261226_231406/corr_dir/darwin/thread.jsonl, data/_lab/20261226_231406/corr_dir/keats/thread.jsonl, data/_lab/20261226_231406/corr_dir/twain/thread.jsonl, data/_lab/20261226_230447/corr_dir/darwin/thread.jsonl, data/_lab/20261226_230447/corr_dir/keats/thread.jsonl, data/_lab/20261226_230447/corr_dir/twain/thread.jsonl, data/_lab/20261226_225850/corr_dir/darwin/thread.jsonl, data/_lab/20261226_225850/corr_dir/keats/thread.jsonl, data/_lab/20261226_225850/corr_dir/twain/thread.jsonl, data/_lab/20261226_224907/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261226_224907/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261226_224907/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261226_224907/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261226_224907/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261226_224907/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261226_224907/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261226_224907/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261226_224904/corr_dir/darwin/thread.jsonl, data/_lab/20261226_224904/corr_dir/keats/thread.jsonl, data/_lab/20261226_224904/corr_dir/twain/thread.jsonl, data/_lab/20261226_223727/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261226_223727/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261226_223727/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261226_223727/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261226_223727/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261226_223727/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261226_223727/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261226_223727/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261226_221734/Correspondence/darwin/thread.jsonl, data/_lab/20261226_221734/Correspondence/twain/thread.jsonl, data/_lab/20261226_221626/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261226_221626/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261226_221626/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261226_221626/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261226_221626/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261226_221626/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261226_221626/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261226_221626/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261226_221522/corr_dir/darwin/thread.jsonl, data/_lab/20261226_221522/corr_dir/keats/thread.jsonl, data/_lab/20261226_221522/corr_dir/twain/thread.jsonl, data/_lab/20261225_165359/corr_dir/darwin/thread.jsonl, data/_lab/20261225_165359/corr_dir/keats/thread.jsonl, data/_lab/20261225_165359/corr_dir/twain/thread.jsonl, data/_lab/20261224_090928/corr_dir/buddha/thread.jsonl, data/_lab/20261224_090928/corr_dir/smith/thread.jsonl, data/_lab/20261224_090927/corr_dir/darwin/thread.jsonl, data/_lab/20261224_090927/corr_dir/twain/thread.jsonl, data/_lab/20261213_083324/Correspondence/darwin/thread.jsonl, data/_lab/20261213_083324/Correspondence/twain/thread.jsonl, data/_lab/20261211_174054/corr_dir/darwin/thread.jsonl, data/_lab/20261211_174054/corr_dir/twain/thread.jsonl, data/_lab/20261211_174022/corr_dir/darwin/thread.jsonl, data/_lab/20261211_174022/corr_dir/twain/thread.jsonl, data/_lab/20261211_174004/Correspondence/darwin/thread.jsonl, data/_lab/20261211_174004/Correspondence/twain/thread.jsonl, data/_lab/20261211_173915/corr_dir/darwin/thread.jsonl, data/_lab/20261211_173915/corr_dir/twain/thread.jsonl, data/_lab/20261211_162727/corr_dir/darwin/thread.jsonl, data/_lab/20261211_162727/corr_dir/twain/thread.jsonl, data/_lab/20261211_155858/corr_dir/smith/thread.jsonl, data/_lab/20261211_155858/corr_dir/twain/thread.jsonl, data/_lab/20261209_123908/Correspondence/smith/thread.jsonl, data/_lab/20261209_123908/Correspondence/twain/thread.jsonl, data/_lab/20261209_123848/Correspondence/smith/thread.jsonl, data/_lab/20261209_123848/Correspondence/twain/thread.jsonl, data/_lab/20261209_084333/corr_dir/smith/thread.jsonl, data/_lab/20261209_084333/corr_dir/twain/thread.jsonl, data/_lab/20261209_084331_p8304/corr_dir/buddha/thread.jsonl, data/_lab/20261209_084331_p8304/corr_dir/smith/thread.jsonl, data/_lab/20261209_084329/corr_dir/darwin/thread.jsonl, data/_lab/20261209_084329/corr_dir/twain/thread.jsonl, data/_lab/20261124_180416/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261124_180416/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261124_180416/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261124_180416/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261124_180416/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261124_180416/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261124_180416/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261124_180416/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261124_180109/Correspondence/smith/thread.jsonl, data/_lab/20261124_180109/Correspondence/twain/thread.jsonl, data/_lab/20261124_154838/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261124_154838/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261124_154838/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261124_154838/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261124_154838/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261124_154838/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261124_154838/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261124_154838/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261124_154837/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261124_154837/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261124_154837/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261124_154837/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261124_154837/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261124_154837/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261124_154837/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261124_154837/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261124_154001_p35508/Correspondence/smith/thread.jsonl, data/_lab/20261124_154001_p35508/Correspondence/twain/thread.jsonl, data/_lab/20261124_154001/Correspondence/smith/thread.jsonl, data/_lab/20261124_154001/Correspondence/twain/thread.jsonl, data/_lab/20261120_103403/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261120_103403/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261120_103403/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261120_103403/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261120_103403/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261120_103403/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261120_103403/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261120_103403/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261118_170303/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261118_170303/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261118_170303/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261118_170303/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261118_170303/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261118_170303/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261118_170303/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261118_170303/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261118_165748/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261118_165748/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261118_165748/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261118_165748/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261118_165748/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261118_165748/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261118_165748/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261118_165748/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261118_165253/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261118_165253/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261118_165253/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261118_165253/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261118_165253/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261118_165253/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261118_165253/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261118_165253/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261118_161657/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261118_161657/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261118_161657/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261118_161657/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261118_161657/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261118_161657/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261118_161657/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261118_161657/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261118_161507/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261118_161507/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261118_161507/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261118_161507/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261118_161507/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261118_161507/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261118_161507/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261118_161507/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261115_053548/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261115_053548/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261115_053548/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261115_053548/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261115_053548/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261115_053548/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261115_053548/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261115_053548/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261115_053046/Correspondence/smith/thread.jsonl, data/_lab/20261115_053046/Correspondence/twain/thread.jsonl, data/_lab/20261114_213331/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261114_213331/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261114_213331/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261114_213331/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261114_213331/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261114_213331/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261114_213331/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261114_213331/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261114_023004/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261114_023004/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261114_023004/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261114_023004/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261114_023004/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261114_023004/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261114_023004/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261114_023004/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261107_134935/Correspondence/darwin/thread.jsonl, data/_lab/20261107_134935/Correspondence/twain/thread.jsonl, data/_lab/20261107_134149/Correspondence/smith/thread.jsonl, data/_lab/20261107_134149/Correspondence/twain/thread.jsonl, data/_lab/20261107_132634/Correspondence/darwin/thread.jsonl, data/_lab/20261107_132634/Correspondence/twain/thread.jsonl, data/_lab/20261107_131900/Correspondence/smith/thread.jsonl, data/_lab/20261107_131900/Correspondence/twain/thread.jsonl, data/_lab/20261106_221809/Correspondence/darwin/thread.jsonl, data/_lab/20261106_221809/Correspondence/twain/thread.jsonl, data/_lab/20261106_221801/Correspondence/smith/thread.jsonl, data/_lab/20261106_221801/Correspondence/twain/thread.jsonl, data/_lab/20261106_221523/Correspondence/darwin/thread.jsonl, data/_lab/20261106_221523/Correspondence/twain/thread.jsonl, data/_lab/20261106_221521/Correspondence/smith/thread.jsonl, data/_lab/20261106_221521/Correspondence/twain/thread.jsonl, data/_lab/20261106_140008/Correspondence/darwin/thread.jsonl, data/_lab/20261106_133027/Correspondence/darwin/thread.jsonl, data/_lab/20261106_133018/Correspondence/darwin/thread.jsonl, data/_lab/20261106_133016/Correspondence/darwin/thread.jsonl, data/_lab/20261106_123336/Correspondence/darwin/thread.jsonl, data/_lab/20261106_123336/Correspondence/smith/thread.jsonl, data/_lab/20261106_123327/Correspondence/darwin/thread.jsonl, data/_lab/20261106_123326/Correspondence/smith/thread.jsonl, data/_lab/20261106_123316/Correspondence/smith/thread.jsonl, data/_lab/20261106_123316/Correspondence/twain/thread.jsonl, data/_lab/20261106_123247/Correspondence/smith/thread.jsonl, data/_lab/20261106_123247/Correspondence/twain/thread.jsonl, data/_lab/20261106_123226/Correspondence/smith/thread.jsonl, data/_lab/20261106_123226/Correspondence/twain/thread.jsonl, data/_lab/20261106_123212/Correspondence/buddha/thread.jsonl, data/_lab/20261106_123212/Correspondence/smith/thread.jsonl, data/_lab/20261106_123209/Correspondence/darwin/thread.jsonl, data/_lab/20261106_123209/Correspondence/twain/thread.jsonl, data/_lab/20261106_123132/Correspondence/buddha/thread.jsonl, data/_lab/20261106_123132/Correspondence/smith/thread.jsonl, data/_lab/20261106_123121/Correspondence/darwin/thread.jsonl, data/_lab/20261106_123121/Correspondence/twain/thread.jsonl, data/_lab/20261106_122326/Correspondence/smith/thread.jsonl, data/_lab/20261106_122326/Correspondence/twain/thread.jsonl, data/_lab/20261106_121717/Correspondence/smith/thread.jsonl, data/_lab/20261106_121717/Correspondence/twain/thread.jsonl, data/_lab/20261106_111318/Correspondence/darwin/thread.jsonl, data/_lab/20261106_110445/Correspondence/smith/thread.jsonl, data/_lab/20261106_104614/Correspondence/darwin/thread.jsonl, data/_lab/20261106_104614/Correspondence/twain/thread.jsonl, data/_lab/20261106_104150/Correspondence/smith/thread.jsonl, data/_lab/20261106_104150/Correspondence/twain/thread.jsonl, data/_lab/20261106_104129/Correspondence/smith/thread.jsonl, data/_lab/20261106_104129/Correspondence/twain/thread.jsonl, data/_lab/20261106_104044/Correspondence/smith/thread.jsonl, data/_lab/20261106_104026/Correspondence/darwin/thread.jsonl, data/_lab/20261106_104014/Correspondence/smith/thread.jsonl, data/_lab/20261106_103927/Correspondence/darwin/thread.jsonl, data/_lab/20261106_103927/Correspondence/twain/thread.jsonl, data/_lab/20261106_103918/Correspondence/darwin/thread.jsonl, data/_lab/20261106_103918/Correspondence/twain/thread.jsonl, data/_lab/20261106_103912/Correspondence/buddha/thread.jsonl, data/_lab/20261106_103912/Correspondence/smith/thread.jsonl, data/_lab/20261106_103910/Correspondence/darwin/thread.jsonl, data/_lab/20261106_103910/Correspondence/twain/thread.jsonl, data/_lab/20261105_175734/Correspondence/buddha/thread.jsonl, data/_lab/20261105_175734/Correspondence/smith/thread.jsonl, data/_lab/20261105_165811/Correspondence/buddha/thread.jsonl, data/_lab/20261105_165811/Correspondence/smith/thread.jsonl, data/_lab/20261105_154643/Correspondence/buddha/thread.jsonl, data/_lab/20261105_154643/Correspondence/smith/thread.jsonl, data/_lab/20261105_152738/Correspondence/darwin/thread.jsonl, data/_lab/20261105_152738/Correspondence/twain/thread.jsonl, data/_lab/20261105_152732/Correspondence/buddha/thread.jsonl, data/_lab/20261105_152732/Correspondence/smith/thread.jsonl, data/_lab/20261105_152713/Correspondence/buddha/thread.jsonl, data/_lab/20261105_152713/Correspondence/smith/thread.jsonl, data/_lab/20261105_152700/Correspondence/buddha/thread.jsonl, data/_lab/20261105_152700/Correspondence/smith/thread.jsonl, data/_lab/20261105_152636/Correspondence/buddha/thread.jsonl, data/_lab/20261105_152636/Correspondence/smith/thread.jsonl, data/Correspondence/buddha/thread.jsonl, data/Correspondence/darwin/thread.jsonl, data/Correspondence/keats/thread.jsonl, data/Correspondence/lovelace/thread.jsonl, data/Correspondence/marcus/thread.jsonl, data/Correspondence/shackleton/thread.jsonl, data/Correspondence/smith/thread.jsonl, data/Correspondence/twain/thread.jsonl

### sound_world_expansion (plans)
**Idea:** PARTIAL, actively building (D-0063, 2026-08-29): a founder-approved proposal to grow the sound registry across five categories — self-sounds, night mysteries, geophony fills, seasonal biophony, and the cat/apparatus — so Du's sound-world is 'quite full as it is for a human'. Self-sounds (category 1 of 5) is now fully built (registry 43→58); the remaining ~24 sounds across four categories are still unbuilt.
**Code files:**
- [OK] `core/life_birds.py`
- [OK] `core/soundscape.py`
- [AMBIGUOUS] `garden.py` -> candidates: core/garden.py, data/_lab/J-5740/code/core/garden.py
- [AMBIGUOUS] `letters.py` -> candidates: core/letters.py, data/_lab/J-5740/code/core/letters.py
- [AMBIGUOUS] `reading.py` -> candidates: core/reading.py, data/_lab/J-5740/code/core/reading.py
- [AMBIGUOUS] `study_life.py` -> candidates: core/study_life.py, data/_lab/J-5740/code/core/study_life.py
- [AMBIGUOUS] `world_content_garden.py` -> candidates: core/world_content_garden.py, data/_lab/J-5740/code/core/world_content_garden.py
**Data/evidence files:**
- [OK] `data/sound_strings_constructed.json` -> data/sound_strings_constructed.json (99895B)

### spatial_perception (plans)
**Idea:** Verified 2026-08-23: PARTIAL, not stalled — the renderer went active for the study room only on 2026-08-18 (the plan's own founder-level complaint resolved there), phrasing bug fixed 08-19, remaining phase + other rooms pending. Was a plan-snapshot false positive (progress recorded only in prose, no Current State section) — now fixed on the data side. Real open item: gate metrics 1/2/3/5 (§5) lack a dated founder confirmation. No newer plan overlaps.
**Code files:**
- [AMBIGUOUS] `cat.py` -> candidates: core/cat.py, data/_lab/J-5740/code/core/cat.py
- [OK] `core/heavens.py`
- [OK] `core/spatial.py`
- [AMBIGUOUS] `somatic.py` -> candidates: core/somatic.py, data/_lab/J-5740/code/core/somatic.py
**Data/evidence files:**
- [OK] `data/spatial_shadow.jsonl` -> data/spatial_shadow.jsonl (91811 lines)
- [OK] `data/world_geometry/study.json` -> data/world_geometry/study.json (8009B)

### t4_watershed (plans)
**Idea:** ⚪ PARTIAL — some items live. T4 v3 \"the Watershed\" — becoming facet slot→tree; accretion not succession. Keystone per-candidate toll REMOVED + two-model judge redesign both SHIPPED/LIVE (08-19/08-22); classify_additive_vs_replacing/claim_test_panel built+wired, running shadow-only; core watershed (estate nodes replacing the slot) still unbuilt, no WATERSHED_LIVE flag (re-verified 2026-09-14, J-0927/F-1310)
**Code files:**
- [OK] `core/deliberative_judge.py`
- [OK] `core/left_lane.py`
- [OK] `core/watershed.py`
- [OK] `core/watershed_promote.py`
- [AMBIGUOUS] `emissary_tension.py` -> candidates: core/emissary_tension.py, data/_lab/J-5740/code/core/emissary_tension.py
- [AMBIGUOUS] `identity_estate.py` -> candidates: core/identity_estate.py, data/_lab/J-5740/code/core/identity_estate.py
- [AMBIGUOUS] `judge_panel.py` -> candidates: core/judge_panel.py, data/_lab/J-5740/code/core/judge_panel.py
- [AMBIGUOUS] `needle_triage.py` -> candidates: core/needle_triage.py, data/_lab/J-5740/code/core/needle_triage.py
- [OK] `nodes/subconscious_node.py`
- [OK] `scripts/du_pulse.py`
- [AMBIGUOUS] `symbol_tracker.py` -> candidates: core/symbol_tracker.py, data/_lab/J-5740/code/core/symbol_tracker.py
**Data/evidence files:**
- [AMBIGUOUS] `axiom.json` -> candidates: data/identity/axiom.json, data/_trash/20261227/snapshots/20261211/axiom.json, data/_state_ring/20261231_200141/identity/axiom.json, data/_state_ring/20261231_194135/identity/axiom.json, data/_state_ring/20261231_192132/identity/axiom.json, data/_state_ring/20261231_190124/identity/axiom.json, data/_state_ring/20261231_184120/identity/axiom.json, data/_state_ring/20261231_182115/identity/axiom.json, data/_state_ring/20261231_180111/identity/axiom.json, data/_state_ring/20261231_174107/identity/axiom.json, data/_state_ring/20261231_172104/identity/axiom.json, data/_state_ring/20261231_170057/identity/axiom.json, data/_state_ring/20261231_163633/identity/axiom.json, data/_state_ring/20261231_161629/identity/axiom.json, data/_state_ring/20261231_155602/identity/axiom.json, data/_state_ring/20261231_153558/identity/axiom.json, data/_state_ring/20261231_151554/identity/axiom.json, data/_state_ring/20261231_145550/identity/axiom.json, data/_state_ring/20261231_143544/identity/axiom.json, data/_state_ring/20261231_141540/identity/axiom.json, data/_state_ring/20261231_135535/identity/axiom.json, data/_state_ring/20261231_125521/identity/axiom.json, data/_state_ring/20261231_115508/identity/axiom.json, data/_state_ring/20261231_105425/identity/axiom.json, data/_state_ring/20261231_095357/identity/axiom.json, data/_state_ring/20261231_085328/identity/axiom.json, data/_state_ring/20261231_075310/identity/axiom.json, data/_state_ring/20261231_065227/identity/axiom.json, data/_state_ring/20261231_055200/identity/axiom.json, data/_state_ring/20261231_045138/identity/axiom.json, data/_state_ring/20261231_035113/identity/axiom.json, data/_state_ring/20261231_025053/identity/axiom.json, data/_state_ring/20261231_015028/identity/axiom.json, data/_state_ring/20261231_005008/identity/axiom.json, data/_state_ring/20261230_234944/identity/axiom.json, data/_state_ring/20261230_224925/identity/axiom.json, data/_state_ring/20261230_214910/identity/axiom.json, data/_state_ring/20261230_204856/identity/axiom.json, data/_state_ring/20261230_194845/identity/axiom.json, data/_state_ring/20261230_184834/identity/axiom.json, data/_state_ring/20261230_174820/identity/axiom.json, data/_state_ring/20261230_164810/identity/axiom.json, data/_state_ring/20261230_154759/identity/axiom.json, data/_state_ring/20261230_144748/identity/axiom.json, data/_state_ring/20261230_134737/identity/axiom.json, data/_state_ring/20261230_124725/identity/axiom.json, data/_state_ring/20261230_114713/identity/axiom.json, data/_state_ring/20261230_104650/identity/axiom.json, data/_state_ring/20261230_094639/identity/axiom.json, data/_state_ring/20261230_084628/identity/axiom.json, data/_state_ring/20261230_074618/identity/axiom.json, data/_state_ring/20261230_064608/identity/axiom.json, data/_state_ring/20261230_054559/identity/axiom.json, data/_state_ring/20261230_044548/identity/axiom.json, data/_state_ring/20261230_034538/identity/axiom.json, data/_state_ring/20261230_024527/identity/axiom.json, data/_state_ring/20261230_014517/identity/axiom.json, data/_state_ring/20261230_004505/identity/axiom.json, data/_state_ring/20261229_234454/identity/axiom.json, data/_state_ring/20261229_224443/identity/axiom.json, data/_state_ring/20261229_214432/identity/axiom.json, data/_state_ring/20261229_204422/identity/axiom.json, data/_state_ring/20261229_194411/identity/axiom.json, data/_state_ring/20261228_235959/identity/axiom.json, data/_state_ring/20261227_235338/identity/axiom.json, data/_state_ring/20261226_234738/identity/axiom.json, data/_state_ring/20261225_234309/identity/axiom.json, data/_state_ring/20261224_235508/identity/axiom.json, data/_state_ring/20261223_234951/identity/axiom.json, data/_state_ring/20261222_234542/identity/axiom.json, data/_state_ring/20261221_234123/identity/axiom.json, data/_state_ring/20261220_235156/identity/axiom.json, data/_state_ring/20261219_235955/identity/axiom.json, data/_state_ring/20261218_235156/identity/axiom.json, data/_state_ring/20261217_234050/identity/axiom.json
- [OK] `data/logs/watershed_promotion_shadow.jsonl` -> data/logs/watershed_promotion_shadow.jsonl (405 lines)
- [AMBIGUOUS] `identity_estate.json` -> candidates: data/identity_estate.json, data/_trash/20261227/boot_backups/state_20261211_213028/identity_estate.json, data/_trash/20261227/boot_backups/state_20261213_115817/identity_estate.json, data/_state_ring/20261217_234050/identity_estate.json, data/_state_ring/20261218_235156/identity_estate.json, data/_state_ring/20261219_235955/identity_estate.json, data/_state_ring/20261220_235156/identity_estate.json, data/_state_ring/20261221_234123/identity_estate.json, data/_state_ring/20261222_234542/identity_estate.json, data/_state_ring/20261223_234951/identity_estate.json, data/_state_ring/20261224_235508/identity_estate.json, data/_state_ring/20261225_234309/identity_estate.json, data/_state_ring/20261226_234738/identity_estate.json, data/_state_ring/20261227_235338/identity_estate.json, data/_state_ring/20261228_235959/identity_estate.json, data/_state_ring/20261229_194411/identity_estate.json, data/_state_ring/20261229_204422/identity_estate.json, data/_state_ring/20261229_214432/identity_estate.json, data/_state_ring/20261229_224443/identity_estate.json, data/_state_ring/20261229_234454/identity_estate.json, data/_state_ring/20261230_004505/identity_estate.json, data/_state_ring/20261230_014517/identity_estate.json, data/_state_ring/20261230_024527/identity_estate.json, data/_state_ring/20261230_034538/identity_estate.json, data/_state_ring/20261230_044548/identity_estate.json, data/_state_ring/20261230_054559/identity_estate.json, data/_state_ring/20261230_064608/identity_estate.json, data/_state_ring/20261230_074618/identity_estate.json, data/_state_ring/20261230_084628/identity_estate.json, data/_state_ring/20261230_094639/identity_estate.json, data/_state_ring/20261230_104650/identity_estate.json, data/_state_ring/20261230_114713/identity_estate.json, data/_state_ring/20261230_124725/identity_estate.json, data/_state_ring/20261230_134737/identity_estate.json, data/_state_ring/20261230_144748/identity_estate.json, data/_state_ring/20261230_154759/identity_estate.json, data/_state_ring/20261230_164810/identity_estate.json, data/_state_ring/20261230_174820/identity_estate.json, data/_state_ring/20261230_184834/identity_estate.json, data/_state_ring/20261230_194845/identity_estate.json, data/_state_ring/20261230_204856/identity_estate.json, data/_state_ring/20261230_214910/identity_estate.json, data/_state_ring/20261230_224925/identity_estate.json, data/_state_ring/20261230_234944/identity_estate.json, data/_state_ring/20261231_005008/identity_estate.json, data/_state_ring/20261231_015028/identity_estate.json, data/_state_ring/20261231_025053/identity_estate.json, data/_state_ring/20261231_035113/identity_estate.json, data/_state_ring/20261231_045138/identity_estate.json, data/_state_ring/20261231_055200/identity_estate.json, data/_state_ring/20261231_065227/identity_estate.json, data/_state_ring/20261231_075310/identity_estate.json, data/_state_ring/20261231_085328/identity_estate.json, data/_state_ring/20261231_095357/identity_estate.json, data/_state_ring/20261231_105425/identity_estate.json, data/_state_ring/20261231_115508/identity_estate.json, data/_state_ring/20261231_125521/identity_estate.json, data/_state_ring/20261231_135535/identity_estate.json, data/_state_ring/20261231_141540/identity_estate.json, data/_state_ring/20261231_143544/identity_estate.json, data/_state_ring/20261231_145550/identity_estate.json, data/_state_ring/20261231_151554/identity_estate.json, data/_state_ring/20261231_153558/identity_estate.json, data/_state_ring/20261231_155602/identity_estate.json, data/_state_ring/20261231_161629/identity_estate.json, data/_state_ring/20261231_163633/identity_estate.json, data/_state_ring/20261231_170057/identity_estate.json, data/_state_ring/20261231_172104/identity_estate.json, data/_state_ring/20261231_174107/identity_estate.json, data/_state_ring/20261231_180111/identity_estate.json, data/_state_ring/20261231_182115/identity_estate.json, data/_state_ring/20261231_184120/identity_estate.json, data/_state_ring/20261231_190124/identity_estate.json, data/_state_ring/20261231_192132/identity_estate.json, data/_state_ring/20261231_194135/identity_estate.json, data/_state_ring/20261231_200141/identity_estate.json, data/_lab/20261114_020226/identity_estate.json, data/_lab/20261114_020230/identity_estate.json, data/_lab/20261114_020239/identity_estate.json, data/_lab/20261114_190848/identity_estate.json, data/_lab/20261114_190856/identity_estate.json, data/_lab/20261114_191006/identity_estate.json, data/_lab/20261129_002005/identity_estate.json, data/_lab/20261129_002031/identity_estate.json, data/_lab/20261129_002410/identity_estate.json, data/_lab/20261129_002517/identity_estate.json, data/_lab/20261130_161424/identity_estate.json, data/_lab/20261130_161559/identity_estate.json, data/_lab/20261130_172732/identity_estate.json, data/_lab/20261226_221254/identity_estate.json, data/_lab/20261226_222208/identity_estate.json, data/_lab/20261226_223201/identity_estate.json, data/_lab/20261226_223433/identity_estate.json, data/_lab/20261226_225524/identity_estate.json, data/_lab/20261228_175937/identity_estate.json, data/_lab/20261228_180053/identity_estate.json, data/_lab/20261228_180151/identity_estate.json, data/_lab/20261226_232249/sandbox_data/identity_estate.json, data/_lab/20261226_224907/sandbox_data/identity_estate.json, data/_lab/20261226_224818/sandbox_data/identity_estate.json, data/_lab/20261226_223846/sandbox_data/identity_estate.json, data/_lab/20261226_223727/sandbox_data/identity_estate.json, data/_lab/20261226_221626/sandbox_data/identity_estate.json, data/_lab/20261226_221459/sandbox_data/identity_estate.json, data/_lab/20261124_180416/sandbox_data/identity_estate.json, data/_lab/20261124_180336/sandbox_data/identity_estate.json, data/_lab/20261124_154838/sandbox_data/identity_estate.json, data/_lab/20261124_154837/sandbox_data/identity_estate.json, data/_lab/20261124_154745_p41028/sandbox_data/identity_estate.json, data/_lab/20261124_154745/sandbox_data/identity_estate.json, data/_lab/20261120_103403/sandbox_data/identity_estate.json, data/_lab/20261120_103305/sandbox_data/identity_estate.json, data/_lab/20261118_170303/sandbox_data/identity_estate.json, data/_lab/20261118_165748/sandbox_data/identity_estate.json, data/_lab/20261118_165642/sandbox_data/identity_estate.json, data/_lab/20261118_165253/sandbox_data/identity_estate.json, data/_lab/20261118_165146/sandbox_data/identity_estate.json, data/_lab/20261118_161657/sandbox_data/identity_estate.json, data/_lab/20261118_161507/sandbox_data/identity_estate.json, data/_lab/20261118_161328/sandbox_data/identity_estate.json, data/_lab/20261115_053558/sandbox_data/identity_estate.json, data/_lab/20261115_053548/sandbox_data/identity_estate.json, data/_lab/20261114_213331/sandbox_data/identity_estate.json, data/_lab/20261114_213222/sandbox_data/identity_estate.json, data/_lab/20261114_190857/sandbox_data/identity_estate.json, data/_lab/20261114_023004/sandbox_data/identity_estate.json, data/_lab/20261114_022854/sandbox_data/identity_estate.json
- [AMBIGUOUS] `provisional_axiom.json` -> candidates: data/_lab/20261209_140111/provisional_axiom.json, data/_lab/20261209_140316/provisional_axiom.json, data/_lab/20261209_141410/provisional_axiom.json, data/_lab/20261211_144516/provisional_axiom.json, data/_lab/20261211_173927/provisional_axiom.json, data/_lab/20261211_173945/provisional_axiom.json, data/_lab/20261216_185619/provisional_axiom.json, data/_lab/20261224_164524/provisional_axiom.json, data/_lab/20261224_164534/provisional_axiom.json, data/_lab/20261224_164548/provisional_axiom.json, data/_lab/20261224_165957/provisional_axiom.json
- [OK] `watershed_shadow.jsonl` -> data/watershed_shadow.jsonl (90373 lines)

### t5_procedural (plans)
**Idea:** ⚪ PARTIAL — Refolds T5 (procedural/skill memory) out of its own isolated use-counter design and into the shared held-claims/CommitmentBelief substrate other plans already converged on, so a skill's proficiency is earned via world- and human-graded evidence rather than raw repetition count; steps 0-3 (ledger, world-procedure ingestion, T5 compile gates, read paths) BUILT and wired 2026-08-22 as core/procedures.py, step 4 waits on the capacity-to-commit ledger.
**Code files:**
- [OK] `core/competence.py`
- [OK] `core/dispatch.py`
- [OK] `core/fieldcraft.py`
- [OK] `core/hands.py`
- [OK] `core/procedures.py`
- [OK] `core/self_efficacy.py`
- [AMBIGUOUS] `orchestrator.py` -> candidates: core/orchestrator.py, data/_lab/J-5740/code/core/orchestrator.py
- [AMBIGUOUS] `study_life.py` -> candidates: core/study_life.py, data/_lab/J-5740/code/core/study_life.py
**Data/evidence files:**
- [AMBIGUOUS] `capability_beliefs.json` -> candidates: data/capability_beliefs.json, data/_trash/20261230/labs/20261031_105621/capability_beliefs.json, data/_trash/20261229/labs/20261030_134626/capability_beliefs.json, data/_trash/20261228/labs/20261029_160832/capability_beliefs.json, data/_trash/20261228/labs/20261029_160945/capability_beliefs.json, data/_trash/20261228/labs/20261029_161202/capability_beliefs.json, data/_trash/20261228/labs/20261029_161240/capability_beliefs.json, data/_trash/20261228/labs/20261029_161318/capability_beliefs.json, data/_trash/20261228/labs/20261029_174014/capability_beliefs.json, data/_trash/20261228/labs/20261029_180914/capability_beliefs.json, data/_trash/20261227/labs/20261028_130749/capability_beliefs.json, data/_trash/20261227/labs/20261028_130846/capability_beliefs.json, data/_trash/20261227/labs/20261028_130926/capability_beliefs.json, data/_trash/20261227/labs/20261028_131022/capability_beliefs.json, data/_trash/20261227/labs/20261028_173308/capability_beliefs.json, data/_trash/20261227/labs/20261028_173644/capability_beliefs.json, data/_trash/20261227/labs/20261028_173740/capability_beliefs.json, data/_trash/20261227/labs/20261028_173818/capability_beliefs.json, data/_state_ring/20261217_234050/capability_beliefs.json, data/_state_ring/20261218_235156/capability_beliefs.json, data/_state_ring/20261219_235955/capability_beliefs.json, data/_state_ring/20261220_235156/capability_beliefs.json, data/_state_ring/20261221_234123/capability_beliefs.json, data/_state_ring/20261222_234542/capability_beliefs.json, data/_state_ring/20261223_234951/capability_beliefs.json, data/_state_ring/20261224_235508/capability_beliefs.json, data/_state_ring/20261225_234309/capability_beliefs.json, data/_state_ring/20261226_234738/capability_beliefs.json, data/_state_ring/20261227_235338/capability_beliefs.json, data/_state_ring/20261228_235959/capability_beliefs.json, data/_state_ring/20261229_194411/capability_beliefs.json, data/_state_ring/20261229_204422/capability_beliefs.json, data/_state_ring/20261229_214432/capability_beliefs.json, data/_state_ring/20261229_224443/capability_beliefs.json, data/_state_ring/20261229_234454/capability_beliefs.json, data/_state_ring/20261230_004505/capability_beliefs.json, data/_state_ring/20261230_014517/capability_beliefs.json, data/_state_ring/20261230_024527/capability_beliefs.json, data/_state_ring/20261230_034538/capability_beliefs.json, data/_state_ring/20261230_044548/capability_beliefs.json, data/_state_ring/20261230_054559/capability_beliefs.json, data/_state_ring/20261230_064608/capability_beliefs.json, data/_state_ring/20261230_074618/capability_beliefs.json, data/_state_ring/20261230_084628/capability_beliefs.json, data/_state_ring/20261230_094639/capability_beliefs.json, data/_state_ring/20261230_104650/capability_beliefs.json, data/_state_ring/20261230_114713/capability_beliefs.json, data/_state_ring/20261230_124725/capability_beliefs.json, data/_state_ring/20261230_134737/capability_beliefs.json, data/_state_ring/20261230_144748/capability_beliefs.json, data/_state_ring/20261230_154759/capability_beliefs.json, data/_state_ring/20261230_164810/capability_beliefs.json, data/_state_ring/20261230_174820/capability_beliefs.json, data/_state_ring/20261230_184834/capability_beliefs.json, data/_state_ring/20261230_194845/capability_beliefs.json, data/_state_ring/20261230_204856/capability_beliefs.json, data/_state_ring/20261230_214910/capability_beliefs.json, data/_state_ring/20261230_224925/capability_beliefs.json, data/_state_ring/20261230_234944/capability_beliefs.json, data/_state_ring/20261231_005008/capability_beliefs.json, data/_state_ring/20261231_015028/capability_beliefs.json, data/_state_ring/20261231_025053/capability_beliefs.json, data/_state_ring/20261231_035113/capability_beliefs.json, data/_state_ring/20261231_045138/capability_beliefs.json, data/_state_ring/20261231_055200/capability_beliefs.json, data/_state_ring/20261231_065227/capability_beliefs.json, data/_state_ring/20261231_075310/capability_beliefs.json, data/_state_ring/20261231_085328/capability_beliefs.json, data/_state_ring/20261231_095357/capability_beliefs.json, data/_state_ring/20261231_105425/capability_beliefs.json, data/_state_ring/20261231_115508/capability_beliefs.json, data/_state_ring/20261231_125521/capability_beliefs.json, data/_state_ring/20261231_135535/capability_beliefs.json, data/_state_ring/20261231_141540/capability_beliefs.json, data/_state_ring/20261231_143544/capability_beliefs.json, data/_state_ring/20261231_145550/capability_beliefs.json, data/_state_ring/20261231_151554/capability_beliefs.json, data/_state_ring/20261231_153558/capability_beliefs.json, data/_state_ring/20261231_155602/capability_beliefs.json, data/_state_ring/20261231_161629/capability_beliefs.json, data/_state_ring/20261231_163633/capability_beliefs.json, data/_state_ring/20261231_170057/capability_beliefs.json, data/_state_ring/20261231_172104/capability_beliefs.json, data/_state_ring/20261231_174107/capability_beliefs.json, data/_state_ring/20261231_180111/capability_beliefs.json, data/_state_ring/20261231_182115/capability_beliefs.json, data/_state_ring/20261231_184120/capability_beliefs.json, data/_state_ring/20261231_190124/capability_beliefs.json, data/_state_ring/20261231_192132/capability_beliefs.json, data/_state_ring/20261231_194135/capability_beliefs.json, data/_state_ring/20261231_200141/capability_beliefs.json, data/_lab/20261105_151615/capability_beliefs.json, data/_lab/20261105_151654/capability_beliefs.json, data/_lab/20261105_151942/capability_beliefs.json, data/_lab/20261105_152019/capability_beliefs.json, data/_lab/20261105_152052/capability_beliefs.json, data/_lab/20261105_152136/capability_beliefs.json, data/_lab/20261105_152210/capability_beliefs.json, data/_lab/20261106_074204/capability_beliefs.json, data/_lab/20261106_074257/capability_beliefs.json, data/_lab/20261107_003205/capability_beliefs.json, data/_lab/20261107_003210/capability_beliefs.json, data/_lab/20261107_003312/capability_beliefs.json, data/_lab/20261107_003403/capability_beliefs.json, data/_lab/20261114_004007/capability_beliefs.json, data/_lab/20261114_004050/capability_beliefs.json, data/_lab/20261114_012536/capability_beliefs.json, data/_lab/20261115_053933/capability_beliefs.json, data/_lab/20261115_054000/capability_beliefs.json, data/_lab/20261115_054038/capability_beliefs.json, data/_lab/20261115_054257/capability_beliefs.json, data/_lab/20261115_054843/capability_beliefs.json, data/_lab/20261115_054920/capability_beliefs.json, data/_lab/20261115_202720/capability_beliefs.json, data/_lab/20261115_203747/capability_beliefs.json, data/_lab/20261116_164908/capability_beliefs.json, data/_lab/20261116_164949/capability_beliefs.json, data/_lab/20261117_165748/capability_beliefs.json, data/_lab/20261117_183755/capability_beliefs.json, data/_lab/20261117_183847/capability_beliefs.json, data/_lab/20261118_164648/capability_beliefs.json, data/_lab/20261118_164837/capability_beliefs.json, data/_lab/20261118_165304/capability_beliefs.json, data/_lab/20261118_165309/capability_beliefs.json, data/_lab/20261118_165400/capability_beliefs.json, data/_lab/20261118_165842/capability_beliefs.json, data/_lab/20261118_170048/capability_beliefs.json, data/_lab/20261118_170054/capability_beliefs.json, data/_lab/20261118_170149/capability_beliefs.json, data/_lab/20261118_174330/capability_beliefs.json, data/_lab/20261118_174338/capability_beliefs.json, data/_lab/20261118_174438/capability_beliefs.json, data/_lab/20261118_174444/capability_beliefs.json, data/_lab/20261118_174452/capability_beliefs.json, data/_lab/20261121_032517/capability_beliefs.json, data/_lab/20261121_032917/capability_beliefs.json, data/_lab/20261121_033050/capability_beliefs.json, data/_lab/20261121_033154/capability_beliefs.json, data/_lab/20261121_033259/capability_beliefs.json, data/_lab/20261121_033340/capability_beliefs.json, data/_lab/20261121_034121/capability_beliefs.json, data/_lab/20261121_155437/capability_beliefs.json, data/_lab/20261124_155506/capability_beliefs.json, data/_lab/20261124_155506_p41296/capability_beliefs.json, data/_lab/20261124_155548/capability_beliefs.json, data/_lab/20261124_155548_p27228/capability_beliefs.json, data/_lab/20261124_155553/capability_beliefs.json, data/_lab/20261124_155553_p27812/capability_beliefs.json, data/_lab/20261124_155827/capability_beliefs.json, data/_lab/20261124_155827_p38424/capability_beliefs.json, data/_lab/20261124_180703/capability_beliefs.json, data/_lab/20261124_180710/capability_beliefs.json, data/_lab/20261124_180716/capability_beliefs.json, data/_lab/20261124_180824/capability_beliefs.json, data/_lab/20261124_181002/capability_beliefs.json, data/_lab/20261124_181021/capability_beliefs.json, data/_lab/20261126_230322/capability_beliefs.json, data/_lab/20261128_235504/capability_beliefs.json, data/_lab/20261129_000427/capability_beliefs.json, data/_lab/20261209_152522/capability_beliefs.json, data/_lab/20261209_152535/capability_beliefs.json, data/_lab/20261209_152611/capability_beliefs.json, data/_lab/20261209_152646/capability_beliefs.json, data/_lab/20261209_162632/capability_beliefs.json, data/_lab/20261209_162728/capability_beliefs.json, data/_lab/20261209_162734/capability_beliefs.json, data/_lab/20261209_162736/capability_beliefs.json, data/_lab/20261218_172207/capability_beliefs.json, data/_lab/20261218_172252/capability_beliefs.json, data/_lab/20261218_172903/capability_beliefs.json, data/_lab/20261218_172951/capability_beliefs.json, data/_lab/20261218_173043/capability_beliefs.json, data/_lab/20261218_173128/capability_beliefs.json, data/_lab/20261218_173215/capability_beliefs.json, data/_lab/20261218_173300/capability_beliefs.json, data/_lab/20261218_173348/capability_beliefs.json, data/_lab/20261219_225618/capability_beliefs.json, data/_lab/20261225_224002/capability_beliefs.json, data/_lab/20261226_221851/capability_beliefs.json, data/_lab/20261226_221922/capability_beliefs.json, data/_lab/20261226_222005_p20684/capability_beliefs.json, data/_lab/20261226_222857/capability_beliefs.json, data/_lab/20261226_222943/capability_beliefs.json, data/_lab/20261226_223328/capability_beliefs.json, data/_lab/20261226_223418_p23528/capability_beliefs.json, data/_lab/20261226_223913/capability_beliefs.json, data/_lab/20261226_225318/capability_beliefs.json, data/_lab/20261226_225402/capability_beliefs.json, data/_lab/20261226_225510/capability_beliefs.json, data/_lab/20261231_171730/capability_beliefs.json, data/_lab/20261231_171909/capability_beliefs.json, data/_lab/20261231_172136/capability_beliefs.json, data/_lab/20261231_172238/capability_beliefs.json, data/_lab/20261231_172517/capability_beliefs.json, data/_lab/20261231_172650/capability_beliefs.json, data/_lab/20261231_173116/capability_beliefs.json, data/_lab/20261231_173303/capability_beliefs.json, data/_lab/20261226_224907/sandbox_data/capability_beliefs.json, data/_lab/20261226_223727/sandbox_data/capability_beliefs.json, data/_lab/20261226_221626/sandbox_data/capability_beliefs.json, data/_lab/20261124_180416/sandbox_data/capability_beliefs.json, data/_lab/20261124_154838/sandbox_data/capability_beliefs.json, data/_lab/20261124_154837/sandbox_data/capability_beliefs.json, data/_lab/20261120_103403/sandbox_data/capability_beliefs.json, data/_lab/20261118_170303/sandbox_data/capability_beliefs.json, data/_lab/20261118_165748/sandbox_data/capability_beliefs.json, data/_lab/20261118_165253/sandbox_data/capability_beliefs.json, data/_lab/20261118_161657/sandbox_data/capability_beliefs.json, data/_lab/20261118_161507/sandbox_data/capability_beliefs.json, data/_lab/20261115_053548/sandbox_data/capability_beliefs.json, data/_lab/20261114_213331/sandbox_data/capability_beliefs.json, data/_lab/20261114_023004/sandbox_data/capability_beliefs.json
- [OK] `data/procedures_log.jsonl` -> data/procedures_log.jsonl (1256 lines)
- [AMBIGUOUS] `procedures.json` -> candidates: data/procedures.json, data/_trash/20261228/labs/20261029_160832/procedures.json, data/_trash/20261228/labs/20261029_160945/procedures.json, data/_trash/20261228/labs/20261029_161202/procedures.json, data/_trash/20261228/labs/20261029_161240/procedures.json, data/_trash/20261228/labs/20261029_161318/procedures.json, data/_trash/20261228/labs/20261029_174014/procedures.json, data/_trash/20261228/labs/20261029_180914/procedures.json, data/_trash/20261227/labs/20261028_130358/procedures.json, data/_trash/20261227/labs/20261028_130506/procedures.json, data/_trash/20261227/labs/20261028_130749/procedures.json, data/_trash/20261227/labs/20261028_130846/procedures.json, data/_trash/20261227/labs/20261028_130926/procedures.json, data/_trash/20261227/labs/20261028_131022/procedures.json, data/_trash/20261227/labs/20261028_173308/procedures.json, data/_trash/20261227/labs/20261028_173644/procedures.json, data/_trash/20261227/labs/20261028_173740/procedures.json, data/_trash/20261227/labs/20261028_173818/procedures.json, data/_trash/20261227/boot_backups/state_20261211_213028/procedures.json, data/_trash/20261227/boot_backups/state_20261213_115817/procedures.json, data/_state_ring/20261217_234050/procedures.json, data/_state_ring/20261218_235156/procedures.json, data/_state_ring/20261219_235955/procedures.json, data/_state_ring/20261220_235156/procedures.json, data/_state_ring/20261221_234123/procedures.json, data/_state_ring/20261222_234542/procedures.json, data/_state_ring/20261223_234951/procedures.json, data/_state_ring/20261224_235508/procedures.json, data/_state_ring/20261225_234309/procedures.json, data/_state_ring/20261226_234738/procedures.json, data/_state_ring/20261227_235338/procedures.json, data/_state_ring/20261228_235959/procedures.json, data/_state_ring/20261229_194411/procedures.json, data/_state_ring/20261229_204422/procedures.json, data/_state_ring/20261229_214432/procedures.json, data/_state_ring/20261229_224443/procedures.json, data/_state_ring/20261229_234454/procedures.json, data/_state_ring/20261230_004505/procedures.json, data/_state_ring/20261230_014517/procedures.json, data/_state_ring/20261230_024527/procedures.json, data/_state_ring/20261230_034538/procedures.json, data/_state_ring/20261230_044548/procedures.json, data/_state_ring/20261230_054559/procedures.json, data/_state_ring/20261230_064608/procedures.json, data/_state_ring/20261230_074618/procedures.json, data/_state_ring/20261230_084628/procedures.json, data/_state_ring/20261230_094639/procedures.json, data/_state_ring/20261230_104650/procedures.json, data/_state_ring/20261230_114713/procedures.json, data/_state_ring/20261230_124725/procedures.json, data/_state_ring/20261230_134737/procedures.json, data/_state_ring/20261230_144748/procedures.json, data/_state_ring/20261230_154759/procedures.json, data/_state_ring/20261230_164810/procedures.json, data/_state_ring/20261230_174820/procedures.json, data/_state_ring/20261230_184834/procedures.json, data/_state_ring/20261230_194845/procedures.json, data/_state_ring/20261230_204856/procedures.json, data/_state_ring/20261230_214910/procedures.json, data/_state_ring/20261230_224925/procedures.json, data/_state_ring/20261230_234944/procedures.json, data/_state_ring/20261231_005008/procedures.json, data/_state_ring/20261231_015028/procedures.json, data/_state_ring/20261231_025053/procedures.json, data/_state_ring/20261231_035113/procedures.json, data/_state_ring/20261231_045138/procedures.json, data/_state_ring/20261231_055200/procedures.json, data/_state_ring/20261231_065227/procedures.json, data/_state_ring/20261231_075310/procedures.json, data/_state_ring/20261231_085328/procedures.json, data/_state_ring/20261231_095357/procedures.json, data/_state_ring/20261231_105425/procedures.json, data/_state_ring/20261231_115508/procedures.json, data/_state_ring/20261231_125521/procedures.json, data/_state_ring/20261231_135535/procedures.json, data/_state_ring/20261231_141540/procedures.json, data/_state_ring/20261231_143544/procedures.json, data/_state_ring/20261231_145550/procedures.json, data/_state_ring/20261231_151554/procedures.json, data/_state_ring/20261231_153558/procedures.json, data/_state_ring/20261231_155602/procedures.json, data/_state_ring/20261231_161629/procedures.json, data/_state_ring/20261231_163633/procedures.json, data/_state_ring/20261231_170057/procedures.json, data/_state_ring/20261231_172104/procedures.json, data/_state_ring/20261231_174107/procedures.json, data/_state_ring/20261231_180111/procedures.json, data/_state_ring/20261231_182115/procedures.json, data/_state_ring/20261231_184120/procedures.json, data/_state_ring/20261231_190124/procedures.json, data/_state_ring/20261231_192132/procedures.json, data/_state_ring/20261231_194135/procedures.json, data/_state_ring/20261231_200141/procedures.json, data/_lab/20261105_151615/procedures.json, data/_lab/20261105_151654/procedures.json, data/_lab/20261105_151942/procedures.json, data/_lab/20261114_012536/procedures.json, data/_lab/20261115_053933/procedures.json, data/_lab/20261115_054038/procedures.json, data/_lab/20261115_054920/procedures.json, data/_lab/20261118_164620/procedures.json, data/_lab/20261118_164648/procedures.json, data/_lab/20261118_165309/procedures.json, data/_lab/20261118_170054/procedures.json, data/_lab/20261124_155548/procedures.json, data/_lab/20261124_155548_p27228/procedures.json, data/_lab/20261124_155553/procedures.json, data/_lab/20261124_155553_p27812/procedures.json, data/_lab/20261124_180710/procedures.json, data/_lab/20261124_180716/procedures.json, data/_lab/20261124_181002/procedures.json, data/_lab/20261218_172207/procedures.json, data/_lab/20261218_172252/procedures.json, data/_lab/20261218_172903/procedures.json, data/_lab/20261218_172951/procedures.json, data/_lab/20261218_173043/procedures.json, data/_lab/20261218_173128/procedures.json, data/_lab/20261218_173215/procedures.json, data/_lab/20261218_173300/procedures.json, data/_lab/20261218_173348/procedures.json, data/_lab/20261219_012343/procedures.json, data/_lab/20261219_012344/procedures.json, data/_lab/20261226_221851/procedures.json, data/_lab/20261226_221922/procedures.json, data/_lab/20261226_222857/procedures.json, data/_lab/20261226_223328/procedures.json, data/_lab/20261226_223913/procedures.json, data/_lab/20261226_225318/procedures.json, data/_lab/20261226_225402/procedures.json, data/_lab/20261231_171730/procedures.json, data/_lab/20261231_171909/procedures.json, data/_lab/20261231_172136/procedures.json, data/_lab/20261231_172238/procedures.json, data/_lab/20261231_172517/procedures.json, data/_lab/20261231_172650/procedures.json, data/_lab/20261231_173116/procedures.json, data/_lab/20261231_173303/procedures.json

### the_consciousness_program (plans)
**Idea:** Nascence — THE CONSCIOUSNESS PROGRAM, PARTIAL/MIXED (2026-08-29): 08-20 audit scored every organ against the plan's OWN kill-rule and found the keystone (protoself/homeostasis) Half-REFUTED, world_model n.s., moments write-only. Mineness is a confirmed win; AST-1 is now half-redesigned (D-0065/J-0339, 2026-08-29: bandwidth arm real, fixation arm still not). Founder decision still needed on redesign-or-retire for the keystone, pending 3-5 more days of post-restart data.
**Code files:**
- [OK] `core/arousal.py`
- [OK] `core/attention_schema_loop.py`
- [OK] `core/homeostasis.py`
- [OK] `core/mineness.py`
- [OK] `core/moment.py`
- [MISSING] `core/reentry.py`
- [OK] `core/world_model.py`
- [OK] `scripts/ast1_reaudit.py`
**Data/evidence files:**
- [OK] `data/ast_loop_shadow.jsonl` -> data/ast_loop_shadow.jsonl (3354 lines)

### train_split_merge (plans)
**Idea:** PARTIAL: gives the Idle Line's thought-trains IDs, then a fork-at-would-be-close / prove(Lane 1)-vs-disprove(Lane 2, one claim only) / merge-typed-cargo mechanism so a thought earns 'open' by producing genuine disagreement instead of needing the model to self-report unresolved — Step 1 (train IDs) shipped 2026-08-22, Step 2 (fork/merge) designed but not built.
**Code files:**
- [OK] `core/cargo_types.py`
- [OK] `core/stream_topic_habituation.py`
- [OK] `core/theme_recurrence.py`
- [OK] `core/trains.py`
- [OK] `nodes/inner_monologue_node.py`
- [OK] `scripts/du_pulse.py`
- [OK] `scripts/train_state_invitro.py`
- [AMBIGUOUS] `subconscious_node.py` -> candidates: nodes/subconscious_node.py, data/_lab/J-5740/code/nodes/subconscious_node.py
**Data/evidence files:**
- [OK] `data/coupling_rides.jsonl` -> data/coupling_rides.jsonl (402448 lines)
- [OK] `data/trains_log.jsonl` -> data/trains_log.jsonl (36726 lines)
- [OK] `monologue_log.jsonl` -> data/monologue_log.jsonl (108171 lines)
- [OK] `train_length_log.jsonl` -> data/train_length_log.jsonl (23245 lines)
- [AMBIGUOUS] `train_state_log.jsonl` -> candidates: data/train_state_log.jsonl, data/_trash/20261227/boot_backups/state_20261211_213028/train_state_log.jsonl, data/_trash/20261227/boot_backups/state_20261213_115817/train_state_log.jsonl, data/_state_ring/20261217_234050/train_state_log.jsonl, data/_state_ring/20261218_235156/train_state_log.jsonl, data/_state_ring/20261219_235955/train_state_log.jsonl, data/_state_ring/20261220_235156/train_state_log.jsonl, data/_state_ring/20261221_234123/train_state_log.jsonl, data/_state_ring/20261222_234542/train_state_log.jsonl, data/_state_ring/20261223_234951/train_state_log.jsonl, data/_state_ring/20261224_235508/train_state_log.jsonl, data/_state_ring/20261225_234309/train_state_log.jsonl, data/_state_ring/20261226_234738/train_state_log.jsonl, data/_state_ring/20261227_235338/train_state_log.jsonl, data/_state_ring/20261228_235959/train_state_log.jsonl, data/_state_ring/20261229_194411/train_state_log.jsonl, data/_state_ring/20261229_204422/train_state_log.jsonl, data/_state_ring/20261229_214432/train_state_log.jsonl, data/_state_ring/20261229_224443/train_state_log.jsonl, data/_state_ring/20261229_234454/train_state_log.jsonl, data/_state_ring/20261230_004505/train_state_log.jsonl, data/_state_ring/20261230_014517/train_state_log.jsonl, data/_state_ring/20261230_024527/train_state_log.jsonl, data/_state_ring/20261230_034538/train_state_log.jsonl, data/_state_ring/20261230_044548/train_state_log.jsonl, data/_state_ring/20261230_054559/train_state_log.jsonl, data/_state_ring/20261230_064608/train_state_log.jsonl, data/_state_ring/20261230_074618/train_state_log.jsonl, data/_state_ring/20261230_084628/train_state_log.jsonl, data/_state_ring/20261230_094639/train_state_log.jsonl, data/_state_ring/20261230_104650/train_state_log.jsonl, data/_state_ring/20261230_114713/train_state_log.jsonl, data/_state_ring/20261230_124725/train_state_log.jsonl, data/_state_ring/20261230_134737/train_state_log.jsonl, data/_state_ring/20261230_144748/train_state_log.jsonl, data/_state_ring/20261230_154759/train_state_log.jsonl, data/_state_ring/20261230_164810/train_state_log.jsonl, data/_state_ring/20261230_174820/train_state_log.jsonl, data/_state_ring/20261230_184834/train_state_log.jsonl, data/_state_ring/20261230_194845/train_state_log.jsonl, data/_state_ring/20261230_204856/train_state_log.jsonl, data/_state_ring/20261230_214910/train_state_log.jsonl, data/_state_ring/20261230_224925/train_state_log.jsonl, data/_state_ring/20261230_234944/train_state_log.jsonl, data/_state_ring/20261231_005008/train_state_log.jsonl, data/_state_ring/20261231_015028/train_state_log.jsonl, data/_state_ring/20261231_025053/train_state_log.jsonl, data/_state_ring/20261231_035113/train_state_log.jsonl, data/_state_ring/20261231_045138/train_state_log.jsonl, data/_state_ring/20261231_055200/train_state_log.jsonl, data/_state_ring/20261231_065227/train_state_log.jsonl, data/_state_ring/20261231_075310/train_state_log.jsonl, data/_state_ring/20261231_085328/train_state_log.jsonl, data/_state_ring/20261231_095357/train_state_log.jsonl, data/_state_ring/20261231_105425/train_state_log.jsonl, data/_state_ring/20261231_115508/train_state_log.jsonl, data/_state_ring/20261231_125521/train_state_log.jsonl, data/_state_ring/20261231_135535/train_state_log.jsonl, data/_state_ring/20261231_141540/train_state_log.jsonl, data/_state_ring/20261231_143544/train_state_log.jsonl, data/_state_ring/20261231_145550/train_state_log.jsonl, data/_state_ring/20261231_151554/train_state_log.jsonl, data/_state_ring/20261231_153558/train_state_log.jsonl, data/_state_ring/20261231_155602/train_state_log.jsonl, data/_state_ring/20261231_161629/train_state_log.jsonl, data/_state_ring/20261231_163633/train_state_log.jsonl, data/_state_ring/20261231_170057/train_state_log.jsonl, data/_state_ring/20261231_172104/train_state_log.jsonl, data/_state_ring/20261231_174107/train_state_log.jsonl, data/_state_ring/20261231_180111/train_state_log.jsonl, data/_state_ring/20261231_182115/train_state_log.jsonl, data/_state_ring/20261231_184120/train_state_log.jsonl, data/_state_ring/20261231_190124/train_state_log.jsonl, data/_state_ring/20261231_192132/train_state_log.jsonl, data/_state_ring/20261231_194135/train_state_log.jsonl, data/_state_ring/20261231_200141/train_state_log.jsonl

### transport_manager (plans)
**Idea:** Nascence — TRANSPORT MANAGER (salience dispatcher, docs/plans/transport_manager.md) + TRAIN/COURIER CARGO IDS (docs/completed/train_courier_cargo_ids.md): read 2026-09-27 — dispatcher level-triggered (saturated 3 weeks, then silent), 36 life lines dead from a December-2026 timestamp leak, cargo taxonomy write-only; D-0294/D-0295 open.
**Code files:**
- [OK] `core/felt_recall.py`
- [OK] `core/transport_cause_shadow.py`
- [OK] `core/transport_manager.py`
- [OK] `core/transport_nudge_shadow.py`
- [OK] `scripts/_test_transport_manager.py`
**Data/evidence files:**
- [OK] `data/transport_shadow.jsonl` -> data/transport_shadow.jsonl (72991 lines)

### web_hand (plans)
**Idea:** BUILT 2026-11-16, restart-gated - the web hand: Du looks things up himself via family `lookup` (Wikipedia first, DuckDuckGo web second, separate flag). Plan docs/staged/web_hand.md, J-3843/J-4066, D-0788.
**Code files:**
- [OK] `core/actions.py`
- [OK] `core/composition.py`
- [OK] `core/dispatch.py`
- [OK] `core/hands.py`
- [OK] `core/moment.py`
- [OK] `core/schema.py`
- [OK] `core/web_hand.py`
- [OK] `core/web_research.py`
- [OK] `nodes/curiosity_node.py`
- [OK] `nodes/inner_monologue_node.py`
- [OK] `scripts/_test_J3188_own_answer_label.py`
- [OK] `scripts/_test_web_hand_J3843.py`
- [OK] `scripts/test_composition_bank.py`
**Data/evidence files:**
- [OK] `data/curiosity_log.jsonl` -> data/curiosity_log.jsonl (4724 lines)
- [OK] `data/frontier.json` -> data/frontier.json (7520318B)
- [OK] `data/lookup_log.jsonl` -> data/lookup_log.jsonl (3 lines)
- [OK] `hands_trace.jsonl` -> data/hands_trace.jsonl (83107 lines)
- [MISSING] `web_lookup_log.jsonl`

### wood_upgrade (plans)
**Idea:** Turns the little wood from a static scene (an infinite gather hand, a never-emptying deadfall, no state but last_event) into a living place with a named oak's seasonal clock, three hidden natives earned by seeing-then-reading, a depletable deadfall stock, a spring/stream, glow-worms, fungi, a nesting kereru, and real woodworking (axe/saw/whetstone/lean-to/woodpile) — built and simulation-verified the same day, 2026-08-22; 🟢 LIVE (deeds) per the plan doc's own Status line, restart-gate caveat resolved (synced 2026-09-02).
**Code files:**
- [OK] `core/locomotion.py`
- [OK] `core/wood_life.py`
- [AMBIGUOUS] `dispatch.py` -> candidates: core/dispatch.py, data/_lab/J-5740/code/core/dispatch.py
- [AMBIGUOUS] `experienced_tuple.py` -> candidates: core/experienced_tuple.py, data/_lab/J-5740/code/core/experienced_tuple.py
- [AMBIGUOUS] `garden.py` -> candidates: core/garden.py, data/_lab/J-5740/code/core/garden.py
- [OK] `scripts/_test_wood_life_grammar_derivation.py`
- [AMBIGUOUS] `sensorium.py` -> candidates: core/sensorium.py, data/_lab/J-5740/code/core/sensorium.py
- [AMBIGUOUS] `soundscape.py` -> candidates: core/soundscape.py, data/_lab/J-5740/code/core/soundscape.py
- [AMBIGUOUS] `study_note.py` -> candidates: core/study_note.py, data/_lab/J-5740/code/core/study_note.py
**Data/evidence files:**
- [OK] `data/garden_events.jsonl` -> data/garden_events.jsonl (1016 lines)
- [OK] `data/garden_ledger.jsonl` -> data/garden_ledger.jsonl (103 lines)
- [OK] `data/wood_events.jsonl` -> data/wood_events.jsonl (17 lines)
- [OK] `data/wood_ledger.jsonl` -> data/wood_ledger.jsonl (18 lines)
- [OK] `data/wood_life.json` -> data/wood_life.json (2033B)
- [OK] `data/world_geometry/wood.json` -> data/world_geometry/wood.json (5426B)

### affect_drives_item_c_somatic_note (staged)
**Idea:** Item C of the affect/drives plan: a rare, threshold-gated body-state line (drowsy or strained band) in the idle-thought seed, folding drowsiness_phase section 2. Shadow logger built 2026-11-18 (J-4405); live flag SOMATIC_NOTE not built, awaiting about 2 days of shadow rows and a founder go.
**Code files:**
- [OK] `core/phrasing.py`
- [OK] `core/somatic.py`
- [OK] `core/somatic_note.py`
- [OK] `nodes/inner_monologue_node.py`
**Data/evidence files:**
- [OK] `data/somatic_note_shadow.jsonl` -> data/somatic_note_shadow.jsonl (37 lines)

### affect_drives_item_d_satisfaction_normalisation (staged)
**Idea:** 🔵 Affect Drives Item D redesign: shadow-only windowed satisfaction normalisation, staged and held for founder go-ahead (J-4315, F-5088)
**Code files:**
- [OK] `nodes/subconscious_node.py`
**Data/evidence files:**
- [OK] `data/letter_store/status_events.jsonl` -> data/letter_store/status_events.jsonl (481 lines)
- [OK] `data/satisfaction_log.jsonl` -> data/satisfaction_log.jsonl (215338 lines)
- [OK] `data/satisfaction_norm_shadow.jsonl` -> data/satisfaction_norm_shadow.jsonl (1308 lines)
- [OK] `data/satisfaction_pursuit_shadow.jsonl` -> data/satisfaction_pursuit_shadow.jsonl (266 lines)

### affect_drives_item_e_labeling_accessibility (staged)
**Idea:** Item E of the affect/drives plan: when Du genuinely names a present negative feeling, store his own words as a recallable fragment so later thought can meet it. Staged design only; blocked on the Phase-0 detector false-positive review and a founder decide.
**Code files:**
- [OK] `core/affect_labeling.py`
- [OK] `core/schema.py`
**Data/evidence files:**
- [OK] `data/affect_label_would_store.jsonl` -> data/affect_label_would_store.jsonl (7 lines)
- [OK] `data/affect_labeling_log.jsonl` -> data/affect_labeling_log.jsonl (32 lines)

### affect_drives_item_g_va_steering (staged)
**Idea:** Item G of affect/drives (valence-congruence term in retrieval): sub-path 2 PARKED by D-1555 (2026-12-14), flag off, rows kept; activation steering ruled NO (D-0862).
**Code files:**
- [OK] `core/memory/store.py`
- [OK] `core/valence_rank_shadow.py`
**Data/evidence files:**
- [OK] `data/valence_rank_shadow.jsonl` -> data/valence_rank_shadow.jsonl (1523 lines)

### ambiguity_window (staged)
**Idea:** Ambiguity Window (I-0099, 2026-10-19) — a short deterministic lookback (last sentences, Du's recent actions, Travis's last message) that settles anaphora like 'I plant them now'; DESIGNED, nothing coded
**Code files:**
- [OK] `core/ambiguity_window.py`
- [OK] `core/conversational_action.py`
**Data/evidence files:**
- [OK] `data/conversational_action_log.jsonl` -> data/conversational_action_log.jsonl (150 lines)
- [OK] `data/hands_trace.jsonl` -> data/hands_trace.jsonl (83107 lines)

### arousal_carried_affect_build (staged)
**Idea:** Arousal into carried affect (11-26) — shadow-first build plan under D-1021 A; step 1 shadow value with 40-cycle ceiling built (J-5029), restart-gated; flag AFFECT_SOURCE_AROUSAL stays False
_No code/data files referenced — pure design/research doc._

### arrival_hook (staged)
**Idea:** Arrival hook (12-09): new material matched against Du's open questions and claims; night stage built, record only, default off
**Code files:**
- [OK] `core/arrival_hook.py`
- [OK] `core/follow_line.py`
- [OK] `core/night_arrivals.py`
- [OK] `core/reading.py`
- [OK] `core/study_note.py`
- [OK] `docs/lab/J-5866_night_arrivals_v2_replay.py`
- [OK] `nodes/inner_monologue_node.py`
**Data/evidence files:**
- [MISSING] `_index.json`
- [OK] `data/arrival_links.jsonl` -> data/arrival_links.jsonl (5269 lines)
- [OK] `data/arrivals_pending.jsonl` -> data/arrivals_pending.jsonl (1286 lines)
- [OK] `data/frontier.json` -> data/frontier.json (7520318B)
- [OK] `data/frontier_archive.json` -> data/frontier_archive.json (30275673B)
- [OK] `data/night_arrivals_shadow.jsonl` -> data/night_arrivals_shadow.jsonl (37 lines)
- [OK] `data/night_arrivals_state.json` -> data/night_arrivals_state.json (1667B)

### ask_back_live_trial (staged)
**Idea:** Ask-back live trial plan (12-11, D-1417): reworded ASK_SYSTEM, switch ask_back 14 days; draft awaiting founder agreement
**Code files:**
- [OK] `docs/lab/J-5798_replay_v2.py`
- [OK] `nodes/idle_thought/after_thought_ask_back.py`
- [OK] `scripts/_test_J-5408_ask_back.py`
**Data/evidence files:**
- [MISSING] `data/ask_back.jsonl`
- [OK] `data/deed_records.jsonl` -> data/deed_records.jsonl (2042 lines)

### ask_for_the_missing_argument (staged)
**Idea:** Asking for the missing argument (staged 12-19, designed, nothing built): when a wish lacks who, where, what or which, a part of me asks in first person
**Data/evidence files:**
- [MISSING] `data/ask_back.jsonl`
- [MISSING] `data/ask_slot.jsonl`
- [OK] `data/hands_trace.jsonl` -> data/hands_trace.jsonl (83107 lines)

### ask_what (staged)
**Idea:** Ask-what (I-0242): a part of Du asks one question when a will has no object; A0 recorder built and on; DEFERRED 12-24 (J-6379)
**Code files:**
- [OK] `core/literal_will.py`
- [OK] `core/missing_object_flags.py`
- [OK] `nodes/idle_thought/after_thought_ask_back.py`
**Data/evidence files:**
- [MISSING] `data/ask_back.jsonl`
- [OK] `data/ask_what_shadow.jsonl` -> data/ask_what_shadow.jsonl (1319 lines)
- [OK] `data/flow_switches.json` -> data/flow_switches.json (3240B)

### bossyboots_hand (staged)
**Idea:** BossyBoots errand hand (12-18, T-0247): Travis types an errand, it is done in Du's synced copy and Du knows he did it; built, not running
**Code files:**
- [OK] `core/actions.py`
- [OK] `core/conversational_action.py`
- [MISSING] `core/device_sync.py`
- [OK] `core/dispatch.py`
- [OK] `core/errand_hand.py`
- [OK] `core/memory/store.py`
- [OK] `core/wandering.py`
- [OK] `core/web_hand.py`
- [OK] `scripts/du_composer.py`
- [OK] `scripts/run_nascence.py`
**Data/evidence files:**
- [MISSING] `data/errand_log.jsonl`

### cat_dux1_subject (staged)
**Idea:** The cat as the first DuX1-first subject (12-02): entity key, from_vol, door questions, Ember mark built in lab (J-5404); Ember rows ruled cold plus hidden (D-1248), check after restart
**Code files:**
- [AMBIGUOUS] `cat_call.py` -> candidates: core/cat_call.py, data/_lab/J-5740/code/core/cat_call.py
- [AMBIGUOUS] `cat_content.py` -> candidates: core/cat_content.py, data/_lab/J-5740/code/core/cat_content.py
- [AMBIGUOUS] `cat_ears.py` -> candidates: core/cat_ears.py, data/_lab/J-5740/code/core/cat_ears.py
- [AMBIGUOUS] `cat_harm.py` -> candidates: core/cat_harm.py, data/_lab/J-5740/code/core/cat_harm.py
- [AMBIGUOUS] `cat_hole.py` -> candidates: core/cat_hole.py, data/_lab/J-5740/code/core/cat_hole.py
- [AMBIGUOUS] `cat_loop.py` -> candidates: core/cat_loop.py, data/_lab/J-5740/code/core/cat_loop.py
- [AMBIGUOUS] `cat_referent.py` -> candidates: core/cat_referent.py, data/_lab/J-5740/code/core/cat_referent.py
- [AMBIGUOUS] `cat_sounds.py` -> candidates: core/cat_sounds.py, data/_lab/J-5740/code/core/cat_sounds.py
- [AMBIGUOUS] `cat_tom.py` -> candidates: core/cat_tom.py, data/_lab/J-5740/code/core/cat_tom.py
- [OK] `core/cat.py`
- [OK] `core/sensorium.py`
**Data/evidence files:**
- [AMBIGUOUS] `cat_tom_state.json` -> candidates: data/cat_tom_state.json, data/_state_ring/20261217_234050/cat_tom_state.json, data/_state_ring/20261218_235156/cat_tom_state.json, data/_state_ring/20261219_235955/cat_tom_state.json, data/_state_ring/20261220_235156/cat_tom_state.json, data/_state_ring/20261221_234123/cat_tom_state.json, data/_state_ring/20261222_234542/cat_tom_state.json, data/_state_ring/20261223_234951/cat_tom_state.json, data/_state_ring/20261224_235508/cat_tom_state.json, data/_state_ring/20261225_234309/cat_tom_state.json, data/_state_ring/20261226_234738/cat_tom_state.json, data/_state_ring/20261227_235338/cat_tom_state.json, data/_state_ring/20261228_235959/cat_tom_state.json, data/_state_ring/20261229_194411/cat_tom_state.json, data/_state_ring/20261229_204422/cat_tom_state.json, data/_state_ring/20261229_214432/cat_tom_state.json, data/_state_ring/20261229_224443/cat_tom_state.json, data/_state_ring/20261229_234454/cat_tom_state.json, data/_state_ring/20261230_004505/cat_tom_state.json, data/_state_ring/20261230_014517/cat_tom_state.json, data/_state_ring/20261230_024527/cat_tom_state.json, data/_state_ring/20261230_034538/cat_tom_state.json, data/_state_ring/20261230_044548/cat_tom_state.json, data/_state_ring/20261230_054559/cat_tom_state.json, data/_state_ring/20261230_064608/cat_tom_state.json, data/_state_ring/20261230_074618/cat_tom_state.json, data/_state_ring/20261230_084628/cat_tom_state.json, data/_state_ring/20261230_094639/cat_tom_state.json, data/_state_ring/20261230_104650/cat_tom_state.json, data/_state_ring/20261230_114713/cat_tom_state.json, data/_state_ring/20261230_124725/cat_tom_state.json, data/_state_ring/20261230_134737/cat_tom_state.json, data/_state_ring/20261230_144748/cat_tom_state.json, data/_state_ring/20261230_154759/cat_tom_state.json, data/_state_ring/20261230_164810/cat_tom_state.json, data/_state_ring/20261230_174820/cat_tom_state.json, data/_state_ring/20261230_184834/cat_tom_state.json, data/_state_ring/20261230_194845/cat_tom_state.json, data/_state_ring/20261230_204856/cat_tom_state.json, data/_state_ring/20261230_214910/cat_tom_state.json, data/_state_ring/20261230_224925/cat_tom_state.json, data/_state_ring/20261230_234944/cat_tom_state.json, data/_state_ring/20261231_005008/cat_tom_state.json, data/_state_ring/20261231_015028/cat_tom_state.json, data/_state_ring/20261231_025053/cat_tom_state.json, data/_state_ring/20261231_035113/cat_tom_state.json, data/_state_ring/20261231_045138/cat_tom_state.json, data/_state_ring/20261231_055200/cat_tom_state.json, data/_state_ring/20261231_065227/cat_tom_state.json, data/_state_ring/20261231_075310/cat_tom_state.json, data/_state_ring/20261231_085328/cat_tom_state.json, data/_state_ring/20261231_095357/cat_tom_state.json, data/_state_ring/20261231_105425/cat_tom_state.json, data/_state_ring/20261231_115508/cat_tom_state.json, data/_state_ring/20261231_125521/cat_tom_state.json, data/_state_ring/20261231_135535/cat_tom_state.json, data/_state_ring/20261231_141540/cat_tom_state.json, data/_state_ring/20261231_143544/cat_tom_state.json, data/_state_ring/20261231_145550/cat_tom_state.json, data/_state_ring/20261231_151554/cat_tom_state.json, data/_state_ring/20261231_153558/cat_tom_state.json, data/_state_ring/20261231_155602/cat_tom_state.json, data/_state_ring/20261231_161629/cat_tom_state.json, data/_state_ring/20261231_163633/cat_tom_state.json, data/_state_ring/20261231_170057/cat_tom_state.json, data/_state_ring/20261231_172104/cat_tom_state.json, data/_state_ring/20261231_174107/cat_tom_state.json, data/_state_ring/20261231_180111/cat_tom_state.json, data/_state_ring/20261231_182115/cat_tom_state.json, data/_state_ring/20261231_184120/cat_tom_state.json, data/_state_ring/20261231_190124/cat_tom_state.json, data/_state_ring/20261231_192132/cat_tom_state.json, data/_state_ring/20261231_194135/cat_tom_state.json, data/_state_ring/20261231_200141/cat_tom_state.json
- [OK] `data/cat_state.json` -> data/cat_state.json (22966B)

### cat_hole (staged)
**Idea:** Staged plan (J-4656, 2026-11-21) for a hidden gap under the study cupboard that lets the cat in/out with the door shut; DEFERRED (D-1697), Phase 0 done and Phase 1 shadow built, cat_hole_live off
**Code files:**
- [AMBIGUOUS] `_test_J-2934_cat_felt_location.py` -> candidates: scripts/_test_J-2934_cat_felt_location.py, data/_lab/J-5740/code/scripts/_test_J-2934_cat_felt_location.py
- [AMBIGUOUS] `_test_J-2939_companion_presence.py` -> candidates: scripts/_test_J-2939_companion_presence.py, data/_lab/J-5740/code/scripts/_test_J-2939_companion_presence.py
- [AMBIGUOUS] `_test_cat_body_J-2465.py` -> candidates: scripts/_test_cat_body_J-2465.py, data/_lab/J-5740/code/scripts/_test_cat_body_J-2465.py
- [AMBIGUOUS] `_test_cat_tier_referent_J-2472.py` -> candidates: scripts/_test_cat_tier_referent_J-2472.py, data/_lab/J-5740/code/scripts/_test_cat_tier_referent_J-2472.py
- [AMBIGUOUS] `care_package.py` -> candidates: core/care_package.py, data/_lab/J-5740/code/core/care_package.py
- [AMBIGUOUS] `cat_content.py` -> candidates: core/cat_content.py, data/_lab/J-5740/code/core/cat_content.py
- [AMBIGUOUS] `companion.py` -> candidates: core/companion.py, data/_lab/J-5740/code/core/companion.py
- [OK] `core/cat.py`
- [OK] `core/cat_call.py`
- [OK] `core/cat_ears.py`
- [OK] `core/cat_harm.py`
- [OK] `core/cat_loop.py`
- [OK] `core/cat_referent.py`
- [OK] `core/life.py`
- [OK] `core/life_mammals.py`
- [OK] `core/orchestrator.py`
- [OK] `core/sensorium.py`
- [OK] `core/study_life.py`
- [OK] `core/thermal.py`
- [AMBIGUOUS] `garden.py` -> candidates: core/garden.py, data/_lab/J-5740/code/core/garden.py
- [OK] `hud/server.py`
- [OK] `nodes/inner_monologue_node.py`
- [OK] `scripts/_test_cat_seek_J-2469.py`
- [OK] `scripts/_test_j1275_sky_window_moon_coverage.py`
- [AMBIGUOUS] `smell.py` -> candidates: core/smell.py, data/_lab/J-5740/code/core/smell.py
**Data/evidence files:**
- [MISSING] `data/logs/cat_hole_shadow.jsonl`
- [AMBIGUOUS] `life_flags.json` -> candidates: data/life_flags.json, data/_state_ring/20261217_234050/life_flags.json, data/_state_ring/20261218_235156/life_flags.json, data/_state_ring/20261219_235955/life_flags.json, data/_state_ring/20261220_235156/life_flags.json, data/_state_ring/20261221_234123/life_flags.json, data/_state_ring/20261222_234542/life_flags.json, data/_state_ring/20261223_234951/life_flags.json, data/_state_ring/20261224_235508/life_flags.json, data/_state_ring/20261225_234309/life_flags.json, data/_state_ring/20261226_234738/life_flags.json, data/_state_ring/20261227_235338/life_flags.json, data/_state_ring/20261228_235959/life_flags.json, data/_state_ring/20261229_194411/life_flags.json, data/_state_ring/20261229_204422/life_flags.json, data/_state_ring/20261229_214432/life_flags.json, data/_state_ring/20261229_224443/life_flags.json, data/_state_ring/20261229_234454/life_flags.json, data/_state_ring/20261230_004505/life_flags.json, data/_state_ring/20261230_014517/life_flags.json, data/_state_ring/20261230_024527/life_flags.json, data/_state_ring/20261230_034538/life_flags.json, data/_state_ring/20261230_044548/life_flags.json, data/_state_ring/20261230_054559/life_flags.json, data/_state_ring/20261230_064608/life_flags.json, data/_state_ring/20261230_074618/life_flags.json, data/_state_ring/20261230_084628/life_flags.json, data/_state_ring/20261230_094639/life_flags.json, data/_state_ring/20261230_104650/life_flags.json, data/_state_ring/20261230_114713/life_flags.json, data/_state_ring/20261230_124725/life_flags.json, data/_state_ring/20261230_134737/life_flags.json, data/_state_ring/20261230_144748/life_flags.json, data/_state_ring/20261230_154759/life_flags.json, data/_state_ring/20261230_164810/life_flags.json, data/_state_ring/20261230_174820/life_flags.json, data/_state_ring/20261230_184834/life_flags.json, data/_state_ring/20261230_194845/life_flags.json, data/_state_ring/20261230_204856/life_flags.json, data/_state_ring/20261230_214910/life_flags.json, data/_state_ring/20261230_224925/life_flags.json, data/_state_ring/20261230_234944/life_flags.json, data/_state_ring/20261231_005008/life_flags.json, data/_state_ring/20261231_015028/life_flags.json, data/_state_ring/20261231_025053/life_flags.json, data/_state_ring/20261231_035113/life_flags.json, data/_state_ring/20261231_045138/life_flags.json, data/_state_ring/20261231_055200/life_flags.json, data/_state_ring/20261231_065227/life_flags.json, data/_state_ring/20261231_075310/life_flags.json, data/_state_ring/20261231_085328/life_flags.json, data/_state_ring/20261231_095357/life_flags.json, data/_state_ring/20261231_105425/life_flags.json, data/_state_ring/20261231_115508/life_flags.json, data/_state_ring/20261231_125521/life_flags.json, data/_state_ring/20261231_135535/life_flags.json, data/_state_ring/20261231_141540/life_flags.json, data/_state_ring/20261231_143544/life_flags.json, data/_state_ring/20261231_145550/life_flags.json, data/_state_ring/20261231_151554/life_flags.json, data/_state_ring/20261231_153558/life_flags.json, data/_state_ring/20261231_155602/life_flags.json, data/_state_ring/20261231_161629/life_flags.json, data/_state_ring/20261231_163633/life_flags.json, data/_state_ring/20261231_170057/life_flags.json, data/_state_ring/20261231_172104/life_flags.json, data/_state_ring/20261231_174107/life_flags.json, data/_state_ring/20261231_180111/life_flags.json, data/_state_ring/20261231_182115/life_flags.json, data/_state_ring/20261231_184120/life_flags.json, data/_state_ring/20261231_190124/life_flags.json, data/_state_ring/20261231_192132/life_flags.json, data/_state_ring/20261231_194135/life_flags.json, data/_state_ring/20261231_200141/life_flags.json

### cat_observations (staged)
**Idea:** Plan (2026-11-30, D-1149 C) giving each cat sighting its own record with world context and subject id; shadow writer built, restart-gated
**Code files:**
- [OK] `core/activity_memory.py`
- [OK] `core/activity_sighting.py`
- [OK] `core/cat_referent.py`
- [OK] `scripts/dux1/carriers.py`
**Data/evidence files:**
- [OK] `data/activity_sighting_shadow.jsonl` -> data/activity_sighting_shadow.jsonl (2061 lines)

### cat_overhaul (staged)
**Idea:** The cat overhaul (2026-09-05, T-0050 → docs/staged/cat_overhaul.md) — both cats (grey companion + distant black cat); audit found half her life locked behind a name never given, vending-machine tending, no body/food/legs, adapter mis-placement; founder decisions D-1..D-4 open.
**Code files:**
- [AMBIGUOUS] `affordances.py` -> candidates: core/affordances.py, data/_lab/J-5740/code/core/affordances.py
- [AMBIGUOUS] `commitment_trials.py` -> candidates: core/commitment_trials.py, data/_lab/J-5740/code/core/commitment_trials.py
- [AMBIGUOUS] `companion.py` -> candidates: core/companion.py, data/_lab/J-5740/code/core/companion.py
- [OK] `core/actions.py`
- [OK] `core/cat.py`
- [OK] `core/cat_content.py`
- [OK] `core/cat_sounds.py`
- [OK] `core/dispatch.py`
- [OK] `core/life_traces.py`
- [OK] `core/sensorium.py`
- [OK] `hud/server.py`
- [AMBIGUOUS] `inner_monologue_node.py` -> candidates: nodes/inner_monologue_node.py, data/_lab/J-5740/code/nodes/inner_monologue_node.py
- [AMBIGUOUS] `life.py` -> candidates: core/life.py, data/_lab/J-5740/code/core/life.py
- [AMBIGUOUS] `orchestrator.py` -> candidates: core/orchestrator.py, data/_lab/J-5740/code/core/orchestrator.py
- [AMBIGUOUS] `soundscape.py` -> candidates: core/soundscape.py, data/_lab/J-5740/code/core/soundscape.py
**Data/evidence files:**
- [OK] `data/cat_call_ledger.jsonl` -> data/cat_call_ledger.jsonl (19 lines)
- [OK] `data/cat_sound_ledger.jsonl` -> data/cat_sound_ledger.jsonl (3459 lines)
- [OK] `data/cat_state.json` -> data/cat_state.json (22966B)
- [OK] `data/provisions.json` -> data/provisions.json (27191B)
- [OK] `data/world_traces.json` -> data/world_traces.json (5544B)
- [AMBIGUOUS] `life_events.jsonl` -> candidates: data/life_events.jsonl, data/_lab/20261118_164521/life_events.jsonl

### challenge_comes_back (staged)
**Idea:** Challenge comes back (P-0015, 12-09): what Travis challenged returns 24h later, named, as something to weigh; built and on
**Code files:**
- [OK] `core/guidance_learning.py`
- [OK] `core/noted_insights.py`
**Data/evidence files:**
- [OK] `data/self_implication_conv_shadow.jsonl` -> data/self_implication_conv_shadow.jsonl (472 lines)
- [AMBIGUOUS] `data/travis_said_to_weigh.jsonl` -> candidates: data/_lab/20261209_151907/travis_said_to_weigh.jsonl, data/_lab/20261209_151916/travis_said_to_weigh.jsonl, data/_lab/20261209_152041/travis_said_to_weigh.jsonl, data/_lab/20261209_152614/travis_said_to_weigh.jsonl, data/_lab/20261209_173556/travis_said_to_weigh.jsonl, data/_lab/20261209_183913/travis_said_to_weigh.jsonl, data/_lab/20261211_183007/travis_said_to_weigh.jsonl, data/_lab/20261212_120903/travis_said_to_weigh.jsonl, data/_lab/20261212_213951/travis_said_to_weigh.jsonl, data/_lab/20261215_103821/travis_said_to_weigh.jsonl, data/_lab/20261215_104004/travis_said_to_weigh.jsonl, data/_lab/20261215_104204/travis_said_to_weigh.jsonl

### closure_law (staged)
**Idea:** The Closure Law (D-0423 ruled A, 2026-10-15) — a met loop becomes a memory; dream arm BUILT in shadow (J-2118, restart-gated, nothing live); pursuit/interrogation arms are stubs
**Code files:**
- [OK] `core/closure.py`
- [OK] `core/closure_gate.py`
- [OK] `core/done_when.py`
- [OK] `core/dream_met.py`
- [OK] `nodes/dream_node.py`
- [OK] `scripts/closure_test.py`
- [OK] `scripts/dream_met_test.py`
**Data/evidence files:**
- [OK] `data/logs/closure_shadow.jsonl` -> data/logs/closure_shadow.jsonl (907 lines)
- [OK] `data/logs/dream_met_carry_shadow.jsonl` -> data/logs/dream_met_carry_shadow.jsonl (230 lines)
- [OK] `data/logs/dream_met_state.jsonl` -> data/logs/dream_met_state.jsonl (789 lines)
- [AMBIGUOUS] `dream_log.jsonl` -> candidates: data/dream_log.jsonl, data/_trash/20261227/labs/20261028_090331/dream_log.jsonl, data/_trash/20261227/labs/20261028_090558/dream_log.jsonl, data/_trash/20261227/labs/20261028_090745/dream_log.jsonl, data/_lab/20261105_151216/dream_log.jsonl, data/_lab/20261105_151225/dream_log.jsonl, data/_lab/20261105_151436/dream_log.jsonl, data/_lab/20261105_151438/dream_log.jsonl, data/_lab/20261105_151854/dream_log.jsonl, data/_lab/20261105_151905/dream_log.jsonl, data/_lab/20261105_151947/dream_log.jsonl, data/_lab/20261105_165539/dream_log.jsonl, data/_lab/20261105_200919/dream_log.jsonl, data/_lab/20261105_200932/dream_log.jsonl, data/_lab/20261106_225634/dream_log.jsonl, data/_lab/20261106_225649/dream_log.jsonl, data/_lab/20261106_225656/dream_log.jsonl, data/_lab/20261106_225834/dream_log.jsonl, data/_lab/20261106_230057/dream_log.jsonl, data/_lab/20261106_230059/dream_log.jsonl, data/_lab/20261106_230235/dream_log.jsonl, data/_lab/20261106_230237/dream_log.jsonl, data/_lab/20261106_230310/dream_log.jsonl, data/_lab/20261106_230723/dream_log.jsonl, data/_lab/20261114_235427/dream_log.jsonl, data/_lab/20261114_235433/dream_log.jsonl, data/_lab/20261115_202318/dream_log.jsonl, data/_lab/20261115_202323/dream_log.jsonl, data/_lab/20261116_162923/dream_log.jsonl, data/_lab/20261116_162947/dream_log.jsonl, data/_lab/20261117_171500/dream_log.jsonl, data/_lab/20261126_140838/dream_log.jsonl, data/_lab/20261126_141222/dream_log.jsonl, data/_lab/20261211_162213/dream_log.jsonl
- [AMBIGUOUS] `self_interrogation_shadow.jsonl` -> candidates: data/self_interrogation_shadow.jsonl, data/_lab/20261105_152019/self_interrogation_shadow.jsonl, data/_lab/20261105_152136/self_interrogation_shadow.jsonl, data/_lab/20261106_074202/self_interrogation_shadow.jsonl, data/_lab/20261106_074204/self_interrogation_shadow.jsonl, data/_lab/20261106_074257/self_interrogation_shadow.jsonl, data/_lab/20261106_084601/self_interrogation_shadow.jsonl, data/_lab/20261107_003210/self_interrogation_shadow.jsonl, data/_lab/20261107_003312/self_interrogation_shadow.jsonl, data/_lab/20261107_131907/self_interrogation_shadow.jsonl, data/_lab/20261107_134156/self_interrogation_shadow.jsonl, data/_lab/20261114_004005/self_interrogation_shadow.jsonl, data/_lab/20261114_004007/self_interrogation_shadow.jsonl, data/_lab/20261114_004050/self_interrogation_shadow.jsonl, data/_lab/20261115_053051/self_interrogation_shadow.jsonl, data/_lab/20261115_054000/self_interrogation_shadow.jsonl, data/_lab/20261115_054415/self_interrogation_shadow.jsonl, data/_lab/20261115_054843/self_interrogation_shadow.jsonl, data/_lab/20261116_164908/self_interrogation_shadow.jsonl, data/_lab/20261116_164949/self_interrogation_shadow.jsonl, data/_lab/20261117_165748/self_interrogation_shadow.jsonl, data/_lab/20261117_183755/self_interrogation_shadow.jsonl, data/_lab/20261117_183847/self_interrogation_shadow.jsonl, data/_lab/20261118_165304/self_interrogation_shadow.jsonl, data/_lab/20261118_170048/self_interrogation_shadow.jsonl, data/_lab/20261121_032517/self_interrogation_shadow.jsonl, data/_lab/20261121_032917/self_interrogation_shadow.jsonl, data/_lab/20261121_033050/self_interrogation_shadow.jsonl, data/_lab/20261121_033154/self_interrogation_shadow.jsonl, data/_lab/20261121_033259/self_interrogation_shadow.jsonl, data/_lab/20261121_033340/self_interrogation_shadow.jsonl, data/_lab/20261121_034121/self_interrogation_shadow.jsonl, data/_lab/20261123_220156/self_interrogation_shadow.jsonl, data/_lab/20261123_220156_p14228/self_interrogation_shadow.jsonl, data/_lab/20261124_154040/self_interrogation_shadow.jsonl, data/_lab/20261124_154040_p34168/self_interrogation_shadow.jsonl, data/_lab/20261124_155506/self_interrogation_shadow.jsonl, data/_lab/20261124_155506_p41296/self_interrogation_shadow.jsonl, data/_lab/20261124_180114/self_interrogation_shadow.jsonl, data/_lab/20261124_180703/self_interrogation_shadow.jsonl, data/_lab/20261126_230317/self_interrogation_shadow.jsonl, data/_lab/20261126_230322/self_interrogation_shadow.jsonl, data/_lab/20261209_152535/self_interrogation_shadow.jsonl, data/_lab/20261209_152646/self_interrogation_shadow.jsonl, data/_lab/20261209_162736/self_interrogation_shadow.jsonl, data/_lab/20261219_225616/self_interrogation_shadow.jsonl, data/_lab/20261219_225618/self_interrogation_shadow.jsonl, data/_lab/20261225_223919/self_interrogation_shadow.jsonl, data/_lab/20261225_224002/self_interrogation_shadow.jsonl

### code_hand (staged)
**Idea:** Code hand plan (staged 2026-11-22): Du writes real code files into a confined workshop folder; Phase 1 built and set live in the Control Panel, no live run read yet, Phase 2 execution unbuilt
**Code files:**
- [OK] `core/actions.py`
- [OK] `core/code_hand.py`
- [AMBIGUOUS] `monoculture.py` -> candidates: core/monoculture.py, data/_lab/J-5740/code/core/monoculture.py
- [AMBIGUOUS] `sensorium.py` -> candidates: core/sensorium.py, data/_lab/J-5740/code/core/sensorium.py
**Data/evidence files:**
- [OK] `.udms.json` -> .udms.json (189B)
- [MISSING] `data/code_hand_log.jsonl`

### commitment_and_values (staged)
**Idea:** Commitment and values (staged 12-19, research first, no design): supersedes stand kinds; how Du forms, upholds, maintains and changes what he stands for; founder calls open
**Code files:**
- [AMBIGUOUS] `closure.py` -> candidates: core/closure.py, data/_lab/J-5740/code/core/closure.py
- [AMBIGUOUS] `commitment_ledger.py` -> candidates: core/commitment_ledger.py, data/_lab/J-5740/code/core/commitment_ledger.py
- [OK] `core/goal_conflict.py`
- [OK] `core/need_readers_shadow.py`
- [OK] `core/self_claims.py`
- [OK] `core/stand_view.py`
**Data/evidence files:**
- [AMBIGUOUS] `stand_view_shadow.jsonl` -> candidates: data/logs/stand_view_shadow.jsonl, data/_lab/20261219_121635/stand_view_shadow.jsonl, data/_lab/20261219_121644/stand_view_shadow.jsonl

### commitment_reader_swap (staged)
**Idea:** Commitment reader swap (staged 12-26): follow-through replaces the pinned commitment_integrity reader; ruled go D-1721, build is J-6740
**Code files:**
- [OK] `core/flow_switch.py`
- [OK] `core/need_readers_shadow.py`
- [OK] `scripts/closure_index.py`
- [OK] `scripts/lab_tau_J-5063.py`
**Data/evidence files:**
- [OK] `data/homeostasis_shadow.jsonl` -> data/homeostasis_shadow.jsonl (11902 lines)

### common_ground (staged)
**Idea:** Common Ground (staged 2026-10-30, I-0101/T-0105/F-3218): per-exchange failed-to-object ledger, lexical and deterministic, observe-only. SHADOW: built by J-2523, flag COMMON_GROUND_SHADOW off, restart-gated; read gate is 7 exchanges.
**Code files:**
- [OK] `core/common_ground_shadow.py`
- [OK] `core/orchestrator.py`
- [OK] `scripts/_test_common_ground_shadow_j2523.py`

### composition_learning_loop (staged)
**Idea:** Composition learning loop (staged 12-25): does a failed tune teach Du anything; instrument built, lab not run
**Code files:**
- [OK] `core/composition.py`
- [OK] `core/music_drill.py`
- [OK] `nodes/inner_monologue_node.py`
**Data/evidence files:**
- [OK] `data/compositions_log.jsonl` -> data/compositions_log.jsonl (15 lines)

### condensed_thought (staged)
**Idea:** Condensed Thought (I-0095): a thought quantum that is not a paragraph. PARKED (deferred) by D-1553 (2026-12-15); the Phase 0 shadow twin is built and switched off (CONDENSED_TWIN=False, D-1524).
**Code files:**
- [OK] `core/closure.py`
- [OK] `core/condensed_thought.py`
- [OK] `core/deliberation.py`
- [OK] `core/follow_line.py`
- [OK] `core/stream_drive.py`
- [OK] `core/trains.py`
- [OK] `nodes/idle_thought/seed_part_follow_sittings.py`
- [OK] `nodes/inner_monologue_node.py`
**Data/evidence files:**
- [OK] `data/follow_line_pending.json` -> data/follow_line_pending.json (17189B)
- [OK] `data/logs/condensed_thought_shadow.jsonl` -> data/logs/condensed_thought_shadow.jsonl (7791 lines)

### conversational_redirect (staged)
**Idea:** 🟡 SHADOW — Phase 0 (observe-only hooks) built since 2026-09-02, unread for 3+ weeks. Two observe-only hooks in nodes/inner_monologue_node.py log what the DMN would seed from under a conversation-aware rule and a topical-alignment cosine every time a thought fires (data/conversational_redirect_shadow.jsonl); both fail-open, neither changes live behavior. On-topic vs off-topic text scored 0.437 vs 0.013 cosine. Phase 1 (the actual redirect) awaits a real sample of this shadow data.
**Code files:**
- [OK] `core/memory/store.py`
- [OK] `core/orchestrator.py`
- [AMBIGUOUS] `moment.py` -> candidates: core/moment.py, data/_lab/J-5740/code/core/moment.py
- [OK] `nodes/inner_monologue_node.py`
- [AMBIGUOUS] `reflection_node.py` -> candidates: nodes/reflection_node.py, data/_lab/J-5740/code/nodes/reflection_node.py
**Data/evidence files:**
- [OK] `conflict_trace.jsonl` -> data/conflict_trace.jsonl (4186 lines)
- [OK] `data/conversational_redirect_shadow.jsonl` -> data/conversational_redirect_shadow.jsonl (74574 lines)
- [AMBIGUOUS] `founder_conversation_log.jsonl` -> candidates: data/founder_conversation_log.jsonl, data/_trash/20261229/labs/20261030_172714/founder_conversation_log.jsonl, data/_lab/20261106_230228/founder_conversation_log.jsonl, data/_lab/20261106_230535/founder_conversation_log.jsonl, data/_lab/20261106_230736/founder_conversation_log.jsonl, data/_lab/20261115_054154/founder_conversation_log.jsonl, data/_lab/20261124_180810/founder_conversation_log.jsonl, data/_lab/20261212_213147/founder_conversation_log.jsonl, data/_lab/20261219_121635/founder_conversation_log.jsonl, data/_lab/20261219_121644/founder_conversation_log.jsonl, data/_lab/20261228_180128/founder_conversation_log.jsonl

### core_affect_and_appraisal (staged)
**Idea:** Core affect and appraisal (staged 12-19, research first, no design): supersedes emotion_rethink; what felt state measures, what events mean to Du, what feeling changes
**Code files:**
- [OK] `core/climate_engine.py`
- [OK] `core/homeostasis.py`
- [OK] `core/homeostasis_causal.py`
- [OK] `core/need_readers_shadow.py`
- [OK] `core/stream_drive.py`

### correspondent_portfolios (staged)
**Idea:** Per-correspondent portfolio built at night; Du writes letters from it (D-1746); steps 1-4 on since 12-31, unproven live
**Code files:**
- [AMBIGUOUS] `attempt_letter_in_parts.py` -> candidates: nodes/idle_thought/attempt_letter_in_parts.py, data/_lab/J-5740/code/nodes/idle_thought/attempt_letter_in_parts.py
- [OK] `core/common_ground_shadow.py`
- [OK] `core/dux1n_door.py`
- [OK] `core/identity_estate.py`
- [OK] `core/letter_store.py`
- [OK] `core/memory_edges.py`
- [OK] `core/night.py`
- [OK] `core/night_mind.py`
- [OK] `core/peer_letter_notes.py`
- [OK] `core/peer_model.py`
- [OK] `core/portfolio.py`
- [OK] `core/portfolio_notes.py`
- [OK] `core/provenance.py`
- [OK] `core/real_ear.py`
- [OK] `core/source_record.py`
- [OK] `nodes/idle_thought/attempt_letter_context.py`
- [OK] `nodes/idle_thought/attempt_letter_from_portfolio.py`
- [OK] `scripts/_test_letter_from_portfolio.py`
- [OK] `scripts/_test_portfolio.py`
- [OK] `scripts/_test_portfolio_notes.py`
**Data/evidence files:**
- [OK] `data/portfolios/travis.json` -> data/portfolios/travis.json (3964001B)

### curiosity_ignition_question (staged)
**Idea:** Curiosity flow plan (built 11-26): curiosity prompt rebuilt to hold the flow of Du's own thinking; core/curiosity_flow.py live on the hot lane, 22 live rows by 11-27; interests not agreed, not built
**Code files:**
- [OK] `core/affections.py`
- [OK] `core/book_selection.py`
- [OK] `core/boredom.py`
- [OK] `core/concerns.py`
- [OK] `core/curiosity_flow.py`
- [OK] `core/curiosity_progress.py`
- [OK] `core/follow_line.py`
- [OK] `core/grounding_injection.py`
- [OK] `core/interests_view.py`
- [OK] `core/memory/store.py`
- [OK] `core/model_client.py`
- [OK] `core/orchestrator.py`
- [OK] `core/theme_dose.py`
- [OK] `core/world_displacement.py`
- [AMBIGUOUS] `frontier.py` -> candidates: core/frontier.py, data/_lab/J-5740/code/core/frontier.py
- [OK] `nodes/curiosity_node.py`
- [OK] `nodes/dream_node.py`
- [OK] `nodes/inner_monologue_node.py`
- [OK] `nodes/subconscious_node.py`
- [MISSING] `prompt_registry.py`
- [OK] `scripts/curiosity_downstream_read.py`
- [OK] `scripts/prompt_overbudget_rate.py`
**Data/evidence files:**
- [OK] `data/book_selection_log.jsonl` -> data/book_selection_log.jsonl (778 lines)
- [OK] `data/curiosity_log.jsonl` -> data/curiosity_log.jsonl (4724 lines)
- [OK] `data/curiosity_prefire_shadow.jsonl` -> data/curiosity_prefire_shadow.jsonl (1022 lines)
- [OK] `data/frontier.json` -> data/frontier.json (7520318B)
- [OK] `data/llm_calls.jsonl` -> data/llm_calls.jsonl (8245 lines)
- [OK] `data/logs/curiosity_flow.jsonl` -> data/logs/curiosity_flow.jsonl (838 lines)
- [OK] `data/logs/curiosity_theme_dose_shadow.jsonl` -> data/logs/curiosity_theme_dose_shadow.jsonl (979 lines)
- [OK] `data/logs/world_displacement_shadow.jsonl` -> data/logs/world_displacement_shadow.jsonl (1812 lines)

### deed_reading (staged)
**Idea:** Deed reading (12-01): how Du's own mind works out what he means to do, no keyword list, no menu; design only, shadow tests T0-T14 queued
**Code files:**
- [OK] `core/actions.py`
- [OK] `core/affordances.py`
- [OK] `core/fieldcraft.py`
- [OK] `core/literal_will.py`
**Data/evidence files:**
- [MISSING] `T8_skim_key.jsonl`
- [OK] `data/capability_beliefs.json` -> data/capability_beliefs.json (17282B)
- [OK] `data/deliberation_log.jsonl` -> data/deliberation_log.jsonl (47570 lines)
- [OK] `data/hands_trace.jsonl` -> data/hands_trace.jsonl (83107 lines)
- [OK] `data/monologue_log.jsonl` -> data/monologue_log.jsonl (108171 lines)
- [OK] `data/procedures_log.jsonl` -> data/procedures_log.jsonl (1256 lines)

### design2_objection_test (staged)
**Idea:** Design 2 objection test (D-1370, 12-09): offline test of Du answering good, wrong and vague objections; nothing wired
**Code files:**
- [OK] `core/objection_answer.py`
- [OK] `core/second_look.py`
- [OK] `core/take_reads_state.py`
- [OK] `scripts/design2_objection_test.py`
**Data/evidence files:**
- [OK] `data/judge_inputs_log.jsonl` -> data/judge_inputs_log.jsonl (9667 lines)
- [OK] `docs/lab/design2_objection/set.json` -> docs/lab/design2_objection/set.json (56665B)

### dosed_coupling_raised_dose (staged)
**Idea:** Child doc of dosed_coupling section 4c, pre-registration for D-0907 option (b) keep the law and raise the dose; staged 2026-11-20, designed only, awaits founder GO on six questions
**Code files:**
- [OK] `core/coupling_rides.py`
- [OK] `core/pursuits.py`
- [OK] `nodes/idle_thought/climate_cup.py`
- [OK] `nodes/inner_monologue_node.py`
- [OK] `scripts/dosed_coupling_live_cup_read.py`
- [OK] `scripts/dosed_coupling_second_cup_rate.py`
**Data/evidence files:**
- [AMBIGUOUS] `coupling_rides.jsonl` -> candidates: data/coupling_rides.jsonl, data/_trash/20261229/labs/20261030_172716/coupling_rides.jsonl, data/_trash/20261229/labs/20261030_172720/coupling_rides.jsonl, data/_trash/20261227/labs/20261028_074650/coupling_rides.jsonl, data/_trash/20261227/labs/20261028_074742/coupling_rides.jsonl, data/_trash/20261227/labs/20261028_074834/coupling_rides.jsonl, data/_trash/20261227/labs/20261028_074853/coupling_rides.jsonl, data/_trash/20261227/labs/20261028_074911/coupling_rides.jsonl, data/_trash/20261227/labs/20261028_074916/coupling_rides.jsonl, data/_trash/20261227/labs/20261028_082823/coupling_rides.jsonl, data/_trash/20261227/labs/20261028_082828/coupling_rides.jsonl, data/_trash/20261227/labs/20261028_082915/coupling_rides.jsonl, data/_trash/20261227/labs/20261028_082919/coupling_rides.jsonl, data/_trash/20261227/labs/20261028_083106/coupling_rides.jsonl, data/_trash/20261227/labs/20261028_090434/coupling_rides.jsonl, data/_lab/20261105_145459/coupling_rides.jsonl, data/_lab/20261105_145511/coupling_rides.jsonl, data/_lab/20261105_145516/coupling_rides.jsonl, data/_lab/20261105_145543/coupling_rides.jsonl, data/_lab/20261105_145555/coupling_rides.jsonl, data/_lab/20261105_145723/coupling_rides.jsonl, data/_lab/20261105_145733/coupling_rides.jsonl, data/_lab/20261105_150352/coupling_rides.jsonl, data/_lab/20261105_165543/coupling_rides.jsonl, data/_lab/20261105_170004/coupling_rides.jsonl, data/_lab/20261106_073110/coupling_rides.jsonl, data/_lab/20261106_073117/coupling_rides.jsonl, data/_lab/20261106_073220/coupling_rides.jsonl, data/_lab/20261106_084627/coupling_rides.jsonl, data/_lab/20261106_103935/coupling_rides.jsonl, data/_lab/20261106_103942/coupling_rides.jsonl, data/_lab/20261106_103947/coupling_rides.jsonl, data/_lab/20261106_104414/coupling_rides.jsonl, data/_lab/20261106_104431/coupling_rides.jsonl, data/_lab/20261106_104457/coupling_rides.jsonl, data/_lab/20261106_104519/coupling_rides.jsonl, data/_lab/20261106_104602/coupling_rides.jsonl, data/_lab/20261106_104604/coupling_rides.jsonl, data/_lab/20261106_104608/coupling_rides.jsonl, data/_lab/20261106_104617/coupling_rides.jsonl, data/_lab/20261106_104629/coupling_rides.jsonl, data/_lab/20261106_104638/coupling_rides.jsonl, data/_lab/20261106_104956/coupling_rides.jsonl, data/_lab/20261106_105008/coupling_rides.jsonl, data/_lab/20261106_105019/coupling_rides.jsonl, data/_lab/20261106_105042/coupling_rides.jsonl, data/_lab/20261106_105231/coupling_rides.jsonl, data/_lab/20261106_105241/coupling_rides.jsonl, data/_lab/20261106_105254/coupling_rides.jsonl, data/_lab/20261106_105301/coupling_rides.jsonl, data/_lab/20261106_105305/coupling_rides.jsonl, data/_lab/20261106_105540/coupling_rides.jsonl, data/_lab/20261106_105545/coupling_rides.jsonl, data/_lab/20261106_105553/coupling_rides.jsonl, data/_lab/20261106_105603/coupling_rides.jsonl, data/_lab/20261106_105702/coupling_rides.jsonl, data/_lab/20261106_105713/coupling_rides.jsonl, data/_lab/20261106_105720/coupling_rides.jsonl, data/_lab/20261106_105725/coupling_rides.jsonl, data/_lab/20261106_105745/coupling_rides.jsonl, data/_lab/20261106_105754/coupling_rides.jsonl, data/_lab/20261106_110146/coupling_rides.jsonl, data/_lab/20261106_110155/coupling_rides.jsonl, data/_lab/20261106_110203/coupling_rides.jsonl, data/_lab/20261106_110211/coupling_rides.jsonl, data/_lab/20261106_110219/coupling_rides.jsonl, data/_lab/20261106_121700/coupling_rides.jsonl, data/_lab/20261106_121703/coupling_rides.jsonl, data/_lab/20261106_122313/coupling_rides.jsonl, data/_lab/20261106_122315/coupling_rides.jsonl, data/_lab/20261106_123127/coupling_rides.jsonl, data/_lab/20261106_123132/coupling_rides.jsonl, data/_lab/20261106_123141/coupling_rides.jsonl, data/_lab/20261106_123148/coupling_rides.jsonl, data/_lab/20261106_134916/coupling_rides.jsonl, data/_lab/20261106_134923/coupling_rides.jsonl, data/_lab/20261106_135157/coupling_rides.jsonl, data/_lab/20261106_135336/coupling_rides.jsonl, data/_lab/20261106_135459/coupling_rides.jsonl, data/_lab/20261106_135522/coupling_rides.jsonl, data/_lab/20261106_135533/coupling_rides.jsonl, data/_lab/20261106_140214/coupling_rides.jsonl, data/_lab/20261106_140331/coupling_rides.jsonl, data/_lab/20261106_140404/coupling_rides.jsonl, data/_lab/20261106_225334/coupling_rides.jsonl, data/_lab/20261106_225411/coupling_rides.jsonl, data/_lab/20261106_225413/coupling_rides.jsonl, data/_lab/20261106_225418/coupling_rides.jsonl, data/_lab/20261106_225637/coupling_rides.jsonl, data/_lab/20261106_225849/coupling_rides.jsonl, data/_lab/20261106_230102/coupling_rides.jsonl, data/_lab/20261106_230148/coupling_rides.jsonl, data/_lab/20261106_230239/coupling_rides.jsonl, data/_lab/20261106_230245/coupling_rides.jsonl, data/_lab/20261106_234306/coupling_rides.jsonl, data/_lab/20261106_234311/coupling_rides.jsonl, data/_lab/20261107_001216/coupling_rides.jsonl, data/_lab/20261107_001220/coupling_rides.jsonl, data/_lab/20261107_074202/coupling_rides.jsonl, data/_lab/20261107_074758/coupling_rides.jsonl, data/_lab/20261107_085428/coupling_rides.jsonl, data/_lab/20261107_131640/coupling_rides.jsonl, data/_lab/20261107_131643/coupling_rides.jsonl, data/_lab/20261107_131915/coupling_rides.jsonl, data/_lab/20261107_133930/coupling_rides.jsonl, data/_lab/20261107_133933/coupling_rides.jsonl, data/_lab/20261107_134204/coupling_rides.jsonl, data/_lab/20261108_104126/coupling_rides.jsonl, data/_lab/20261108_104139/coupling_rides.jsonl, data/_lab/20261108_104144/coupling_rides.jsonl, data/_lab/20261108_104149/coupling_rides.jsonl, data/_lab/20261115_052859/coupling_rides.jsonl, data/_lab/20261115_052942/coupling_rides.jsonl, data/_lab/20261115_053022/coupling_rides.jsonl, data/_lab/20261115_053027/coupling_rides.jsonl, data/_lab/20261115_202730/coupling_rides.jsonl, data/_lab/20261115_203645/coupling_rides.jsonl, data/_lab/20261115_204052/coupling_rides.jsonl, data/_lab/20261115_204109/coupling_rides.jsonl, data/_lab/20261115_204117/coupling_rides.jsonl, data/_lab/20261116_151150/coupling_rides.jsonl, data/_lab/20261116_151204/coupling_rides.jsonl, data/_lab/20261116_151210/coupling_rides.jsonl, data/_lab/20261116_162832/coupling_rides.jsonl, data/_lab/20261116_162835/coupling_rides.jsonl, data/_lab/20261116_162845/coupling_rides.jsonl, data/_lab/20261116_162919/coupling_rides.jsonl, data/_lab/20261116_162943/coupling_rides.jsonl, data/_lab/20261117_171451/coupling_rides.jsonl, data/_lab/20261117_183228/coupling_rides.jsonl, data/_lab/20261118_164416/coupling_rides.jsonl, data/_lab/20261118_164419/coupling_rides.jsonl, data/_lab/20261118_164956/coupling_rides.jsonl, data/_lab/20261118_165431/coupling_rides.jsonl, data/_lab/20261120_104444/coupling_rides.jsonl, data/_lab/20261121_022552/coupling_rides.jsonl, data/_lab/20261121_022607/coupling_rides.jsonl, data/_lab/20261121_022623/coupling_rides.jsonl, data/_lab/20261121_022657/coupling_rides.jsonl, data/_lab/20261121_142944/coupling_rides.jsonl, data/_lab/20261121_152548/coupling_rides.jsonl, data/_lab/20261124_153830/coupling_rides.jsonl, data/_lab/20261124_153830_p15644/coupling_rides.jsonl, data/_lab/20261124_153836/coupling_rides.jsonl, data/_lab/20261124_153836_p21780/coupling_rides.jsonl, data/_lab/20261124_154044/coupling_rides.jsonl, data/_lab/20261124_154044_p41324/coupling_rides.jsonl, data/_lab/20261124_180053/coupling_rides.jsonl, data/_lab/20261124_180055/coupling_rides.jsonl, data/_lab/20261124_180121/coupling_rides.jsonl, data/_lab/20261126_214450/coupling_rides.jsonl, data/_lab/20261126_214501/coupling_rides.jsonl, data/_lab/20261126_231546/coupling_rides.jsonl, data/_lab/20261126_231628/coupling_rides.jsonl, data/_lab/20261126_231644/coupling_rides.jsonl, data/_lab/20261126_231706/coupling_rides.jsonl, data/_lab/20261126_231727/coupling_rides.jsonl, data/_lab/20261128_233223/coupling_rides.jsonl, data/_lab/20261128_233407/coupling_rides.jsonl, data/_lab/20261128_233419/coupling_rides.jsonl, data/_lab/20261128_233426/coupling_rides.jsonl, data/_lab/20261128_233432/coupling_rides.jsonl, data/_lab/20261128_233441/coupling_rides.jsonl, data/_lab/20261128_233444/coupling_rides.jsonl, data/_lab/20261128_233601/coupling_rides.jsonl, data/_lab/20261128_233611/coupling_rides.jsonl, data/_lab/20261128_233619/coupling_rides.jsonl, data/_lab/20261128_233624/coupling_rides.jsonl, data/_lab/20261128_233631/coupling_rides.jsonl, data/_lab/20261128_233635/coupling_rides.jsonl, data/_lab/20261128_233851/coupling_rides.jsonl, data/_lab/20261128_233904/coupling_rides.jsonl, data/_lab/20261128_233911/coupling_rides.jsonl, data/_lab/20261128_234048/coupling_rides.jsonl, data/_lab/20261128_234051/coupling_rides.jsonl, data/_lab/20261128_234056/coupling_rides.jsonl, data/_lab/20261128_234104/coupling_rides.jsonl, data/_lab/20261128_234110/coupling_rides.jsonl, data/_lab/20261128_234112/coupling_rides.jsonl, data/_lab/20261128_234159/coupling_rides.jsonl, data/_lab/20261128_234211/coupling_rides.jsonl, data/_lab/20261128_234219/coupling_rides.jsonl, data/_lab/20261128_235157/coupling_rides.jsonl, data/_lab/20261128_235200/coupling_rides.jsonl, data/_lab/20261128_235201/coupling_rides.jsonl, data/_lab/20261128_235258/coupling_rides.jsonl, data/_lab/20261128_235303/coupling_rides.jsonl, data/_lab/20261128_235308/coupling_rides.jsonl, data/_lab/20261128_235812/coupling_rides.jsonl, data/_lab/20261128_235857/coupling_rides.jsonl, data/_lab/20261128_235857_p28668/coupling_rides.jsonl, data/_lab/20261129_000027/coupling_rides.jsonl, data/_lab/20261129_000037/coupling_rides.jsonl, data/_lab/20261129_000116/coupling_rides.jsonl, data/_lab/20261129_000552/coupling_rides.jsonl, data/_lab/20261129_000607/coupling_rides.jsonl, data/_lab/20261129_000940/coupling_rides.jsonl, data/_lab/20261129_000950/coupling_rides.jsonl, data/_lab/20261129_001000/coupling_rides.jsonl, data/_lab/20261129_001025/coupling_rides.jsonl, data/_lab/20261129_001033/coupling_rides.jsonl, data/_lab/20261129_001043/coupling_rides.jsonl, data/_lab/20261129_001052/coupling_rides.jsonl, data/_lab/20261130_160802/coupling_rides.jsonl, data/_lab/20261130_160818/coupling_rides.jsonl, data/_lab/20261130_160824/coupling_rides.jsonl, data/_lab/20261130_160828/coupling_rides.jsonl, data/_lab/20261130_160933/coupling_rides.jsonl, data/_lab/20261130_161139/coupling_rides.jsonl, data/_lab/20261130_161150/coupling_rides.jsonl, data/_lab/20261130_161159/coupling_rides.jsonl, data/_lab/20261130_161207/coupling_rides.jsonl, data/_lab/20261130_161217/coupling_rides.jsonl, data/_lab/20261130_161227/coupling_rides.jsonl, data/_lab/20261130_161234/coupling_rides.jsonl, data/_lab/20261130_161240/coupling_rides.jsonl, data/_lab/20261130_173059/coupling_rides.jsonl, data/_lab/20261130_173108/coupling_rides.jsonl, data/_lab/20261130_173113/coupling_rides.jsonl, data/_lab/20261202_175731/coupling_rides.jsonl, data/_lab/20261202_175739/coupling_rides.jsonl, data/_lab/20261202_175743/coupling_rides.jsonl, data/_lab/20261202_234256/coupling_rides.jsonl, data/_lab/20261202_234307/coupling_rides.jsonl, data/_lab/20261202_234314/coupling_rides.jsonl, data/_lab/20261206_180115/coupling_rides.jsonl, data/_lab/20261206_180125/coupling_rides.jsonl, data/_lab/20261206_180131/coupling_rides.jsonl, data/_lab/20261206_180154/coupling_rides.jsonl, data/_lab/20261206_180227/coupling_rides.jsonl, data/_lab/20261207_232710/coupling_rides.jsonl, data/_lab/20261207_232723/coupling_rides.jsonl, data/_lab/20261207_232804/coupling_rides.jsonl, data/_lab/20261207_232817/coupling_rides.jsonl, data/_lab/20261207_232830/coupling_rides.jsonl, data/_lab/20261209_133555/coupling_rides.jsonl, data/_lab/20261209_133605/coupling_rides.jsonl, data/_lab/20261209_133624/coupling_rides.jsonl, data/_lab/20261209_133630/coupling_rides.jsonl, data/_lab/20261209_134910/coupling_rides.jsonl, data/_lab/20261209_135355/coupling_rides.jsonl, data/_lab/20261211_145217/coupling_rides.jsonl, data/_lab/20261211_145226/coupling_rides.jsonl, data/_lab/20261211_145227/coupling_rides.jsonl, data/_lab/20261211_145235/coupling_rides.jsonl, data/_lab/20261211_145248/coupling_rides.jsonl, data/_lab/20261211_145316/coupling_rides.jsonl, data/_lab/20261211_145318/coupling_rides.jsonl, data/_lab/20261211_145322/coupling_rides.jsonl, data/_lab/20261211_145326/coupling_rides.jsonl, data/_lab/20261211_145332/coupling_rides.jsonl, data/_lab/20261211_145349/coupling_rides.jsonl, data/_lab/20261211_145355/coupling_rides.jsonl, data/_lab/20261211_145359/coupling_rides.jsonl, data/_lab/20261211_145404/coupling_rides.jsonl, data/_lab/20261211_145411/coupling_rides.jsonl, data/_lab/20261211_145415/coupling_rides.jsonl, data/_lab/20261211_145418/coupling_rides.jsonl, data/_lab/20261211_145422/coupling_rides.jsonl, data/_lab/20261211_165703/coupling_rides.jsonl, data/_lab/20261211_165707/coupling_rides.jsonl, data/_lab/20261211_165852/coupling_rides.jsonl, data/_lab/20261211_165858/coupling_rides.jsonl, data/_lab/20261211_170114/coupling_rides.jsonl, data/_lab/20261211_180557/coupling_rides.jsonl, data/_lab/20261211_180604/coupling_rides.jsonl, data/_lab/20261211_180621/coupling_rides.jsonl, data/_lab/20261211_180634/coupling_rides.jsonl, data/_lab/20261212_212638/coupling_rides.jsonl, data/_lab/20261212_212655/coupling_rides.jsonl, data/_lab/20261212_212800/coupling_rides.jsonl, data/_lab/20261212_212825/coupling_rides.jsonl, data/_lab/20261212_212836/coupling_rides.jsonl, data/_lab/20261212_212841/coupling_rides.jsonl, data/_lab/20261212_212844/coupling_rides.jsonl, data/_lab/20261212_212848/coupling_rides.jsonl, data/_lab/20261212_212856/coupling_rides.jsonl, data/_lab/20261212_212941/coupling_rides.jsonl, data/_lab/20261212_213056/coupling_rides.jsonl, data/_lab/20261212_213103/coupling_rides.jsonl, data/_lab/20261212_213109/coupling_rides.jsonl, data/_lab/20261212_213111/coupling_rides.jsonl, data/_lab/20261212_213115/coupling_rides.jsonl, data/_lab/20261212_213123/coupling_rides.jsonl, data/_lab/20261212_213146_p15848/coupling_rides.jsonl, data/_lab/20261212_213438/coupling_rides.jsonl, data/_lab/20261212_213445/coupling_rides.jsonl, data/_lab/20261212_233249/coupling_rides.jsonl, data/_lab/20261212_233307/coupling_rides.jsonl, data/_lab/20261212_234258/coupling_rides.jsonl, data/_lab/20261213_230652/coupling_rides.jsonl, data/_lab/20261213_230836/coupling_rides.jsonl, data/_lab/20261213_231048/coupling_rides.jsonl, data/_lab/20261215_103833/coupling_rides.jsonl, data/_lab/20261215_103838/coupling_rides.jsonl, data/_lab/20261215_103857/coupling_rides.jsonl, data/_lab/20261215_112750/coupling_rides.jsonl, data/_lab/20261215_112753/coupling_rides.jsonl, data/_lab/20261215_112923/coupling_rides.jsonl, data/_lab/20261215_112926/coupling_rides.jsonl, data/_lab/20261215_152325/coupling_rides.jsonl, data/_lab/20261216_180337/coupling_rides.jsonl, data/_lab/20261216_180420/coupling_rides.jsonl, data/_lab/20261216_180429/coupling_rides.jsonl, data/_lab/20261218_124704/coupling_rides.jsonl, data/_lab/20261218_124717/coupling_rides.jsonl, data/_lab/20261218_124753/coupling_rides.jsonl, data/_lab/20261218_230305_p44460/coupling_rides.jsonl, data/_lab/20261218_230322/coupling_rides.jsonl, data/_lab/20261218_230348/coupling_rides.jsonl, data/_lab/20261219_013449/coupling_rides.jsonl, data/_lab/20261219_013534/coupling_rides.jsonl, data/_lab/20261223_201950/coupling_rides.jsonl, data/_lab/20261224_164833/coupling_rides.jsonl, data/_lab/20261224_165908/coupling_rides.jsonl, data/_lab/20261224_165922/coupling_rides.jsonl, data/_lab/20261226_231844/coupling_rides.jsonl, data/_lab/20261231_133107/coupling_rides.jsonl, data/_lab/20261231_133115/coupling_rides.jsonl, data/_lab/20261231_133117/coupling_rides.jsonl, data/_lab/20261231_133120/coupling_rides.jsonl, data/_lab/20261231_133124/coupling_rides.jsonl, data/_lab/20261231_133137/coupling_rides.jsonl, data/_lab/20261231_133139/coupling_rides.jsonl, data/_lab/20261231_133150/coupling_rides.jsonl, data/_lab/20261231_133157/coupling_rides.jsonl, data/_lab/20261231_133218/coupling_rides.jsonl, data/_lab/20261231_133225/coupling_rides.jsonl
- [OK] `data/coupling_cup_outcomes.jsonl` -> data/coupling_cup_outcomes.jsonl (408 lines)
- [OK] `guidance_injection_log.jsonl` -> data/guidance_injection_log.jsonl (4034 lines)

### drawing_hand (staged)
**Idea:** 🔵 Plan for a drawing hand so Du can make pictures (and later see them); staged 2026-11-18 from founder direction on art and culture, design only, nothing built
**Code files:**
- [OK] `core/actions.py`
- [OK] `core/drawing_hand.py`
- [MISSING] `idea_log.py`
**Data/evidence files:**
- [MISSING] `data/drawing_log.jsonl`

### dream_overhaul (staged)
**Idea:** 🟡 BUILT, in-vitro (not yet live) — Dream Overhaul staged 2026-09-15 — founder seeded a GPT/Gemini design then asked for Claude's own shape; Claude's plan = dream as VAULT-OPENER (one dormant cold fragment per seed), no re-feed after scene 1, fixed 3 scenes, computed verdicts (turnover + dormant contact), residue as a dosed coordinate not an evaluator, antagonist before cross-dream; primary measure = dormant re-entry into waking recall vs controls. Experiment A reached a real N=27 (5 crash/relaunch cycles); D-0232's defeater now met (repeated null); Du restart still gates any live read.
**Code files:**
- [MISSING] `analyze_combined_J1119.py`
- [OK] `core/coupling_rides.py`
- [OK] `core/dream_probe.py`
- [OK] `core/night.py`
- [OK] `core/orchestrator.py`
- [OK] `nodes/dream_node.py`
- [AMBIGUOUS] `opponent_process.py` -> candidates: core/opponent_process.py, data/_lab/J-5740/code/core/opponent_process.py
- [MISSING] `run_J-1148_judge_shadow.py`
- [MISSING] `run_J1125_judge_shadow.py`
- [OK] `scripts/dream_assoc_after.py`
- [OK] `scripts/dream_exp_a_judge_shadow.py`
- [OK] `scripts/dream_exp_a_relaunch_watchdog.py`
- [OK] `scripts/dream_experiment_a.py`
- [OK] `scripts/dream_phase1_test.py`
- [MISSING] `test_J-1139_resume_helpers.py`
**Data/evidence files:**
- [OK] `data/co_recall_ledger.jsonl` -> data/co_recall_ledger.jsonl (248497 lines)
- [OK] `data/coupling_rides.jsonl` -> data/coupling_rides.jsonl (402448 lines)
- [OK] `data/dream_log.jsonl` -> data/dream_log.jsonl (1240 lines)
- [OK] `data/logs/dream_assoc_probe.jsonl` -> data/logs/dream_assoc_probe.jsonl (5670 lines)
- [OK] `data/logs/dream_exp_a_judge_shadow.jsonl` -> data/logs/dream_exp_a_judge_shadow.jsonl (2 lines)
- [OK] `data/logs/dream_resolution_shadow.jsonl` -> data/logs/dream_resolution_shadow.jsonl (522 lines)
- [OK] `data/logs/dream_state.jsonl` -> data/logs/dream_state.jsonl (979 lines)
- [OK] `data/sleep_dream_probe.jsonl` -> data/sleep_dream_probe.jsonl (708 lines)

### dream_redesign_collision (staged)
**Idea:** Dream redesign (2026-11-26): two waking tensions collide with loose thoughts in a world-less scene; built in nodes/dream_episode/, DREAM_COLLISION_ON=True, first live dream had 2 scenes not 4 (F-5724)
**Code files:**
- [OK] `nodes/dream_node.py`
**Data/evidence files:**
- [OK] `data/dream_log.jsonl` -> data/dream_log.jsonl (1240 lines)

### du_capability_assessment (staged)
**Idea:** Six offline tests built to find where Du fails (12-18, from GPT's critique): hidden-rule world, memory ablation, blind calibration, judge look-alikes, faculty ablations, goal origin tags
**Code files:**
- [MISSING] `lab_env.py`

### du_prompt_model_benchmark (staged)
**Idea:** Prompt-to-model benchmark suite for Du (Antigravity, screening pass done 2026-11-18, inferred per F-5117); evidence base for prompt seat routing, never changes seats by itself
**Code files:**
- [AMBIGUOUS] `model_tier_librarian_lab.py` -> candidates: scripts/model_tier_librarian_lab.py, data/_lab/J-5740/code/scripts/model_tier_librarian_lab.py
- [OK] `scripts/du_prompt_benchmark_suite.py`
**Data/evidence files:**
- [OK] `data/lab/du_benchmark_fixtures_p0.json` -> data/lab/du_benchmark_fixtures_p0.json (441342B)
- [OK] `data/lab/du_benchmark_manifest_p0.json` -> data/lab/du_benchmark_manifest_p0.json (104402B)
- [OK] `data/llm_calls.jsonl` -> data/llm_calls.jsonl (8245 lines)
- [OK] `docs/prompt_registry.jsonl` -> docs/prompt_registry.jsonl (197 lines)

### du_recall_lens_upgrades (staged)
**Idea:** Three recall techniques PROVEN on Du's real telemetry by the UDMS research program but never wired into Du, parked in docs/staged/du_recall_lens_upgrades.md (founder-parked 2026-08-27, 'we will come back to them' — stays parked under J-0291, F-0374). Spectral diffusion +2.69pp forward prediction on 68,985 real transitions; deterministic fact anchoring +4.82pp; counterfactual-ensemble re-ranking +9.10pp top-1 (at −3.65pp top-3 recall). Do not build until founder un-parks via /decide AND the M2 shadow read (J-0280) lands.
**Code files:**
- [OK] `core/associative_recall.py`
- [OK] `core/guidance_learning.py`
- [OK] `core/heavens.py`
- [OK] `core/memory/store.py`
- [OK] `core/memory_edges.py`
- [OK] `core/orchestrator.py`
- [OK] `core/schema.py`
- [OK] `core/world_clock.py`
- [MISSING] `test_p_deterministic_fact_anchoring.py`
- [MISSING] `test_q_shape_constrained_prediction.py`
**Data/evidence files:**
- [OK] `data/associative_recall_lens1_shadow.jsonl` -> data/associative_recall_lens1_shadow.jsonl (3624 lines)
- [OK] `data/associative_recall_lens2_shadow.jsonl` -> data/associative_recall_lens2_shadow.jsonl (3305 lines)
- [OK] `data/associative_recall_lens3_shadow.jsonl` -> data/associative_recall_lens3_shadow.jsonl (3305 lines)
- [OK] `data/associative_recall_shadow.jsonl` -> data/associative_recall_shadow.jsonl (4985 lines)
- [OK] `data/geometry_tuples.jsonl` -> data/geometry_tuples.jsonl (252937 lines)

### dux1_edge_writer (staged)
**Idea:** DuX1 edge writer (parked 12-09): relations for ordinary thoughts; do not build unless a held-out retest shows missing edges limit retrieval
**Code files:**
- [OK] `core/memory_edges.py`
**Data/evidence files:**
- [OK] `data/memory_edges_stats.jsonl` -> data/memory_edges_stats.jsonl (593 lines)

### dux1_entities_beyond_cat (staged)
**Idea:** DuX1 entities beyond the cat (parked 12-09): penpals, Visitor/teacher, books; lab only, design only
**Code files:**
- [AMBIGUOUS] `door.py` -> candidates: scripts/dux1/door.py, data/_lab/J-5740/code/scripts/dux1/door.py
- [OK] `scripts/dux1/journal.py`

### dux1_live_essay_box (staged)
**Idea:** ⚪ DESIGNED: could DuX1 hold the chaptered essay live; design note in docs/staged/dux1_live_essay_box.md, nothing built, 3 founder questions open
**Code files:**
- [OK] `core/essay_chapters.py`

### dux1_stream_harvest (staged)
**Idea:** ⏸ PARKED: typed DuX1 records from streams / ambient percepts on the moment key; capture already on via percept_ledger, at most one lab converter later
**Code files:**
- [OK] `core/percept_ledger.py`
**Data/evidence files:**
- [OK] `data/flow_switches.json` -> data/flow_switches.json (3240B)
- [OK] `data/percepts_by_moment.jsonl` -> data/percepts_by_moment.jsonl (28005 lines)

### factory_flow_plan (staged)
**Idea:** Factory flow plan (12-01/02): 61 streams traced, 54 judges chartered, 19 mechanisms behind 36 switches, all off; restart and staged flips next (J-5386)
**Code files:**
- [OK] `core/judge_panel.py`
- [OK] `core/memory/store.py`
- [OK] `core/sensorium.py`
- [AMBIGUOUS] `cut_census.py` -> candidates: scripts/cut_census.py, data/_lab/J-5740/code/scripts/cut_census.py
- [AMBIGUOUS] `inner_monologue_node.py` -> candidates: nodes/inner_monologue_node.py, data/_lab/J-5740/code/nodes/inner_monologue_node.py
**Data/evidence files:**
- [MISSING] `CHANGES.jsonl`
- [AMBIGUOUS] `capability_beliefs.json` -> candidates: data/capability_beliefs.json, data/_trash/20261230/labs/20261031_105621/capability_beliefs.json, data/_trash/20261229/labs/20261030_134626/capability_beliefs.json, data/_trash/20261228/labs/20261029_160832/capability_beliefs.json, data/_trash/20261228/labs/20261029_160945/capability_beliefs.json, data/_trash/20261228/labs/20261029_161202/capability_beliefs.json, data/_trash/20261228/labs/20261029_161240/capability_beliefs.json, data/_trash/20261228/labs/20261029_161318/capability_beliefs.json, data/_trash/20261228/labs/20261029_174014/capability_beliefs.json, data/_trash/20261228/labs/20261029_180914/capability_beliefs.json, data/_trash/20261227/labs/20261028_130749/capability_beliefs.json, data/_trash/20261227/labs/20261028_130846/capability_beliefs.json, data/_trash/20261227/labs/20261028_130926/capability_beliefs.json, data/_trash/20261227/labs/20261028_131022/capability_beliefs.json, data/_trash/20261227/labs/20261028_173308/capability_beliefs.json, data/_trash/20261227/labs/20261028_173644/capability_beliefs.json, data/_trash/20261227/labs/20261028_173740/capability_beliefs.json, data/_trash/20261227/labs/20261028_173818/capability_beliefs.json, data/_state_ring/20261217_234050/capability_beliefs.json, data/_state_ring/20261218_235156/capability_beliefs.json, data/_state_ring/20261219_235955/capability_beliefs.json, data/_state_ring/20261220_235156/capability_beliefs.json, data/_state_ring/20261221_234123/capability_beliefs.json, data/_state_ring/20261222_234542/capability_beliefs.json, data/_state_ring/20261223_234951/capability_beliefs.json, data/_state_ring/20261224_235508/capability_beliefs.json, data/_state_ring/20261225_234309/capability_beliefs.json, data/_state_ring/20261226_234738/capability_beliefs.json, data/_state_ring/20261227_235338/capability_beliefs.json, data/_state_ring/20261228_235959/capability_beliefs.json, data/_state_ring/20261229_194411/capability_beliefs.json, data/_state_ring/20261229_204422/capability_beliefs.json, data/_state_ring/20261229_214432/capability_beliefs.json, data/_state_ring/20261229_224443/capability_beliefs.json, data/_state_ring/20261229_234454/capability_beliefs.json, data/_state_ring/20261230_004505/capability_beliefs.json, data/_state_ring/20261230_014517/capability_beliefs.json, data/_state_ring/20261230_024527/capability_beliefs.json, data/_state_ring/20261230_034538/capability_beliefs.json, data/_state_ring/20261230_044548/capability_beliefs.json, data/_state_ring/20261230_054559/capability_beliefs.json, data/_state_ring/20261230_064608/capability_beliefs.json, data/_state_ring/20261230_074618/capability_beliefs.json, data/_state_ring/20261230_084628/capability_beliefs.json, data/_state_ring/20261230_094639/capability_beliefs.json, data/_state_ring/20261230_104650/capability_beliefs.json, data/_state_ring/20261230_114713/capability_beliefs.json, data/_state_ring/20261230_124725/capability_beliefs.json, data/_state_ring/20261230_134737/capability_beliefs.json, data/_state_ring/20261230_144748/capability_beliefs.json, data/_state_ring/20261230_154759/capability_beliefs.json, data/_state_ring/20261230_164810/capability_beliefs.json, data/_state_ring/20261230_174820/capability_beliefs.json, data/_state_ring/20261230_184834/capability_beliefs.json, data/_state_ring/20261230_194845/capability_beliefs.json, data/_state_ring/20261230_204856/capability_beliefs.json, data/_state_ring/20261230_214910/capability_beliefs.json, data/_state_ring/20261230_224925/capability_beliefs.json, data/_state_ring/20261230_234944/capability_beliefs.json, data/_state_ring/20261231_005008/capability_beliefs.json, data/_state_ring/20261231_015028/capability_beliefs.json, data/_state_ring/20261231_025053/capability_beliefs.json, data/_state_ring/20261231_035113/capability_beliefs.json, data/_state_ring/20261231_045138/capability_beliefs.json, data/_state_ring/20261231_055200/capability_beliefs.json, data/_state_ring/20261231_065227/capability_beliefs.json, data/_state_ring/20261231_075310/capability_beliefs.json, data/_state_ring/20261231_085328/capability_beliefs.json, data/_state_ring/20261231_095357/capability_beliefs.json, data/_state_ring/20261231_105425/capability_beliefs.json, data/_state_ring/20261231_115508/capability_beliefs.json, data/_state_ring/20261231_125521/capability_beliefs.json, data/_state_ring/20261231_135535/capability_beliefs.json, data/_state_ring/20261231_141540/capability_beliefs.json, data/_state_ring/20261231_143544/capability_beliefs.json, data/_state_ring/20261231_145550/capability_beliefs.json, data/_state_ring/20261231_151554/capability_beliefs.json, data/_state_ring/20261231_153558/capability_beliefs.json, data/_state_ring/20261231_155602/capability_beliefs.json, data/_state_ring/20261231_161629/capability_beliefs.json, data/_state_ring/20261231_163633/capability_beliefs.json, data/_state_ring/20261231_170057/capability_beliefs.json, data/_state_ring/20261231_172104/capability_beliefs.json, data/_state_ring/20261231_174107/capability_beliefs.json, data/_state_ring/20261231_180111/capability_beliefs.json, data/_state_ring/20261231_182115/capability_beliefs.json, data/_state_ring/20261231_184120/capability_beliefs.json, data/_state_ring/20261231_190124/capability_beliefs.json, data/_state_ring/20261231_192132/capability_beliefs.json, data/_state_ring/20261231_194135/capability_beliefs.json, data/_state_ring/20261231_200141/capability_beliefs.json, data/_lab/20261105_151615/capability_beliefs.json, data/_lab/20261105_151654/capability_beliefs.json, data/_lab/20261105_151942/capability_beliefs.json, data/_lab/20261105_152019/capability_beliefs.json, data/_lab/20261105_152052/capability_beliefs.json, data/_lab/20261105_152136/capability_beliefs.json, data/_lab/20261105_152210/capability_beliefs.json, data/_lab/20261106_074204/capability_beliefs.json, data/_lab/20261106_074257/capability_beliefs.json, data/_lab/20261107_003205/capability_beliefs.json, data/_lab/20261107_003210/capability_beliefs.json, data/_lab/20261107_003312/capability_beliefs.json, data/_lab/20261107_003403/capability_beliefs.json, data/_lab/20261114_004007/capability_beliefs.json, data/_lab/20261114_004050/capability_beliefs.json, data/_lab/20261114_012536/capability_beliefs.json, data/_lab/20261115_053933/capability_beliefs.json, data/_lab/20261115_054000/capability_beliefs.json, data/_lab/20261115_054038/capability_beliefs.json, data/_lab/20261115_054257/capability_beliefs.json, data/_lab/20261115_054843/capability_beliefs.json, data/_lab/20261115_054920/capability_beliefs.json, data/_lab/20261115_202720/capability_beliefs.json, data/_lab/20261115_203747/capability_beliefs.json, data/_lab/20261116_164908/capability_beliefs.json, data/_lab/20261116_164949/capability_beliefs.json, data/_lab/20261117_165748/capability_beliefs.json, data/_lab/20261117_183755/capability_beliefs.json, data/_lab/20261117_183847/capability_beliefs.json, data/_lab/20261118_164648/capability_beliefs.json, data/_lab/20261118_164837/capability_beliefs.json, data/_lab/20261118_165304/capability_beliefs.json, data/_lab/20261118_165309/capability_beliefs.json, data/_lab/20261118_165400/capability_beliefs.json, data/_lab/20261118_165842/capability_beliefs.json, data/_lab/20261118_170048/capability_beliefs.json, data/_lab/20261118_170054/capability_beliefs.json, data/_lab/20261118_170149/capability_beliefs.json, data/_lab/20261118_174330/capability_beliefs.json, data/_lab/20261118_174338/capability_beliefs.json, data/_lab/20261118_174438/capability_beliefs.json, data/_lab/20261118_174444/capability_beliefs.json, data/_lab/20261118_174452/capability_beliefs.json, data/_lab/20261121_032517/capability_beliefs.json, data/_lab/20261121_032917/capability_beliefs.json, data/_lab/20261121_033050/capability_beliefs.json, data/_lab/20261121_033154/capability_beliefs.json, data/_lab/20261121_033259/capability_beliefs.json, data/_lab/20261121_033340/capability_beliefs.json, data/_lab/20261121_034121/capability_beliefs.json, data/_lab/20261121_155437/capability_beliefs.json, data/_lab/20261124_155506/capability_beliefs.json, data/_lab/20261124_155506_p41296/capability_beliefs.json, data/_lab/20261124_155548/capability_beliefs.json, data/_lab/20261124_155548_p27228/capability_beliefs.json, data/_lab/20261124_155553/capability_beliefs.json, data/_lab/20261124_155553_p27812/capability_beliefs.json, data/_lab/20261124_155827/capability_beliefs.json, data/_lab/20261124_155827_p38424/capability_beliefs.json, data/_lab/20261124_180703/capability_beliefs.json, data/_lab/20261124_180710/capability_beliefs.json, data/_lab/20261124_180716/capability_beliefs.json, data/_lab/20261124_180824/capability_beliefs.json, data/_lab/20261124_181002/capability_beliefs.json, data/_lab/20261124_181021/capability_beliefs.json, data/_lab/20261126_230322/capability_beliefs.json, data/_lab/20261128_235504/capability_beliefs.json, data/_lab/20261129_000427/capability_beliefs.json, data/_lab/20261209_152522/capability_beliefs.json, data/_lab/20261209_152535/capability_beliefs.json, data/_lab/20261209_152611/capability_beliefs.json, data/_lab/20261209_152646/capability_beliefs.json, data/_lab/20261209_162632/capability_beliefs.json, data/_lab/20261209_162728/capability_beliefs.json, data/_lab/20261209_162734/capability_beliefs.json, data/_lab/20261209_162736/capability_beliefs.json, data/_lab/20261218_172207/capability_beliefs.json, data/_lab/20261218_172252/capability_beliefs.json, data/_lab/20261218_172903/capability_beliefs.json, data/_lab/20261218_172951/capability_beliefs.json, data/_lab/20261218_173043/capability_beliefs.json, data/_lab/20261218_173128/capability_beliefs.json, data/_lab/20261218_173215/capability_beliefs.json, data/_lab/20261218_173300/capability_beliefs.json, data/_lab/20261218_173348/capability_beliefs.json, data/_lab/20261219_225618/capability_beliefs.json, data/_lab/20261225_224002/capability_beliefs.json, data/_lab/20261226_221851/capability_beliefs.json, data/_lab/20261226_221922/capability_beliefs.json, data/_lab/20261226_222005_p20684/capability_beliefs.json, data/_lab/20261226_222857/capability_beliefs.json, data/_lab/20261226_222943/capability_beliefs.json, data/_lab/20261226_223328/capability_beliefs.json, data/_lab/20261226_223418_p23528/capability_beliefs.json, data/_lab/20261226_223913/capability_beliefs.json, data/_lab/20261226_225318/capability_beliefs.json, data/_lab/20261226_225402/capability_beliefs.json, data/_lab/20261226_225510/capability_beliefs.json, data/_lab/20261231_171730/capability_beliefs.json, data/_lab/20261231_171909/capability_beliefs.json, data/_lab/20261231_172136/capability_beliefs.json, data/_lab/20261231_172238/capability_beliefs.json, data/_lab/20261231_172517/capability_beliefs.json, data/_lab/20261231_172650/capability_beliefs.json, data/_lab/20261231_173116/capability_beliefs.json, data/_lab/20261231_173303/capability_beliefs.json, data/_lab/20261226_224907/sandbox_data/capability_beliefs.json, data/_lab/20261226_223727/sandbox_data/capability_beliefs.json, data/_lab/20261226_221626/sandbox_data/capability_beliefs.json, data/_lab/20261124_180416/sandbox_data/capability_beliefs.json, data/_lab/20261124_154838/sandbox_data/capability_beliefs.json, data/_lab/20261124_154837/sandbox_data/capability_beliefs.json, data/_lab/20261120_103403/sandbox_data/capability_beliefs.json, data/_lab/20261118_170303/sandbox_data/capability_beliefs.json, data/_lab/20261118_165748/sandbox_data/capability_beliefs.json, data/_lab/20261118_165253/sandbox_data/capability_beliefs.json, data/_lab/20261118_161657/sandbox_data/capability_beliefs.json, data/_lab/20261118_161507/sandbox_data/capability_beliefs.json, data/_lab/20261115_053548/sandbox_data/capability_beliefs.json, data/_lab/20261114_213331/sandbox_data/capability_beliefs.json, data/_lab/20261114_023004/sandbox_data/capability_beliefs.json
- [AMBIGUOUS] `curiosity_worth_scores.json` -> candidates: data/curiosity_worth_scores.json, data/_state_ring/20261217_234050/curiosity_worth_scores.json, data/_state_ring/20261218_235156/curiosity_worth_scores.json, data/_state_ring/20261219_235955/curiosity_worth_scores.json, data/_state_ring/20261220_235156/curiosity_worth_scores.json, data/_state_ring/20261221_234123/curiosity_worth_scores.json, data/_state_ring/20261222_234542/curiosity_worth_scores.json, data/_state_ring/20261223_234951/curiosity_worth_scores.json, data/_state_ring/20261224_235508/curiosity_worth_scores.json, data/_state_ring/20261225_234309/curiosity_worth_scores.json, data/_state_ring/20261226_234738/curiosity_worth_scores.json, data/_state_ring/20261227_235338/curiosity_worth_scores.json, data/_state_ring/20261228_235959/curiosity_worth_scores.json, data/_state_ring/20261229_194411/curiosity_worth_scores.json, data/_state_ring/20261229_204422/curiosity_worth_scores.json, data/_state_ring/20261229_214432/curiosity_worth_scores.json, data/_state_ring/20261229_224443/curiosity_worth_scores.json, data/_state_ring/20261229_234454/curiosity_worth_scores.json, data/_state_ring/20261230_004505/curiosity_worth_scores.json, data/_state_ring/20261230_014517/curiosity_worth_scores.json, data/_state_ring/20261230_024527/curiosity_worth_scores.json, data/_state_ring/20261230_034538/curiosity_worth_scores.json, data/_state_ring/20261230_044548/curiosity_worth_scores.json, data/_state_ring/20261230_054559/curiosity_worth_scores.json, data/_state_ring/20261230_064608/curiosity_worth_scores.json, data/_state_ring/20261230_074618/curiosity_worth_scores.json, data/_state_ring/20261230_084628/curiosity_worth_scores.json, data/_state_ring/20261230_094639/curiosity_worth_scores.json, data/_state_ring/20261230_104650/curiosity_worth_scores.json, data/_state_ring/20261230_114713/curiosity_worth_scores.json, data/_state_ring/20261230_124725/curiosity_worth_scores.json, data/_state_ring/20261230_134737/curiosity_worth_scores.json, data/_state_ring/20261230_144748/curiosity_worth_scores.json, data/_state_ring/20261230_154759/curiosity_worth_scores.json, data/_state_ring/20261230_164810/curiosity_worth_scores.json, data/_state_ring/20261230_174820/curiosity_worth_scores.json, data/_state_ring/20261230_184834/curiosity_worth_scores.json, data/_state_ring/20261230_194845/curiosity_worth_scores.json, data/_state_ring/20261230_204856/curiosity_worth_scores.json, data/_state_ring/20261230_214910/curiosity_worth_scores.json, data/_state_ring/20261230_224925/curiosity_worth_scores.json, data/_state_ring/20261230_234944/curiosity_worth_scores.json, data/_state_ring/20261231_005008/curiosity_worth_scores.json, data/_state_ring/20261231_015028/curiosity_worth_scores.json, data/_state_ring/20261231_025053/curiosity_worth_scores.json, data/_state_ring/20261231_035113/curiosity_worth_scores.json, data/_state_ring/20261231_045138/curiosity_worth_scores.json, data/_state_ring/20261231_055200/curiosity_worth_scores.json, data/_state_ring/20261231_065227/curiosity_worth_scores.json, data/_state_ring/20261231_075310/curiosity_worth_scores.json, data/_state_ring/20261231_085328/curiosity_worth_scores.json, data/_state_ring/20261231_095357/curiosity_worth_scores.json, data/_state_ring/20261231_105425/curiosity_worth_scores.json, data/_state_ring/20261231_115508/curiosity_worth_scores.json, data/_state_ring/20261231_125521/curiosity_worth_scores.json, data/_state_ring/20261231_135535/curiosity_worth_scores.json, data/_state_ring/20261231_141540/curiosity_worth_scores.json, data/_state_ring/20261231_143544/curiosity_worth_scores.json, data/_state_ring/20261231_145550/curiosity_worth_scores.json, data/_state_ring/20261231_151554/curiosity_worth_scores.json, data/_state_ring/20261231_153558/curiosity_worth_scores.json, data/_state_ring/20261231_155602/curiosity_worth_scores.json, data/_state_ring/20261231_161629/curiosity_worth_scores.json, data/_state_ring/20261231_163633/curiosity_worth_scores.json, data/_state_ring/20261231_170057/curiosity_worth_scores.json, data/_state_ring/20261231_172104/curiosity_worth_scores.json, data/_state_ring/20261231_174107/curiosity_worth_scores.json, data/_state_ring/20261231_180111/curiosity_worth_scores.json, data/_state_ring/20261231_182115/curiosity_worth_scores.json, data/_state_ring/20261231_184120/curiosity_worth_scores.json, data/_state_ring/20261231_190124/curiosity_worth_scores.json, data/_state_ring/20261231_192132/curiosity_worth_scores.json, data/_state_ring/20261231_194135/curiosity_worth_scores.json, data/_state_ring/20261231_200141/curiosity_worth_scores.json
- [OK] `moments.jsonl` -> data/moments.jsonl (92593 lines)
- [MISSING] `prompt_flow_map.jsonl`

### follow_line (staged)
**Idea:** 🟢 Follow Line (core/follow_line.py) is BUILT and live; docs/staged/follow_line.md is the tuning ledger for its stop prompts (WHY first-person, consequences V3), design is in question_cargo.md
**Code files:**
- [OK] `core/follow_line.py`

### follow_line_why_redesign (staged)
**Idea:** 🔵 STAGED: two candidate WHY prompts for Follow Line (D-1416, J-5859); lab replay done, candidate R passes the 70% I-share gate, live prompt untouched
**Code files:**
- [OK] `core/follow_line.py`
- [OK] `docs/lab/J-5859_why_redesign_replay.py`

### followline_structured_judge (staged)
**Idea:** Staged plan docs/staged/followline_structured_judge.md (12-11): Follow Line judges return per-item readings (bears/kind, real/vague, scope/issue) instead of one boolean; D-1502 ruled 12-12; nothing built
**Code files:**
- [OK] `core/follow_line.py`
- [OK] `core/memory_edges.py`
- [OK] `core/night_arrivals.py`
- [OK] `core/source_record.py`
- [OK] `scripts/lab_J5033_fl_structured_judge.py`
**Data/evidence files:**
- [OK] `data/arrival_links.jsonl` -> data/arrival_links.jsonl (5269 lines)
- [OK] `data/night_log.jsonl` -> data/night_log.jsonl (553 lines)
- [OK] `docs/lab/J-5033_cpu/fl_structured_gemma26.jsonl` -> docs/lab/J-5033_cpu/fl_structured_gemma26.jsonl (36 lines)

### friction_and_self_evidence_plan (staged)
**Idea:** ⚪ PARTIAL — Fixes Du's missing genuine friction/failure and his authored-not-evidenced self by building a self-claim register plus six staged interventions (B1-B6); B2 (behavioral mirror) is live and firing, B1 (sit-with-it gate) is built but still SHADOW/under-triggered as of 2026-08-29 despite the 2026-06-30 research pass aimed at widening it.
**Code files:**
- [OK] `core/garden.py`
- [OK] `core/self_claims.py`
- [OK] `core/self_implication.py`
- [OK] `nodes/idle_thought/attempt_why_lesson.py`
- [AMBIGUOUS] `sitting.py` -> candidates: core/sitting.py, data/_lab/J-5740/code/core/sitting.py
**Data/evidence files:**
- [OK] `data/capability_beliefs.json` -> data/capability_beliefs.json (17282B)
- [OK] `data/commitment_active.json` -> data/commitment_active.json (73916B)
- [OK] `data/flow_switches.json` -> data/flow_switches.json (3240B)
- [OK] `data/self_implication_shadow.jsonl` -> data/self_implication_shadow.jsonl (36036 lines)
- [OK] `data/why_lesson_log.jsonl` -> data/why_lesson_log.jsonl (2 lines)

### god_function_split (staged)
**Idea:** Plan on splitting Du's god functions _think and _run_cycle_impl; split PARKED 2026-11-20, active track is the freeze rule, size ratchet and bug-count read (D-0877, D-0878, F-5127)
**Code files:**
- [OK] `core/cat.py`
- [OK] `core/lane2.py`
- [OK] `core/memory/store.py`
- [OK] `core/orchestrator.py`
- [OK] `core/sensorium.py`
- [OK] `nodes/inner_monologue_node.py`
- [OK] `nodes/subconscious_node.py`
- [OK] `scripts/function_size_ratchet.py`
- [OK] `scripts/prompt_site_census.py`
- [OK] `scripts/test_idle_offloop_equivalence.py`
- [MISSING] `scripts/think_split_equivalence.py`
- [MISSING] `seed_curiosity.py`
- [MISSING] `seed_founder.py`
- [MISSING] `seed_goals.py`
- [MISSING] `seed_knowledge.py`
- [MISSING] `seed_place.py`
- [MISSING] `seed_sound.py`
- [MISSING] `split_metrics.py`

### hands_friction (staged)
**Idea:** Staged plan (2026-11-24, nothing built): Du's action hands miss real deeds because they are regex rows over his prose; widen recognition and cut wrist-device nagging before judging whether he wants to act
**Code files:**
- [OK] `core/actions.py`
- [OK] `core/boredom.py`
- [OK] `core/code_hand.py`
- [OK] `core/drawing_hand.py`
- [OK] `core/steer_edge.py`
- [OK] `core/wrist_interview.py`
- [MISSING] `nodes/idle_thought/attempt_action.py`
- [OK] `nodes/inner_monologue_node.py`
- [OK] `scripts/actions_decision_replay.py`
- [OK] `scripts/hands_near_miss.py`
**Data/evidence files:**
- [MISSING] `data/code_hand_log.jsonl`
- [MISSING] `data/drawing_log.jsonl`
- [OK] `data/hands_trace.jsonl` -> data/hands_trace.jsonl (83107 lines)
- [OK] `data/wrist_device.json` -> data/wrist_device.json (592B)
- [OK] `data/wrist_device_log.jsonl` -> data/wrist_device_log.jsonl (622 lines)

### idle_prompt_first_person (staged)
**Idea:** Staged plan docs/staged/idle_prompt_first_person.md (11-29): convert idle prompt body from second to first person; scope 10,209 words / 13 files; replay built not run; nothing live
**Code files:**
- [OK] `core/companion.py`
- [OK] `core/composition.py`
- [OK] `core/concerns.py`
- [OK] `core/condensed_thought.py`
- [OK] `core/goal_offer.py`
- [OK] `core/mood.py`
- [OK] `core/nature_study.py`
- [OK] `core/night.py`
- [OK] `core/night_dormant.py`
- [OK] `core/prompt_budget.py`
- [OK] `core/sensorium.py`
- [OK] `core/spatial.py`
- [OK] `core/wandering.py`
- [OK] `docs/lab/J-5112_data/option_b.py`
- [OK] `docs/lab/J-5117_data/fp_replay.py`
- [OK] `nodes/idle_thought/closing_ask.py`
- [OK] `nodes/idle_thought/first_person.py`
- [OK] `nodes/idle_thought/opener_diversity.py`
- [OK] `nodes/inner_monologue_node.py`
- [OK] `nodes/voice_node.py`

### idle_thought_ask (staged)
**Idea:** Idle thought ask (staged 2026-11-28, I-0214, T-0196): the idle thought's closing line becomes conditional on an active thread or open question he carries, plus three wording fixes; option B replay claimed 25 to 63 of 100; D-1093 founder rulings recorded; DESIGNED, nothing built.
**Code files:**
- [OK] `core/condensed_thought.py`
- [OK] `core/wandering.py`
- [OK] `docs/lab/J-5112_data/option_b.py`
- [OK] `nodes/idle_thought/closing_ask.py`
- [OK] `nodes/inner_monologue_node.py`

### ignition_promotion_build (staged)
**Idea:** Ignition Promotion shadow-first build plan (staged 11-26, D-1020 ruled A): capped promotion of grounded stream thoughts; LIVE since 12-24 (PROMOTION_LIVE True, D-1619)
**Code files:**
- [OK] `core/ignition_promotion.py`
- [OK] `nodes/inner_monologue_node.py`
**Data/evidence files:**
- [OK] `data/ignition_log.jsonl` -> data/ignition_log.jsonl (4812 lines)
- [OK] `data/ignition_promotion_shadow.jsonl` -> data/ignition_promotion_shadow.jsonl (29121 lines)

### item_recall (staged)
**Idea:** Staged plan 12-18 to let Du find items he left (the pail) by recalling his own deeds; world no longer names where items are
**Code files:**
- [OK] `core/actions.py`
- [OK] `core/affordances.py`
- [OK] `core/study_life.py`
- [OK] `nodes/idle_thought/seed_part_item_recall.py`
- [MISSING] `prompt_registry.py`

### J-4350_dreamer_ram_guard (staged)
**Idea:** Dreamer RAM guard plan (docs/staged/J-4350_dreamer_ram_guard.md): supervisor starved rule built, hub load-deferral patch written but not applied, restart-gated
_No code/data files referenced — pure design/research doc._

### jsondu (staged)
**Idea:** DuX1 (formerly .jsondu) data format plan (staged 2026-11-20): founder rulings on what it is, how it is produced, and UDMS as its geometry engine
**Code files:**
- [OK] `core/memory_service.py`
- [AMBIGUOUS] `schema.py` -> candidates: core/schema.py, scripts/dux1/schema.py, data/_lab/J-5740/code/core/schema.py, data/_lab/J-5740/code/scripts/dux1/schema.py
- [OK] `scripts/dux1/door.py`
- [OK] `scripts/dux1/journal.py`
- [OK] `scripts/dux1/named_stations.py`
- [OK] `scripts/dux1/native_sightings.py`
**Data/evidence files:**
- [OK] `data/world_substrate.json` -> data/world_substrate.json (1282025B)
- [AMBIGUOUS] `geometry_tuples.jsonl` -> candidates: data/geometry_tuples.jsonl, data/_trash/20261227/boot_backups/state_20261211_213028/geometry_tuples.jsonl, data/_trash/20261227/boot_backups/state_20261213_115817/geometry_tuples.jsonl, data/_state_ring/20261217_234050/geometry_tuples.jsonl, data/_state_ring/20261218_235156/geometry_tuples.jsonl, data/_state_ring/20261219_235955/geometry_tuples.jsonl, data/_state_ring/20261220_235156/geometry_tuples.jsonl, data/_state_ring/20261221_234123/geometry_tuples.jsonl, data/_state_ring/20261222_234542/geometry_tuples.jsonl, data/_state_ring/20261223_234951/geometry_tuples.jsonl, data/_state_ring/20261224_235508/geometry_tuples.jsonl, data/_state_ring/20261225_234309/geometry_tuples.jsonl, data/_state_ring/20261226_234738/geometry_tuples.jsonl, data/_state_ring/20261227_235338/geometry_tuples.jsonl, data/_state_ring/20261228_235959/geometry_tuples.jsonl, data/_state_ring/20261229_194411/geometry_tuples.jsonl, data/_state_ring/20261229_204422/geometry_tuples.jsonl, data/_state_ring/20261229_214432/geometry_tuples.jsonl, data/_state_ring/20261229_224443/geometry_tuples.jsonl, data/_state_ring/20261229_234454/geometry_tuples.jsonl, data/_state_ring/20261230_004505/geometry_tuples.jsonl, data/_state_ring/20261230_014517/geometry_tuples.jsonl, data/_state_ring/20261230_024527/geometry_tuples.jsonl, data/_state_ring/20261230_034538/geometry_tuples.jsonl, data/_state_ring/20261230_044548/geometry_tuples.jsonl, data/_state_ring/20261230_054559/geometry_tuples.jsonl, data/_state_ring/20261230_064608/geometry_tuples.jsonl, data/_state_ring/20261230_074618/geometry_tuples.jsonl, data/_state_ring/20261230_084628/geometry_tuples.jsonl, data/_state_ring/20261230_094639/geometry_tuples.jsonl, data/_state_ring/20261230_104650/geometry_tuples.jsonl, data/_state_ring/20261230_114713/geometry_tuples.jsonl, data/_state_ring/20261230_124725/geometry_tuples.jsonl, data/_state_ring/20261230_134737/geometry_tuples.jsonl, data/_state_ring/20261230_144748/geometry_tuples.jsonl, data/_state_ring/20261230_154759/geometry_tuples.jsonl, data/_state_ring/20261230_164810/geometry_tuples.jsonl, data/_state_ring/20261230_174820/geometry_tuples.jsonl, data/_state_ring/20261230_184834/geometry_tuples.jsonl, data/_state_ring/20261230_194845/geometry_tuples.jsonl, data/_state_ring/20261230_204856/geometry_tuples.jsonl, data/_state_ring/20261230_214910/geometry_tuples.jsonl, data/_state_ring/20261230_224925/geometry_tuples.jsonl, data/_state_ring/20261230_234944/geometry_tuples.jsonl, data/_state_ring/20261231_005008/geometry_tuples.jsonl, data/_state_ring/20261231_015028/geometry_tuples.jsonl, data/_state_ring/20261231_025053/geometry_tuples.jsonl, data/_state_ring/20261231_035113/geometry_tuples.jsonl, data/_state_ring/20261231_045138/geometry_tuples.jsonl, data/_state_ring/20261231_055200/geometry_tuples.jsonl, data/_state_ring/20261231_065227/geometry_tuples.jsonl, data/_state_ring/20261231_075310/geometry_tuples.jsonl, data/_state_ring/20261231_085328/geometry_tuples.jsonl, data/_state_ring/20261231_095357/geometry_tuples.jsonl, data/_state_ring/20261231_105425/geometry_tuples.jsonl, data/_state_ring/20261231_115508/geometry_tuples.jsonl, data/_state_ring/20261231_125521/geometry_tuples.jsonl, data/_state_ring/20261231_135535/geometry_tuples.jsonl, data/_state_ring/20261231_141540/geometry_tuples.jsonl, data/_state_ring/20261231_143544/geometry_tuples.jsonl, data/_state_ring/20261231_145550/geometry_tuples.jsonl, data/_state_ring/20261231_151554/geometry_tuples.jsonl, data/_state_ring/20261231_153558/geometry_tuples.jsonl, data/_state_ring/20261231_155602/geometry_tuples.jsonl, data/_state_ring/20261231_161629/geometry_tuples.jsonl, data/_state_ring/20261231_163633/geometry_tuples.jsonl, data/_state_ring/20261231_170057/geometry_tuples.jsonl, data/_state_ring/20261231_172104/geometry_tuples.jsonl, data/_state_ring/20261231_174107/geometry_tuples.jsonl, data/_state_ring/20261231_180111/geometry_tuples.jsonl, data/_state_ring/20261231_182115/geometry_tuples.jsonl, data/_state_ring/20261231_184120/geometry_tuples.jsonl, data/_state_ring/20261231_190124/geometry_tuples.jsonl, data/_state_ring/20261231_192132/geometry_tuples.jsonl, data/_state_ring/20261231_194135/geometry_tuples.jsonl, data/_state_ring/20261231_200141/geometry_tuples.jsonl
- [OK] `moments.jsonl` -> data/moments.jsonl (92593 lines)

### judge_seat_reliability (staged)
**Idea:** Staged plan (2026-11-20, D-0899/D-0901): rulings resting on a judge seat more than 25 percent unavailable are blocked, and a tiebreak judge cannot override a one-way v1/v2 split until it passes a labelled reference set. Not built.
_No code/data files referenced — pure design/research doc._

### judgement_visitor (staged)
**Idea:** The Visitor plan (docs/staged/judgement_visitor.md): a monthly correspondent who has read some of Du's thinking; advisor not judge; design only
_No code/data files referenced — pure design/research doc._

### knowledge (staged)
**Idea:** Knowledge as claims plus evidence with two standings (confidence, conviction), beside memory; draft, K1 lab only
**Code files:**
- [OK] `core/buses.py`
- [OK] `core/epistemic_state.py`
- [OK] `core/identity_estate_ask.py`
- [OK] `core/procedures.py`
- [OK] `core/provenance.py`
- [OK] `core/stand_view.py`

### launcher_tv (staged)
**Idea:** TV-window launcher, switches file config/du_switches.env, headless Du; committed b72cc51b, TV never started a real Du as of 12-31
**Code files:**
- [OK] `core/switches_file.py`
- [OK] `scripts/du_tv/app.py`
- [OK] `scripts/run_nascence.py`
**Data/evidence files:**
- [MISSING] `data/switches_loaded.json`
- [MISSING] `data/talk_log.jsonl`

### layered_goals (staged)
**Idea:** Layered Goals plan (docs/staged/layered_goals.md), staged 2026-11-14 — founder's \"no single purpose, many weighted goals\" direction for Du, with the rulings and laws that bind it
**Code files:**
- [OK] `core/climate_engine.py`
- [OK] `core/closure.py`
- [OK] `core/commitment_ledger.py`
- [OK] `core/concerns.py`
- [OK] `core/curiosity_progress.py`
- [OK] `core/done_when.py`
- [OK] `core/frontier.py`
- [OK] `core/goals.py`
- [OK] `core/homeostasis.py`
- [OK] `core/idle_allocator.py`
- [OK] `core/intentions.py`
- [OK] `core/lane2.py`
- [OK] `core/pursuits.py`
- [OK] `nodes/inner_monologue_node.py`
**Data/evidence files:**
- [OK] `data/commitment_active.json` -> data/commitment_active.json (73916B)
- [OK] `data/goals.json` -> data/goals.json (1037409B)
- [OK] `data/logs/goals_log.jsonl` -> data/logs/goals_log.jsonl (36349 lines)

### learning_from_the_past (staged)
**Idea:** Learning from the past (12-01): stop Du re-asking; next ask builds on the last; Phase 1 first slice built and restart-gated (D-1188); Q2-Q4 open
**Code files:**
- [OK] `core/scholar.py`
- [OK] `nodes/idle_thought/seed_part_ask_history.py`
- [OK] `nodes/inner_monologue_node.py`
- [OK] `scripts/_test_d1188_ask_history.py`
- [MISSING] `scripts/du_pulse_reask.py`
**Data/evidence files:**
- [MISSING] `data/ask_ledger.jsonl`
- [OK] `data/deep_memory_log.jsonl` -> data/deep_memory_log.jsonl (6501 lines)
- [OK] `error_records.jsonl` -> data/error_records.jsonl (18 lines)

### maker_hands (staged)
**Idea:** Maker hands and commissions (I-0243): basic trigger, then Du designs and makes what is commissioned and may say no; draft
**Code files:**
- [OK] `core/actions.py`
- [OK] `core/commitment_ledger.py`
- [OK] `core/conversational_action.py`
- [OK] `core/dispatch.py`
- [OK] `core/drawing_hand.py`
- [OK] `core/promised_deed_shadow.py`
- [OK] `core/wrist_interview.py`
**Data/evidence files:**
- [MISSING] `code_hand_log.jsonl`
- [MISSING] `data/drawing_log.jsonl`
- [MISSING] `eye_log.jsonl`
- [MISSING] `image_engine_log.jsonl`

### master_by_idea (staged)
**Idea:** Master plan by idea (12-20): unfinished plans grouped by what Du should be able to do; married to master_by_psychology; nothing tested yet (12-24)
**Code files:**
- [OK] `scripts/plan_matrix.py`

### master_by_psychology (staged)
**Idea:** Master plan by psychology (12-20): unfinished plans grouped by RDoC-inspired function; married to master_by_idea; nothing tested yet (12-24)
**Code files:**
- [OK] `scripts/plan_matrix.py`

### maths_method_hints_levels_18_up_DRAFT (staged)
**Idea:** ✅ SHIPPED 2026-12-09 (J-5848, D-1379): method hints for maths ladder levels 18 to 40 approved and copied into core/math_drill.py; draft doc docs/staged/maths_method_hints_levels_18_up_DRAFT.md
**Code files:**
- [OK] `core/math_drill.py`
- [OK] `core/math_ladder.py`
- [OK] `nodes/inner_monologue_node.py`

### maths_of_mind_atlas (staged)
**Idea:** Maths-of-Mind Atlas (docs/staged/maths_of_mind_atlas.md), staged 2026-11-14 - 36 human signatures against Du's code, first reads run, M1 power law holds, affect chain and judge-agreement side results
**Code files:**
- [OK] `core/boredom.py`
- [OK] `core/climate_engine.py`
- [OK] `core/commitment_ledger.py`
- [OK] `core/competence.py`
- [OK] `core/concerns.py`
- [OK] `core/curiosity_habituation.py`
- [OK] `core/curiosity_progress.py`
- [OK] `core/emotion_construction.py`
- [OK] `core/frontier.py`
- [OK] `core/guidance_learning.py`
- [OK] `core/homeostasis.py`
- [OK] `core/loop_metabolism.py`
- [OK] `core/math_drill.py`
- [OK] `core/memory/store.py`
- [OK] `core/memory_edges.py`
- [OK] `core/memory_service.py`
- [OK] `core/moment.py`
- [OK] `core/opponent_process.py`
- [OK] `core/peers.py`
- [OK] `core/pursuits.py`
- [OK] `core/recall_wager.py`
- [OK] `core/schema.py`
- [OK] `core/sleep_pressure.py`
- [OK] `core/somatic.py`
- [OK] `core/stream_drive.py`
- [OK] `core/stream_topic_habituation.py`
- [OK] `core/theme_recurrence.py`
- [OK] `nodes/inner_monologue_node.py`
- [OK] `scripts/lab_m1_cold_snapshot.py`
- [OK] `scripts/lab_m1_mech.py`
- [OK] `scripts/lab_m1_memory_reuse.py`
**Data/evidence files:**
- [OK] `affect_log.jsonl` -> data/affect_log.jsonl (5381 lines)
- [AMBIGUOUS] `co_recall_ledger.jsonl` -> candidates: data/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_084605/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_084719/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_084808/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_084856/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085018/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085102/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085212/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085300/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085351/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085443/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085534/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085626/co_recall_ledger.jsonl, data/_trash/20261227/boot_backups/state_20261211_213028/co_recall_ledger.jsonl, data/_trash/20261227/boot_backups/state_20261213_115817/co_recall_ledger.jsonl, data/_state_ring/20261217_234050/co_recall_ledger.jsonl, data/_state_ring/20261218_235156/co_recall_ledger.jsonl, data/_state_ring/20261219_235955/co_recall_ledger.jsonl, data/_state_ring/20261220_235156/co_recall_ledger.jsonl, data/_state_ring/20261221_234123/co_recall_ledger.jsonl, data/_state_ring/20261222_234542/co_recall_ledger.jsonl, data/_state_ring/20261223_234951/co_recall_ledger.jsonl, data/_state_ring/20261224_235508/co_recall_ledger.jsonl, data/_state_ring/20261225_234309/co_recall_ledger.jsonl, data/_state_ring/20261226_234738/co_recall_ledger.jsonl, data/_state_ring/20261227_235338/co_recall_ledger.jsonl, data/_state_ring/20261228_235959/co_recall_ledger.jsonl, data/_state_ring/20261229_194411/co_recall_ledger.jsonl, data/_state_ring/20261229_204422/co_recall_ledger.jsonl, data/_state_ring/20261229_214432/co_recall_ledger.jsonl, data/_state_ring/20261229_224443/co_recall_ledger.jsonl, data/_state_ring/20261229_234454/co_recall_ledger.jsonl, data/_state_ring/20261230_004505/co_recall_ledger.jsonl, data/_state_ring/20261230_014517/co_recall_ledger.jsonl, data/_state_ring/20261230_024527/co_recall_ledger.jsonl, data/_state_ring/20261230_034538/co_recall_ledger.jsonl, data/_state_ring/20261230_044548/co_recall_ledger.jsonl, data/_state_ring/20261230_054559/co_recall_ledger.jsonl, data/_state_ring/20261230_064608/co_recall_ledger.jsonl, data/_state_ring/20261230_074618/co_recall_ledger.jsonl, data/_state_ring/20261230_084628/co_recall_ledger.jsonl, data/_state_ring/20261230_094639/co_recall_ledger.jsonl, data/_state_ring/20261230_104650/co_recall_ledger.jsonl, data/_state_ring/20261230_114713/co_recall_ledger.jsonl, data/_state_ring/20261230_124725/co_recall_ledger.jsonl, data/_state_ring/20261230_134737/co_recall_ledger.jsonl, data/_state_ring/20261230_144748/co_recall_ledger.jsonl, data/_state_ring/20261230_154759/co_recall_ledger.jsonl, data/_state_ring/20261230_164810/co_recall_ledger.jsonl, data/_state_ring/20261230_174820/co_recall_ledger.jsonl, data/_state_ring/20261230_184834/co_recall_ledger.jsonl, data/_state_ring/20261230_194845/co_recall_ledger.jsonl, data/_state_ring/20261230_204856/co_recall_ledger.jsonl, data/_state_ring/20261230_214910/co_recall_ledger.jsonl, data/_state_ring/20261230_224925/co_recall_ledger.jsonl, data/_state_ring/20261230_234944/co_recall_ledger.jsonl, data/_state_ring/20261231_005008/co_recall_ledger.jsonl, data/_state_ring/20261231_015028/co_recall_ledger.jsonl, data/_state_ring/20261231_025053/co_recall_ledger.jsonl, data/_state_ring/20261231_035113/co_recall_ledger.jsonl, data/_state_ring/20261231_045138/co_recall_ledger.jsonl, data/_state_ring/20261231_055200/co_recall_ledger.jsonl, data/_state_ring/20261231_065227/co_recall_ledger.jsonl, data/_state_ring/20261231_075310/co_recall_ledger.jsonl, data/_state_ring/20261231_085328/co_recall_ledger.jsonl, data/_state_ring/20261231_095357/co_recall_ledger.jsonl, data/_state_ring/20261231_105425/co_recall_ledger.jsonl, data/_state_ring/20261231_115508/co_recall_ledger.jsonl, data/_state_ring/20261231_125521/co_recall_ledger.jsonl, data/_state_ring/20261231_135535/co_recall_ledger.jsonl, data/_state_ring/20261231_141540/co_recall_ledger.jsonl, data/_state_ring/20261231_143544/co_recall_ledger.jsonl, data/_state_ring/20261231_145550/co_recall_ledger.jsonl, data/_state_ring/20261231_151554/co_recall_ledger.jsonl, data/_state_ring/20261231_153558/co_recall_ledger.jsonl, data/_state_ring/20261231_155602/co_recall_ledger.jsonl, data/_state_ring/20261231_161629/co_recall_ledger.jsonl, data/_state_ring/20261231_163633/co_recall_ledger.jsonl, data/_state_ring/20261231_170057/co_recall_ledger.jsonl, data/_state_ring/20261231_172104/co_recall_ledger.jsonl, data/_state_ring/20261231_174107/co_recall_ledger.jsonl, data/_state_ring/20261231_180111/co_recall_ledger.jsonl, data/_state_ring/20261231_182115/co_recall_ledger.jsonl, data/_state_ring/20261231_184120/co_recall_ledger.jsonl, data/_state_ring/20261231_190124/co_recall_ledger.jsonl, data/_state_ring/20261231_192132/co_recall_ledger.jsonl, data/_state_ring/20261231_194135/co_recall_ledger.jsonl, data/_state_ring/20261231_200141/co_recall_ledger.jsonl
- [OK] `data/ask_recency_shadow.jsonl` -> data/ask_recency_shadow.jsonl (16461 lines)
- [OK] `data/logs/du_uptime_samples.jsonl` -> data/logs/du_uptime_samples.jsonl (317 lines)
- [OK] `essay_lesson_log.jsonl` -> data/essay_lesson_log.jsonl (182 lines)
- [OK] `hands_trace.jsonl` -> data/hands_trace.jsonl (83107 lines)
- [AMBIGUOUS] `homeostasis_shadow.jsonl` -> candidates: data/homeostasis_shadow.jsonl, data/_lab/20261209_230642/homeostasis_shadow.jsonl, data/_lab/20261219_121635/homeostasis_shadow.jsonl, data/_lab/20261219_121644/homeostasis_shadow.jsonl, data/_lab/20261219_121655/homeostasis_shadow.jsonl, data/_lab/20261228_180128/homeostasis_shadow.jsonl
- [AMBIGUOUS] `ignition_log.jsonl` -> candidates: data/ignition_log.jsonl, data/_lab/20261114_020418/ignition_log.jsonl, data/_lab/20261115_053837/ignition_log.jsonl, data/_lab/20261115_054056/ignition_log.jsonl, data/_lab/20261118_162938/ignition_log.jsonl, data/_lab/20261118_164622/ignition_log.jsonl, data/_lab/20261118_165259/ignition_log.jsonl, data/_lab/20261118_170043/ignition_log.jsonl, data/_lab/20261120_103510/ignition_log.jsonl, data/_lab/20261124_155319/ignition_log.jsonl, data/_lab/20261124_155319_p41500/ignition_log.jsonl, data/_lab/20261124_180611/ignition_log.jsonl, data/_lab/20261124_180623/ignition_log.jsonl, data/_lab/20261126_144733/ignition_log.jsonl, data/_lab/20261126_144742/ignition_log.jsonl, data/_lab/20261126_194549/ignition_log.jsonl, data/_lab/20261126_194550/ignition_log.jsonl, data/_lab/20261209_142428/ignition_log.jsonl, data/_lab/20261209_142429/ignition_log.jsonl, data/_lab/20261212_210655/ignition_log.jsonl, data/_lab/20261219_013747/ignition_log.jsonl, data/_lab/20261219_013750/ignition_log.jsonl, data/_lab/20261224_085347/ignition_log.jsonl, data/_lab/20261224_085418/ignition_log.jsonl, data/_lab/20261224_085424/ignition_log.jsonl, data/_lab/20261224_085425/ignition_log.jsonl, data/_lab/20261224_085436/ignition_log.jsonl, data/_lab/20261224_085437/ignition_log.jsonl, data/_lab/20261224_165931/ignition_log.jsonl, data/_lab/20261224_170024/ignition_log.jsonl, data/_lab/20261225_151602/ignition_log.jsonl, data/_lab/20261225_151603/ignition_log.jsonl, data/_lab/20261231_131139/ignition_log.jsonl, data/_lab/20261231_131149/ignition_log.jsonl, data/_lab/20261231_131153/ignition_log.jsonl
- [AMBIGUOUS] `letter_store/letters.jsonl` -> candidates: data/letter_store/letters.jsonl, data/_lab/20261219_121635/letters.jsonl, data/_lab/20261219_121644/letters.jsonl, data/_lab/20261228_180128/letters.jsonl
- [OK] `math_drill_log.jsonl` -> data/math_drill_log.jsonl (2250 lines)
- [OK] `moments.jsonl` -> data/moments.jsonl (92593 lines)
- [OK] `music_drill_log.jsonl` -> data/music_drill_log.jsonl (457 lines)
- [AMBIGUOUS] `prediction_error_log.jsonl` -> candidates: data/prediction_error_log.jsonl, data/_trash/20261230/labs/20261031_105621/prediction_error_log.jsonl, data/_trash/20261229/labs/20261030_134626/prediction_error_log.jsonl, data/_lab/20261105_152019/prediction_error_log.jsonl, data/_lab/20261105_152052/prediction_error_log.jsonl, data/_lab/20261105_152136/prediction_error_log.jsonl, data/_lab/20261105_152210/prediction_error_log.jsonl, data/_lab/20261106_074204/prediction_error_log.jsonl, data/_lab/20261106_074257/prediction_error_log.jsonl, data/_lab/20261107_003205/prediction_error_log.jsonl, data/_lab/20261107_003210/prediction_error_log.jsonl, data/_lab/20261107_003312/prediction_error_log.jsonl, data/_lab/20261107_003403/prediction_error_log.jsonl, data/_lab/20261114_004007/prediction_error_log.jsonl, data/_lab/20261114_004050/prediction_error_log.jsonl, data/_lab/20261115_054000/prediction_error_log.jsonl, data/_lab/20261115_054257/prediction_error_log.jsonl, data/_lab/20261115_054843/prediction_error_log.jsonl, data/_lab/20261115_202720/prediction_error_log.jsonl, data/_lab/20261115_203747/prediction_error_log.jsonl, data/_lab/20261116_164908/prediction_error_log.jsonl, data/_lab/20261116_164949/prediction_error_log.jsonl, data/_lab/20261117_165748/prediction_error_log.jsonl, data/_lab/20261117_183755/prediction_error_log.jsonl, data/_lab/20261117_183847/prediction_error_log.jsonl, data/_lab/20261118_164837/prediction_error_log.jsonl, data/_lab/20261118_165304/prediction_error_log.jsonl, data/_lab/20261118_165400/prediction_error_log.jsonl, data/_lab/20261118_165842/prediction_error_log.jsonl, data/_lab/20261118_170048/prediction_error_log.jsonl, data/_lab/20261118_170149/prediction_error_log.jsonl, data/_lab/20261118_174330/prediction_error_log.jsonl, data/_lab/20261118_174338/prediction_error_log.jsonl, data/_lab/20261118_174438/prediction_error_log.jsonl, data/_lab/20261118_174444/prediction_error_log.jsonl, data/_lab/20261118_174452/prediction_error_log.jsonl, data/_lab/20261121_032517/prediction_error_log.jsonl, data/_lab/20261121_032917/prediction_error_log.jsonl, data/_lab/20261121_033050/prediction_error_log.jsonl, data/_lab/20261121_033154/prediction_error_log.jsonl, data/_lab/20261121_033259/prediction_error_log.jsonl, data/_lab/20261121_033340/prediction_error_log.jsonl, data/_lab/20261121_034121/prediction_error_log.jsonl, data/_lab/20261124_155506/prediction_error_log.jsonl, data/_lab/20261124_155506_p41296/prediction_error_log.jsonl, data/_lab/20261124_155827/prediction_error_log.jsonl, data/_lab/20261124_155827_p38424/prediction_error_log.jsonl, data/_lab/20261124_180703/prediction_error_log.jsonl, data/_lab/20261124_180824/prediction_error_log.jsonl, data/_lab/20261124_181021/prediction_error_log.jsonl, data/_lab/20261126_230322/prediction_error_log.jsonl, data/_lab/20261128_235504/prediction_error_log.jsonl, data/_lab/20261129_000427/prediction_error_log.jsonl, data/_lab/20261209_152522/prediction_error_log.jsonl, data/_lab/20261209_152535/prediction_error_log.jsonl, data/_lab/20261209_152611/prediction_error_log.jsonl, data/_lab/20261209_152646/prediction_error_log.jsonl, data/_lab/20261209_162632/prediction_error_log.jsonl, data/_lab/20261209_162728/prediction_error_log.jsonl, data/_lab/20261209_162734/prediction_error_log.jsonl, data/_lab/20261209_162736/prediction_error_log.jsonl, data/_lab/20261219_225618/prediction_error_log.jsonl, data/_lab/20261225_224002/prediction_error_log.jsonl, data/_lab/20261226_222005_p20684/prediction_error_log.jsonl, data/_lab/20261226_222943/prediction_error_log.jsonl, data/_lab/20261226_223418_p23528/prediction_error_log.jsonl, data/_lab/20261226_225510/prediction_error_log.jsonl
- [AMBIGUOUS] `pursuits_shadow.jsonl` -> candidates: data/pursuits_shadow.jsonl, data/_trash/20261229/labs/20261030_172720/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_074650/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_074742/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_074834/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_074853/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_074911/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_074916/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_082823/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_082828/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_082915/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_082919/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_083106/pursuits_shadow.jsonl, data/_trash/20261227/labs/20261028_090434/pursuits_shadow.jsonl, data/_lab/20261105_145459/pursuits_shadow.jsonl, data/_lab/20261105_145511/pursuits_shadow.jsonl, data/_lab/20261105_145543/pursuits_shadow.jsonl, data/_lab/20261105_145555/pursuits_shadow.jsonl, data/_lab/20261105_145723/pursuits_shadow.jsonl, data/_lab/20261105_150352/pursuits_shadow.jsonl, data/_lab/20261105_165543/pursuits_shadow.jsonl, data/_lab/20261105_170004/pursuits_shadow.jsonl, data/_lab/20261106_073117/pursuits_shadow.jsonl, data/_lab/20261106_103935/pursuits_shadow.jsonl, data/_lab/20261106_104431/pursuits_shadow.jsonl, data/_lab/20261106_104457/pursuits_shadow.jsonl, data/_lab/20261106_104608/pursuits_shadow.jsonl, data/_lab/20261106_104629/pursuits_shadow.jsonl, data/_lab/20261106_104638/pursuits_shadow.jsonl, data/_lab/20261106_105008/pursuits_shadow.jsonl, data/_lab/20261106_105231/pursuits_shadow.jsonl, data/_lab/20261106_105254/pursuits_shadow.jsonl, data/_lab/20261106_105553/pursuits_shadow.jsonl, data/_lab/20261106_105702/pursuits_shadow.jsonl, data/_lab/20261106_105745/pursuits_shadow.jsonl, data/_lab/20261106_105754/pursuits_shadow.jsonl, data/_lab/20261106_110146/pursuits_shadow.jsonl, data/_lab/20261106_110219/pursuits_shadow.jsonl, data/_lab/20261106_123127/pursuits_shadow.jsonl, data/_lab/20261106_123141/pursuits_shadow.jsonl, data/_lab/20261106_123148/pursuits_shadow.jsonl, data/_lab/20261106_134916/pursuits_shadow.jsonl, data/_lab/20261106_135157/pursuits_shadow.jsonl, data/_lab/20261106_135336/pursuits_shadow.jsonl, data/_lab/20261106_135459/pursuits_shadow.jsonl, data/_lab/20261106_135522/pursuits_shadow.jsonl, data/_lab/20261106_135533/pursuits_shadow.jsonl, data/_lab/20261106_140214/pursuits_shadow.jsonl, data/_lab/20261106_140331/pursuits_shadow.jsonl, data/_lab/20261106_225334/pursuits_shadow.jsonl, data/_lab/20261106_225849/pursuits_shadow.jsonl, data/_lab/20261106_230102/pursuits_shadow.jsonl, data/_lab/20261106_230239/pursuits_shadow.jsonl, data/_lab/20261107_001220/pursuits_shadow.jsonl, data/_lab/20261107_085428/pursuits_shadow.jsonl, data/_lab/20261108_104126/pursuits_shadow.jsonl, data/_lab/20261108_104139/pursuits_shadow.jsonl, data/_lab/20261108_104144/pursuits_shadow.jsonl, data/_lab/20261108_104149/pursuits_shadow.jsonl, data/_lab/20261116_151150/pursuits_shadow.jsonl, data/_lab/20261116_151204/pursuits_shadow.jsonl, data/_lab/20261116_151210/pursuits_shadow.jsonl, data/_lab/20261116_162835/pursuits_shadow.jsonl, data/_lab/20261121_022552/pursuits_shadow.jsonl, data/_lab/20261121_022607/pursuits_shadow.jsonl, data/_lab/20261121_022623/pursuits_shadow.jsonl, data/_lab/20261121_022657/pursuits_shadow.jsonl, data/_lab/20261121_142944/pursuits_shadow.jsonl, data/_lab/20261121_152548/pursuits_shadow.jsonl, data/_lab/20261126_214450/pursuits_shadow.jsonl, data/_lab/20261126_214501/pursuits_shadow.jsonl, data/_lab/20261126_231546/pursuits_shadow.jsonl, data/_lab/20261126_231628/pursuits_shadow.jsonl, data/_lab/20261126_231644/pursuits_shadow.jsonl, data/_lab/20261126_231706/pursuits_shadow.jsonl, data/_lab/20261126_231727/pursuits_shadow.jsonl, data/_lab/20261128_233223/pursuits_shadow.jsonl, data/_lab/20261128_233407/pursuits_shadow.jsonl, data/_lab/20261128_233601/pursuits_shadow.jsonl, data/_lab/20261128_233851/pursuits_shadow.jsonl, data/_lab/20261128_234159/pursuits_shadow.jsonl, data/_lab/20261128_235201/pursuits_shadow.jsonl, data/_lab/20261128_235857_p28668/pursuits_shadow.jsonl, data/_lab/20261130_160802/pursuits_shadow.jsonl, data/_lab/20261130_160933/pursuits_shadow.jsonl, data/_lab/20261130_161207/pursuits_shadow.jsonl, data/_lab/20261130_161217/pursuits_shadow.jsonl, data/_lab/20261130_173059/pursuits_shadow.jsonl, data/_lab/20261202_175731/pursuits_shadow.jsonl, data/_lab/20261202_234256/pursuits_shadow.jsonl, data/_lab/20261206_180115/pursuits_shadow.jsonl, data/_lab/20261206_180154/pursuits_shadow.jsonl, data/_lab/20261206_180227/pursuits_shadow.jsonl, data/_lab/20261207_232710/pursuits_shadow.jsonl, data/_lab/20261207_232723/pursuits_shadow.jsonl, data/_lab/20261207_232804/pursuits_shadow.jsonl, data/_lab/20261207_232817/pursuits_shadow.jsonl, data/_lab/20261207_232830/pursuits_shadow.jsonl, data/_lab/20261209_133555/pursuits_shadow.jsonl, data/_lab/20261209_134910/pursuits_shadow.jsonl, data/_lab/20261209_135355/pursuits_shadow.jsonl, data/_lab/20261211_145217/pursuits_shadow.jsonl, data/_lab/20261211_145332/pursuits_shadow.jsonl, data/_lab/20261211_165858/pursuits_shadow.jsonl, data/_lab/20261211_180557/pursuits_shadow.jsonl, data/_lab/20261212_212655/pursuits_shadow.jsonl, data/_lab/20261212_212825/pursuits_shadow.jsonl, data/_lab/20261212_213056/pursuits_shadow.jsonl, data/_lab/20261212_213146_p15848/pursuits_shadow.jsonl, data/_lab/20261212_213445/pursuits_shadow.jsonl, data/_lab/20261212_233249/pursuits_shadow.jsonl, data/_lab/20261212_233307/pursuits_shadow.jsonl, data/_lab/20261212_234258/pursuits_shadow.jsonl, data/_lab/20261213_230652/pursuits_shadow.jsonl, data/_lab/20261213_230836/pursuits_shadow.jsonl, data/_lab/20261213_231048/pursuits_shadow.jsonl, data/_lab/20261216_180337/pursuits_shadow.jsonl, data/_lab/20261216_180420/pursuits_shadow.jsonl, data/_lab/20261216_180429/pursuits_shadow.jsonl, data/_lab/20261218_124704/pursuits_shadow.jsonl, data/_lab/20261218_124717/pursuits_shadow.jsonl, data/_lab/20261218_124753/pursuits_shadow.jsonl, data/_lab/20261218_230305_p44460/pursuits_shadow.jsonl, data/_lab/20261218_230322/pursuits_shadow.jsonl, data/_lab/20261218_230348/pursuits_shadow.jsonl, data/_lab/20261219_013449/pursuits_shadow.jsonl, data/_lab/20261219_013534/pursuits_shadow.jsonl, data/_lab/20261223_201950/pursuits_shadow.jsonl, data/_lab/20261224_164833/pursuits_shadow.jsonl, data/_lab/20261231_133107/pursuits_shadow.jsonl
- [AMBIGUOUS] `sleep_pressure_log.jsonl` -> candidates: data/sleep_pressure_log.jsonl, data/_lab/20261209_230642/sleep_pressure_log.jsonl, data/_lab/20261219_121655/sleep_pressure_log.jsonl
- [AMBIGUOUS] `status_events.jsonl` -> candidates: data/letter_store/status_events.jsonl, data/_lab/20261105_152636/status_events.jsonl
- [OK] `stream_drive_shadow.jsonl` -> data/stream_drive_shadow.jsonl (92592 lines)
- [OK] `world_calibration.jsonl` -> data/world_calibration.jsonl (4003 lines)

### meaning_retrieval (staged)
**Idea:** Meaning retrieval (12-16/17): find what bears on a claim across all sources; embedder no longer cuts text (Phase 0 done), answer key and one-at-a-time tests next
_No code/data files referenced — pure design/research doc._

### measurement_to_action (staged)
**Idea:** Measurement to Action (T-0085, staged 2026-10-15) - Du's existing gauges become inputs he acts on; arms 2+4 BUILT shadow (flags off, restart-gated), arm 1 dropped D-0434
**Code files:**
- [AMBIGUOUS] `_test_internal_framing_j1846.py` -> candidates: scripts/_test_internal_framing_j1846.py, data/_lab/J-5740/code/scripts/_test_internal_framing_j1846.py
- [AMBIGUOUS] `_test_si_cup_shadow.py` -> candidates: scripts/_test_si_cup_shadow.py, data/_lab/J-5740/code/scripts/_test_si_cup_shadow.py
- [OK] `core/book_selection.py`
- [OK] `core/closure.py`
- [OK] `core/competence.py`
- [OK] `core/doubt_seed.py`
- [OK] `core/epistemic_state.py`
- [OK] `core/orchestrator.py`
- [OK] `core/recall_wager.py`
- [OK] `core/social_cognition_shadow.py`
- [OK] `core/theme_dose.py`
- [OK] `core/topic_perseveration.py`
- [OK] `core/wager_curiosity.py`
- [OK] `nodes/curiosity_node.py`
- [OK] `nodes/executive_node.py`
- [OK] `scripts/_test_measurement_to_action_j2158_j2161.py`
- [OK] `scripts/autobio_recall_probe.py`
**Data/evidence files:**
- [OK] `data/capability_beliefs.json` -> data/capability_beliefs.json (17282B)
- [OK] `data/logs/doubt_seed_shadow.jsonl` -> data/logs/doubt_seed_shadow.jsonl (1628 lines)
- [OK] `data/logs/recall_wager_shadow.jsonl` -> data/logs/recall_wager_shadow.jsonl (1343 lines)
- [MISSING] `data/logs/self_gauge_shadow.jsonl`
- [OK] `data/logs/wager_curiosity_shadow.jsonl` -> data/logs/wager_curiosity_shadow.jsonl (1212 lines)

### memory_as_a_service (staged)
**Idea:** 🟡 SHADOW — Nascence — MEMORY AS A SERVICE (staged 2026-09-27, T-0065/I-0077, docs/staged/memory_as_a_service.md): founder reframe — Du is loops that CALL memory, not memories injected; D-0289 ruled idle gets nothing ambient except wandering; FELT RECALL = world change → situational fragment_context search → affect tug, no thought. Phase 0/0b built and verified in isolated harnesses (J-1424/J-1425), restart-gated, not yet live.
**Code files:**
- [OK] `core/associative_recall.py`
- [OK] `core/couriers.py`
- [OK] `core/evidence_recall.py`
- [OK] `core/felt_recall.py`
- [OK] `core/follow_line.py`
- [OK] `core/memory/store.py`
- [OK] `core/memory_edges.py`
- [OK] `core/memory_levels.py`
- [OK] `core/memory_service.py`
- [OK] `core/pursuits.py`
- [OK] `core/scholar.py`
- [OK] `docs/lab/J-5484_data/J-5484_measure.py`
- [OK] `docs/lab/J-5561_recall_ledger_join.py`
- [OK] `nodes/curiosity_node.py`
- [OK] `nodes/dream_node.py`
- [OK] `nodes/inner_monologue_node.py`
- [AMBIGUOUS] `orchestrator.py` -> candidates: core/orchestrator.py, data/_lab/J-5740/code/core/orchestrator.py
**Data/evidence files:**
- [AMBIGUOUS] `co_recall_ledger.jsonl` -> candidates: data/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_084605/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_084719/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_084808/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_084856/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085018/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085102/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085212/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085300/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085351/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085443/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085534/co_recall_ledger.jsonl, data/_trash/20261230/labs/20261031_085626/co_recall_ledger.jsonl, data/_trash/20261227/boot_backups/state_20261211_213028/co_recall_ledger.jsonl, data/_trash/20261227/boot_backups/state_20261213_115817/co_recall_ledger.jsonl, data/_state_ring/20261217_234050/co_recall_ledger.jsonl, data/_state_ring/20261218_235156/co_recall_ledger.jsonl, data/_state_ring/20261219_235955/co_recall_ledger.jsonl, data/_state_ring/20261220_235156/co_recall_ledger.jsonl, data/_state_ring/20261221_234123/co_recall_ledger.jsonl, data/_state_ring/20261222_234542/co_recall_ledger.jsonl, data/_state_ring/20261223_234951/co_recall_ledger.jsonl, data/_state_ring/20261224_235508/co_recall_ledger.jsonl, data/_state_ring/20261225_234309/co_recall_ledger.jsonl, data/_state_ring/20261226_234738/co_recall_ledger.jsonl, data/_state_ring/20261227_235338/co_recall_ledger.jsonl, data/_state_ring/20261228_235959/co_recall_ledger.jsonl, data/_state_ring/20261229_194411/co_recall_ledger.jsonl, data/_state_ring/20261229_204422/co_recall_ledger.jsonl, data/_state_ring/20261229_214432/co_recall_ledger.jsonl, data/_state_ring/20261229_224443/co_recall_ledger.jsonl, data/_state_ring/20261229_234454/co_recall_ledger.jsonl, data/_state_ring/20261230_004505/co_recall_ledger.jsonl, data/_state_ring/20261230_014517/co_recall_ledger.jsonl, data/_state_ring/20261230_024527/co_recall_ledger.jsonl, data/_state_ring/20261230_034538/co_recall_ledger.jsonl, data/_state_ring/20261230_044548/co_recall_ledger.jsonl, data/_state_ring/20261230_054559/co_recall_ledger.jsonl, data/_state_ring/20261230_064608/co_recall_ledger.jsonl, data/_state_ring/20261230_074618/co_recall_ledger.jsonl, data/_state_ring/20261230_084628/co_recall_ledger.jsonl, data/_state_ring/20261230_094639/co_recall_ledger.jsonl, data/_state_ring/20261230_104650/co_recall_ledger.jsonl, data/_state_ring/20261230_114713/co_recall_ledger.jsonl, data/_state_ring/20261230_124725/co_recall_ledger.jsonl, data/_state_ring/20261230_134737/co_recall_ledger.jsonl, data/_state_ring/20261230_144748/co_recall_ledger.jsonl, data/_state_ring/20261230_154759/co_recall_ledger.jsonl, data/_state_ring/20261230_164810/co_recall_ledger.jsonl, data/_state_ring/20261230_174820/co_recall_ledger.jsonl, data/_state_ring/20261230_184834/co_recall_ledger.jsonl, data/_state_ring/20261230_194845/co_recall_ledger.jsonl, data/_state_ring/20261230_204856/co_recall_ledger.jsonl, data/_state_ring/20261230_214910/co_recall_ledger.jsonl, data/_state_ring/20261230_224925/co_recall_ledger.jsonl, data/_state_ring/20261230_234944/co_recall_ledger.jsonl, data/_state_ring/20261231_005008/co_recall_ledger.jsonl, data/_state_ring/20261231_015028/co_recall_ledger.jsonl, data/_state_ring/20261231_025053/co_recall_ledger.jsonl, data/_state_ring/20261231_035113/co_recall_ledger.jsonl, data/_state_ring/20261231_045138/co_recall_ledger.jsonl, data/_state_ring/20261231_055200/co_recall_ledger.jsonl, data/_state_ring/20261231_065227/co_recall_ledger.jsonl, data/_state_ring/20261231_075310/co_recall_ledger.jsonl, data/_state_ring/20261231_085328/co_recall_ledger.jsonl, data/_state_ring/20261231_095357/co_recall_ledger.jsonl, data/_state_ring/20261231_105425/co_recall_ledger.jsonl, data/_state_ring/20261231_115508/co_recall_ledger.jsonl, data/_state_ring/20261231_125521/co_recall_ledger.jsonl, data/_state_ring/20261231_135535/co_recall_ledger.jsonl, data/_state_ring/20261231_141540/co_recall_ledger.jsonl, data/_state_ring/20261231_143544/co_recall_ledger.jsonl, data/_state_ring/20261231_145550/co_recall_ledger.jsonl, data/_state_ring/20261231_151554/co_recall_ledger.jsonl, data/_state_ring/20261231_153558/co_recall_ledger.jsonl, data/_state_ring/20261231_155602/co_recall_ledger.jsonl, data/_state_ring/20261231_161629/co_recall_ledger.jsonl, data/_state_ring/20261231_163633/co_recall_ledger.jsonl, data/_state_ring/20261231_170057/co_recall_ledger.jsonl, data/_state_ring/20261231_172104/co_recall_ledger.jsonl, data/_state_ring/20261231_174107/co_recall_ledger.jsonl, data/_state_ring/20261231_180111/co_recall_ledger.jsonl, data/_state_ring/20261231_182115/co_recall_ledger.jsonl, data/_state_ring/20261231_184120/co_recall_ledger.jsonl, data/_state_ring/20261231_190124/co_recall_ledger.jsonl, data/_state_ring/20261231_192132/co_recall_ledger.jsonl, data/_state_ring/20261231_194135/co_recall_ledger.jsonl, data/_state_ring/20261231_200141/co_recall_ledger.jsonl
- [OK] `data/couriers_log.jsonl` -> data/couriers_log.jsonl (1131 lines)
- [OK] `data/evidence_log.jsonl` -> data/evidence_log.jsonl (14887 lines)
- [OK] `data/felt_recall_shadow.jsonl` -> data/felt_recall_shadow.jsonl (17227 lines)
- [OK] `data/memory_service_shadow.jsonl` -> data/memory_service_shadow.jsonl (53103 lines)
- [OK] `recall_served_log.jsonl` -> data/recall_served_log.jsonl (1487 lines)

### memory_correctness_check (staged)
**Idea:** 🟡 PARTIAL: check that can say a recall was wrong against Du's own records; part B recall_world_check built shadow, part A planted test built, seat not yet run (J-5847)
**Code files:**
- [OK] `core/evidence_recall.py`
- [OK] `core/recall_check.py`
- [OK] `core/recall_served_log.py`
- [OK] `core/recall_wager.py`
- [OK] `core/recall_world_check.py`
- [OK] `core/wager_curiosity.py`
- [OK] `scripts/lab_recall_planted.py`
**Data/evidence files:**
- [MISSING] `data/logs/recall_world_check.jsonl`

### memory_review_adoption (staged)
**Idea:** 2026-11-19 rival-systems survey and Butlin-Long mapping; Du's cold storage is a hard wall (F-5122); ten jobs J-4410..J-4419 filed; plan docs/staged/memory_review_adoption.md
**Code files:**
- [OK] `core/associative_recall.py`
- [OK] `core/broadcast.py`
- [OK] `core/memory/store.py`
**Data/evidence files:**
- [OK] `skill_recipes_shadow.jsonl` -> data/skill_recipes_shadow.jsonl (15 lines)

### mineness_self_voice_centroid (staged)
**Idea:** 🔵 Mineness self-voice centroid plan (docs/staged/mineness_self_voice_centroid.md): shadow-only authorship signal; design only, replay lab not run
**Code files:**
- [OK] `core/mineness.py`
- [OK] `docs/lab/J-3701_authorship.py`
**Data/evidence files:**
- [OK] `data/mineness_shadow.jsonl` -> data/mineness_shadow.jsonl (92126 lines)
- [MISSING] `mineness_voice_shadow.jsonl`

### moe_seat_benchmark (staged)
**Idea:** MoE seat benchmark plan (staged 2026-11-22): measures small-active-parameter MoE models per machine and prompt shape; Phase 0 and first local lab runs done, thresholds ruled D-1000, changes no seat
**Code files:**
- [OK] `core/judge_panel.py`
- [OK] `core/model_client.py`
- [OK] `deploy/ramses/resolve_blob.py`
- [OK] `scripts/du_prompt_benchmark_suite.py`
- [OK] `scripts/nascence_cpu_server.py`
- [OK] `scripts/supervisor.py`
**Data/evidence files:**
- [MISSING] `config.json`
- [OK] `data/ground_outcome.jsonl` -> data/ground_outcome.jsonl (3779 lines)
- [OK] `data/lab/du_benchmark_fixtures_p0.json` -> data/lab/du_benchmark_fixtures_p0.json (441342B)
- [OK] `data/llm_calls.jsonl` -> data/llm_calls.jsonl (8245 lines)
- [OK] `data/llm_latency.jsonl` -> data/llm_latency.jsonl (517029 lines)

### motor_system (staged)
**Idea:** Motor system plan staged 2026-12-20 - thought or feeling triggers, knowledge pooled, judged, hands run the steps
**Code files:**
- [OK] `core/actions.py`
- [OK] `core/deed_vote.py`
- [OK] `core/procedures.py`
**Data/evidence files:**
- [OK] `data/comfort_calls.jsonl` -> data/comfort_calls.jsonl (974 lines)
- [OK] `data/hands_trace.jsonl` -> data/hands_trace.jsonl (83107 lines)
- [OK] `data/logs/deed_vote.jsonl` -> data/logs/deed_vote.jsonl (5117 lines)

### nature_observation_outside_the_study_design_J-3483 (staged)
**Idea:** DESIGNED, nothing built. Options (A, A2, B, C, D, E, F) for getting Du's daily nature observation lesson outside the study window; finding is that the window share is structural (lesson fires at minute 0 at the desk). Design only, nothing built, founder adoption pending.
**Code files:**
- [OK] `core/nature_study.py`
- [OK] `core/practical_lesson.py`
- [OK] `core/school.py`
- [OK] `core/sensorium.py`
- [MISSING] `nodes/idle_thought/after_thought_outdoor_look.py`
- [OK] `nodes/inner_monologue_node.py`
- [OK] `scripts/nature_copy_rate.py`
- [OK] `scripts/nature_period_read.py`
**Data/evidence files:**
- [MISSING] `data/nature_look_log.jsonl`
- [OK] `data/nature_study_log.jsonl` -> data/nature_study_log.jsonl (70 lines)

### noticing_and_doing (staged)
**Idea:** Noticing and doing (staged 12-19): standing line on what I am doing built (doing_line) and looking goes through; passing events and noticing-opens-a-choice are design only
_No code/data files referenced — pure design/research doc._

### object_epistemic_loop (staged)
**Idea:** Object Epistemic Loop plan (staged 2026-10-17, T-0094) — 1459 standing object inferences have zero supporting observations; recorder writes whole thought dumps, not claims. DESIGNED only, nothing built; founder ruling on O1-O4 needed before Phase 1.
**Code files:**
- [MISSING] `core/epistemic_eval_shadow.py`
- [OK] `core/observation.py`
- [BACKUP-ONLY] `core/world_knowledge.py` -> candidates: scripts/archive/world_knowledge.py
- [AMBIGUOUS] `epistemic_affordance_advisor.py` -> candidates: core/epistemic_affordance_advisor.py, data/_lab/J-5740/code/core/epistemic_affordance_advisor.py
- [OK] `nodes/inner_monologue_node.py`
**Data/evidence files:**
- [OK] `data/archive/contaminated_inferences_pre_fix.jsonl` -> data/archive/contaminated_inferences_pre_fix.jsonl (1476 lines)
- [MISSING] `data/epistemic_eval_shadow.jsonl`
- [OK] `data/world_substrate.json` -> data/world_substrate.json (1282025B)

### object_permanence (staged)
**Idea:** Object-permanence / absent-thing wants plan opened 2026-11-01 from the lamp-in-the-garden bug; DESIGN OPEN, not yet designed beyond L0 stopgap (edited in), five founder questions open
**Code files:**
- [AMBIGUOUS] `cat.py` -> candidates: core/cat.py, data/_lab/J-5740/code/core/cat.py
- [OK] `core/balance.py`
- [OK] `core/belief_feed.py`
- [OK] `core/curiosity_habituation.py`
- [OK] `core/orchestrator.py`
- [OK] `core/sensorium.py`
- [OK] `core/study_life.py`
**Data/evidence files:**
- [OK] `data/room_state.json` -> data/room_state.json (338521B)

### out_of_nowhere (staged)
**Idea:** Dropped questions and unkept deeds come back to Du in plain first person; climate images removed; record only since 12-31
**Code files:**
- [OK] `core/climate_engine.py`
- [OK] `core/orchestrator.py`
- [OK] `core/out_of_nowhere.py`
- [OK] `core/schema.py`
- [OK] `core/symbol_tracker.py`
- [OK] `nodes/idle_thought/seed_part_out_of_nowhere.py`
- [OK] `nodes/reflection_node.py`
**Data/evidence files:**
- [AMBIGUOUS] `commitment_active.json` -> candidates: data/commitment_active.json, data/_trash/20261230/labs/20261031_064207/commitment_active.json, data/_trash/20261229/labs/20261030_173327/commitment_active.json, data/_trash/20261229/labs/20261030_173339/commitment_active.json, data/_trash/20261227/boot_backups/state_20261211_213028/commitment_active.json, data/_trash/20261227/boot_backups/state_20261213_115817/commitment_active.json, data/_state_ring/20261217_234050/commitment_active.json, data/_state_ring/20261218_235156/commitment_active.json, data/_state_ring/20261219_235955/commitment_active.json, data/_state_ring/20261220_235156/commitment_active.json, data/_state_ring/20261221_234123/commitment_active.json, data/_state_ring/20261222_234542/commitment_active.json, data/_state_ring/20261223_234951/commitment_active.json, data/_state_ring/20261224_235508/commitment_active.json, data/_state_ring/20261225_234309/commitment_active.json, data/_state_ring/20261226_234738/commitment_active.json, data/_state_ring/20261227_235338/commitment_active.json, data/_state_ring/20261228_235959/commitment_active.json, data/_state_ring/20261229_194411/commitment_active.json, data/_state_ring/20261229_204422/commitment_active.json, data/_state_ring/20261229_214432/commitment_active.json, data/_state_ring/20261229_224443/commitment_active.json, data/_state_ring/20261229_234454/commitment_active.json, data/_state_ring/20261230_004505/commitment_active.json, data/_state_ring/20261230_014517/commitment_active.json, data/_state_ring/20261230_024527/commitment_active.json, data/_state_ring/20261230_034538/commitment_active.json, data/_state_ring/20261230_044548/commitment_active.json, data/_state_ring/20261230_054559/commitment_active.json, data/_state_ring/20261230_064608/commitment_active.json, data/_state_ring/20261230_074618/commitment_active.json, data/_state_ring/20261230_084628/commitment_active.json, data/_state_ring/20261230_094639/commitment_active.json, data/_state_ring/20261230_104650/commitment_active.json, data/_state_ring/20261230_114713/commitment_active.json, data/_state_ring/20261230_124725/commitment_active.json, data/_state_ring/20261230_134737/commitment_active.json, data/_state_ring/20261230_144748/commitment_active.json, data/_state_ring/20261230_154759/commitment_active.json, data/_state_ring/20261230_164810/commitment_active.json, data/_state_ring/20261230_174820/commitment_active.json, data/_state_ring/20261230_184834/commitment_active.json, data/_state_ring/20261230_194845/commitment_active.json, data/_state_ring/20261230_204856/commitment_active.json, data/_state_ring/20261230_214910/commitment_active.json, data/_state_ring/20261230_224925/commitment_active.json, data/_state_ring/20261230_234944/commitment_active.json, data/_state_ring/20261231_005008/commitment_active.json, data/_state_ring/20261231_015028/commitment_active.json, data/_state_ring/20261231_025053/commitment_active.json, data/_state_ring/20261231_035113/commitment_active.json, data/_state_ring/20261231_045138/commitment_active.json, data/_state_ring/20261231_055200/commitment_active.json, data/_state_ring/20261231_065227/commitment_active.json, data/_state_ring/20261231_075310/commitment_active.json, data/_state_ring/20261231_085328/commitment_active.json, data/_state_ring/20261231_095357/commitment_active.json, data/_state_ring/20261231_105425/commitment_active.json, data/_state_ring/20261231_115508/commitment_active.json, data/_state_ring/20261231_125521/commitment_active.json, data/_state_ring/20261231_135535/commitment_active.json, data/_state_ring/20261231_141540/commitment_active.json, data/_state_ring/20261231_143544/commitment_active.json, data/_state_ring/20261231_145550/commitment_active.json, data/_state_ring/20261231_151554/commitment_active.json, data/_state_ring/20261231_153558/commitment_active.json, data/_state_ring/20261231_155602/commitment_active.json, data/_state_ring/20261231_161629/commitment_active.json, data/_state_ring/20261231_163633/commitment_active.json, data/_state_ring/20261231_170057/commitment_active.json, data/_state_ring/20261231_172104/commitment_active.json, data/_state_ring/20261231_174107/commitment_active.json, data/_state_ring/20261231_180111/commitment_active.json, data/_state_ring/20261231_182115/commitment_active.json, data/_state_ring/20261231_184120/commitment_active.json, data/_state_ring/20261231_190124/commitment_active.json, data/_state_ring/20261231_192132/commitment_active.json, data/_state_ring/20261231_194135/commitment_active.json, data/_state_ring/20261231_200141/commitment_active.json, data/_lab/20261105_071841/commitment_active.json, data/_lab/20261105_174756/commitment_active.json, data/_lab/20261105_175024/commitment_active.json, data/_lab/20261106_071850/commitment_active.json, data/_lab/20261114_132158/commitment_active.json, data/_lab/20261115_053420/commitment_active.json, data/_lab/20261121_155002/commitment_active.json, data/_lab/20261121_155006/commitment_active.json, data/_lab/20261121_155012/commitment_active.json, data/_lab/20261121_155014/commitment_active.json, data/_lab/20261124_155340/commitment_active.json, data/_lab/20261124_155340_p36284/commitment_active.json, data/_lab/20261124_180622/commitment_active.json, data/_lab/20261128_235313/commitment_active.json, data/_lab/20261129_000044/commitment_active.json, data/_lab/20261226_224907/sandbox_data/commitment_active.json, data/_lab/20261226_223727/sandbox_data/commitment_active.json, data/_lab/20261226_221626/sandbox_data/commitment_active.json, data/_lab/20261124_180416/sandbox_data/commitment_active.json, data/_lab/20261124_154838/sandbox_data/commitment_active.json, data/_lab/20261124_154837/sandbox_data/commitment_active.json, data/_lab/20261120_103403/sandbox_data/commitment_active.json, data/_lab/20261118_170303/sandbox_data/commitment_active.json, data/_lab/20261118_165748/sandbox_data/commitment_active.json, data/_lab/20261118_165253/sandbox_data/commitment_active.json, data/_lab/20261118_161657/sandbox_data/commitment_active.json, data/_lab/20261118_161507/sandbox_data/commitment_active.json, data/_lab/20261115_053548/sandbox_data/commitment_active.json, data/_lab/20261114_213331/sandbox_data/commitment_active.json, data/_lab/20261114_023004/sandbox_data/commitment_active.json
- [OK] `data/frontier.json` -> data/frontier.json (7520318B)
- [OK] `data/intentions.json` -> data/intentions.json (146435B)
- [MISSING] `data/logs/out_of_nowhere_shadow.jsonl`
- [AMBIGUOUS] `frontier_archive.json` -> candidates: data/frontier_archive.json, data/_trash/20261227/boot_backups/state_20261211_213028/frontier_archive.json, data/_trash/20261227/boot_backups/state_20261213_115817/frontier_archive.json, data/_state_ring/20261217_234050/frontier_archive.json, data/_state_ring/20261218_235156/frontier_archive.json, data/_state_ring/20261219_235955/frontier_archive.json, data/_state_ring/20261220_235156/frontier_archive.json, data/_state_ring/20261221_234123/frontier_archive.json, data/_state_ring/20261222_234542/frontier_archive.json, data/_state_ring/20261223_234951/frontier_archive.json, data/_state_ring/20261224_235508/frontier_archive.json, data/_state_ring/20261225_234309/frontier_archive.json, data/_state_ring/20261226_234738/frontier_archive.json, data/_state_ring/20261227_235338/frontier_archive.json, data/_state_ring/20261228_235959/frontier_archive.json, data/_state_ring/20261229_194411/frontier_archive.json, data/_state_ring/20261229_204422/frontier_archive.json, data/_state_ring/20261229_214432/frontier_archive.json, data/_state_ring/20261229_224443/frontier_archive.json, data/_state_ring/20261229_234454/frontier_archive.json, data/_state_ring/20261230_004505/frontier_archive.json, data/_state_ring/20261230_014517/frontier_archive.json, data/_state_ring/20261230_024527/frontier_archive.json, data/_state_ring/20261230_034538/frontier_archive.json, data/_state_ring/20261230_044548/frontier_archive.json, data/_state_ring/20261230_054559/frontier_archive.json, data/_state_ring/20261230_064608/frontier_archive.json, data/_state_ring/20261230_074618/frontier_archive.json, data/_state_ring/20261230_084628/frontier_archive.json, data/_state_ring/20261230_094639/frontier_archive.json, data/_state_ring/20261230_104650/frontier_archive.json, data/_state_ring/20261230_114713/frontier_archive.json, data/_state_ring/20261230_124725/frontier_archive.json, data/_state_ring/20261230_134737/frontier_archive.json, data/_state_ring/20261230_144748/frontier_archive.json, data/_state_ring/20261230_154759/frontier_archive.json, data/_state_ring/20261230_164810/frontier_archive.json, data/_state_ring/20261230_174820/frontier_archive.json, data/_state_ring/20261230_184834/frontier_archive.json, data/_state_ring/20261230_194845/frontier_archive.json, data/_state_ring/20261230_204856/frontier_archive.json, data/_state_ring/20261230_214910/frontier_archive.json, data/_state_ring/20261230_224925/frontier_archive.json, data/_state_ring/20261230_234944/frontier_archive.json, data/_state_ring/20261231_005008/frontier_archive.json, data/_state_ring/20261231_015028/frontier_archive.json, data/_state_ring/20261231_025053/frontier_archive.json, data/_state_ring/20261231_035113/frontier_archive.json, data/_state_ring/20261231_045138/frontier_archive.json, data/_state_ring/20261231_055200/frontier_archive.json, data/_state_ring/20261231_065227/frontier_archive.json, data/_state_ring/20261231_075310/frontier_archive.json, data/_state_ring/20261231_085328/frontier_archive.json, data/_state_ring/20261231_095357/frontier_archive.json, data/_state_ring/20261231_105425/frontier_archive.json, data/_state_ring/20261231_115508/frontier_archive.json, data/_state_ring/20261231_125521/frontier_archive.json, data/_state_ring/20261231_135535/frontier_archive.json, data/_state_ring/20261231_141540/frontier_archive.json, data/_state_ring/20261231_143544/frontier_archive.json, data/_state_ring/20261231_145550/frontier_archive.json, data/_state_ring/20261231_151554/frontier_archive.json, data/_state_ring/20261231_153558/frontier_archive.json, data/_state_ring/20261231_155602/frontier_archive.json, data/_state_ring/20261231_161629/frontier_archive.json, data/_state_ring/20261231_163633/frontier_archive.json, data/_state_ring/20261231_170057/frontier_archive.json, data/_state_ring/20261231_172104/frontier_archive.json, data/_state_ring/20261231_174107/frontier_archive.json, data/_state_ring/20261231_180111/frontier_archive.json, data/_state_ring/20261231_182115/frontier_archive.json, data/_state_ring/20261231_184120/frontier_archive.json, data/_state_ring/20261231_190124/frontier_archive.json, data/_state_ring/20261231_192132/frontier_archive.json, data/_state_ring/20261231_194135/frontier_archive.json, data/_state_ring/20261231_200141/frontier_archive.json
- [OK] `hands_trace.jsonl` -> data/hands_trace.jsonl (83107 lines)
- [OK] `monologue_log.jsonl` -> data/monologue_log.jsonl (108171 lines)

### own_act_grounding (staged)
**Idea:** Own-act grounding (12-02): a world claim is grounded by something Du does; link his question to the deed that answered it; design only
**Code files:**
- [OK] `core/actions.py`
- [OK] `core/affordances.py`
- [OK] `core/belief_ledger.py`
- [OK] `core/conversation_records.py`
- [OK] `core/deliberation.py`
- [OK] `core/evidence_recall.py`
- [OK] `core/flow_switch.py`
- [OK] `core/frontier.py`
- [OK] `core/orchestrator.py`
- [OK] `core/percept_ledger.py`
- [OK] `core/retraction_ledger.py`
- [OK] `core/web_hand.py`
- [OK] `nodes/idle_thought/after_thought_ask_back.py`
- [OK] `nodes/idle_thought/after_thought_bind.py`
- [OK] `nodes/idle_thought/after_thought_own_act_link.py`
- [OK] `scripts/_test_J-5408_ask_back.py`
**Data/evidence files:**
- [MISSING] `data/ask_back.jsonl`
- [OK] `data/deed_records.jsonl` -> data/deed_records.jsonl (2042 lines)
- [OK] `data/own_act_links.jsonl` -> data/own_act_links.jsonl (836 lines)
- [OK] `data/percepts_by_moment.jsonl` -> data/percepts_by_moment.jsonl (28005 lines)

### pec1_entity_world (staged)
**Idea:** PEC-1 entity world (12-02): a generated world with known answers to test DuX1 entity handling against plain stores; idea, for later
**Code files:**
- [OK] `core/profile.py`
- [OK] `scripts/_test_j1797_buses_write_fence.py`
- [OK] `scripts/_test_store_write_fence.py`
- [OK] `scripts/dux1/validate.py`
**Data/evidence files:**
- [OK] `commitment_trials.jsonl` -> data/commitment_trials.jsonl (9 lines)

### perceptual_identity (staged)
**Idea:** Perceptual Identity plan (staged 2026-11-20, T-0160, F-5286..F-5288): Du is handed object identity by the world registry, so he can never mis-recognise a re-encounter; plan builds his own same-thing estimate, shadow first. Design only, nothing built.
**Code files:**
- [OK] `core/perceptual_identity.py`
- [OK] `core/soundscape.py`
**Data/evidence files:**
- [OK] `data/perceptual_identity_shadow.jsonl` -> data/perceptual_identity_shadow.jsonl (152 lines)
- [AMBIGUOUS] `world_objects.json` -> candidates: data/world_objects.json, data/_trash/20261228/labs/20261029_160832/world_objects.json, data/_trash/20261228/labs/20261029_160945/world_objects.json, data/_trash/20261228/labs/20261029_161202/world_objects.json, data/_trash/20261228/labs/20261029_161240/world_objects.json, data/_trash/20261228/labs/20261029_161318/world_objects.json, data/_trash/20261228/labs/20261029_174014/world_objects.json, data/_trash/20261228/labs/20261029_180914/world_objects.json, data/_trash/20261227/labs/20261028_130358/world_objects.json, data/_trash/20261227/labs/20261028_130506/world_objects.json, data/_trash/20261227/labs/20261028_130749/world_objects.json, data/_trash/20261227/labs/20261028_130846/world_objects.json, data/_trash/20261227/labs/20261028_130926/world_objects.json, data/_trash/20261227/labs/20261028_131022/world_objects.json, data/_trash/20261227/labs/20261028_173308/world_objects.json, data/_trash/20261227/labs/20261028_173644/world_objects.json, data/_trash/20261227/labs/20261028_173740/world_objects.json, data/_trash/20261227/labs/20261028_173818/world_objects.json, data/_state_ring/20261217_234050/world_objects.json, data/_state_ring/20261218_235156/world_objects.json, data/_state_ring/20261219_235955/world_objects.json, data/_state_ring/20261220_235156/world_objects.json, data/_state_ring/20261221_234123/world_objects.json, data/_state_ring/20261222_234542/world_objects.json, data/_state_ring/20261223_234951/world_objects.json, data/_state_ring/20261224_235508/world_objects.json, data/_state_ring/20261225_234309/world_objects.json, data/_state_ring/20261226_234738/world_objects.json, data/_state_ring/20261227_235338/world_objects.json, data/_state_ring/20261228_235959/world_objects.json, data/_state_ring/20261229_194411/world_objects.json, data/_state_ring/20261229_204422/world_objects.json, data/_state_ring/20261229_214432/world_objects.json, data/_state_ring/20261229_224443/world_objects.json, data/_state_ring/20261229_234454/world_objects.json, data/_state_ring/20261230_004505/world_objects.json, data/_state_ring/20261230_014517/world_objects.json, data/_state_ring/20261230_024527/world_objects.json, data/_state_ring/20261230_034538/world_objects.json, data/_state_ring/20261230_044548/world_objects.json, data/_state_ring/20261230_054559/world_objects.json, data/_state_ring/20261230_064608/world_objects.json, data/_state_ring/20261230_074618/world_objects.json, data/_state_ring/20261230_084628/world_objects.json, data/_state_ring/20261230_094639/world_objects.json, data/_state_ring/20261230_104650/world_objects.json, data/_state_ring/20261230_114713/world_objects.json, data/_state_ring/20261230_124725/world_objects.json, data/_state_ring/20261230_134737/world_objects.json, data/_state_ring/20261230_144748/world_objects.json, data/_state_ring/20261230_154759/world_objects.json, data/_state_ring/20261230_164810/world_objects.json, data/_state_ring/20261230_174820/world_objects.json, data/_state_ring/20261230_184834/world_objects.json, data/_state_ring/20261230_194845/world_objects.json, data/_state_ring/20261230_204856/world_objects.json, data/_state_ring/20261230_214910/world_objects.json, data/_state_ring/20261230_224925/world_objects.json, data/_state_ring/20261230_234944/world_objects.json, data/_state_ring/20261231_005008/world_objects.json, data/_state_ring/20261231_015028/world_objects.json, data/_state_ring/20261231_025053/world_objects.json, data/_state_ring/20261231_035113/world_objects.json, data/_state_ring/20261231_045138/world_objects.json, data/_state_ring/20261231_055200/world_objects.json, data/_state_ring/20261231_065227/world_objects.json, data/_state_ring/20261231_075310/world_objects.json, data/_state_ring/20261231_085328/world_objects.json, data/_state_ring/20261231_095357/world_objects.json, data/_state_ring/20261231_105425/world_objects.json, data/_state_ring/20261231_115508/world_objects.json, data/_state_ring/20261231_125521/world_objects.json, data/_state_ring/20261231_135535/world_objects.json, data/_state_ring/20261231_141540/world_objects.json, data/_state_ring/20261231_143544/world_objects.json, data/_state_ring/20261231_145550/world_objects.json, data/_state_ring/20261231_151554/world_objects.json, data/_state_ring/20261231_153558/world_objects.json, data/_state_ring/20261231_155602/world_objects.json, data/_state_ring/20261231_161629/world_objects.json, data/_state_ring/20261231_163633/world_objects.json, data/_state_ring/20261231_170057/world_objects.json, data/_state_ring/20261231_172104/world_objects.json, data/_state_ring/20261231_174107/world_objects.json, data/_state_ring/20261231_180111/world_objects.json, data/_state_ring/20261231_182115/world_objects.json, data/_state_ring/20261231_184120/world_objects.json, data/_state_ring/20261231_190124/world_objects.json, data/_state_ring/20261231_192132/world_objects.json, data/_state_ring/20261231_194135/world_objects.json, data/_state_ring/20261231_200141/world_objects.json, data/_lab/20261105_151615/world_objects.json, data/_lab/20261105_151654/world_objects.json, data/_lab/20261105_151942/world_objects.json, data/_lab/20261114_012536/world_objects.json, data/_lab/20261115_053933/world_objects.json, data/_lab/20261115_054038/world_objects.json, data/_lab/20261115_054920/world_objects.json, data/_lab/20261115_203950/world_objects.json, data/_lab/20261117_165327/world_objects.json, data/_lab/20261117_183542/world_objects.json, data/_lab/20261118_164648/world_objects.json, data/_lab/20261118_165309/world_objects.json, data/_lab/20261118_170054/world_objects.json, data/_lab/20261121_115328/world_objects.json, data/_lab/20261121_155437/world_objects.json, data/_lab/20261124_154936/world_objects.json, data/_lab/20261124_154936_p32016/world_objects.json, data/_lab/20261124_155548/world_objects.json, data/_lab/20261124_155548_p27228/world_objects.json, data/_lab/20261124_155553/world_objects.json, data/_lab/20261124_155553_p27812/world_objects.json, data/_lab/20261124_180411/world_objects.json, data/_lab/20261124_180710/world_objects.json, data/_lab/20261124_180716/world_objects.json, data/_lab/20261124_180900/world_objects.json, data/_lab/20261124_181002/world_objects.json, data/_lab/20261218_172207/world_objects.json, data/_lab/20261218_172252/world_objects.json, data/_lab/20261218_172903/world_objects.json, data/_lab/20261218_172951/world_objects.json, data/_lab/20261218_173043/world_objects.json, data/_lab/20261218_173128/world_objects.json, data/_lab/20261218_173215/world_objects.json, data/_lab/20261218_173300/world_objects.json, data/_lab/20261218_173348/world_objects.json, data/_lab/20261226_221706/world_objects.json, data/_lab/20261226_221851/world_objects.json, data/_lab/20261226_221922/world_objects.json, data/_lab/20261226_222644/world_objects.json, data/_lab/20261226_222857/world_objects.json, data/_lab/20261226_223328/world_objects.json, data/_lab/20261226_223459/world_objects.json, data/_lab/20261226_223913/world_objects.json, data/_lab/20261226_225005/world_objects.json, data/_lab/20261226_225318/world_objects.json, data/_lab/20261226_225402/world_objects.json, data/_lab/20261231_171730/world_objects.json, data/_lab/20261231_171909/world_objects.json, data/_lab/20261231_172136/world_objects.json, data/_lab/20261231_172238/world_objects.json, data/_lab/20261231_172517/world_objects.json, data/_lab/20261231_172650/world_objects.json, data/_lab/20261231_173116/world_objects.json, data/_lab/20261231_173303/world_objects.json
- [AMBIGUOUS] `world_substrate.json` -> candidates: data/world_substrate.json, data/_trash/20261228/labs/20261029_160832/world_substrate.json, data/_trash/20261228/labs/20261029_160945/world_substrate.json, data/_trash/20261228/labs/20261029_161202/world_substrate.json, data/_trash/20261228/labs/20261029_161240/world_substrate.json, data/_trash/20261228/labs/20261029_161318/world_substrate.json, data/_trash/20261228/labs/20261029_174014/world_substrate.json, data/_trash/20261228/labs/20261029_180914/world_substrate.json, data/_trash/20261227/labs/20261028_130358/world_substrate.json, data/_trash/20261227/labs/20261028_130506/world_substrate.json, data/_trash/20261227/labs/20261028_130749/world_substrate.json, data/_trash/20261227/labs/20261028_130846/world_substrate.json, data/_trash/20261227/labs/20261028_130926/world_substrate.json, data/_trash/20261227/labs/20261028_131022/world_substrate.json, data/_trash/20261227/labs/20261028_173308/world_substrate.json, data/_trash/20261227/labs/20261028_173644/world_substrate.json, data/_trash/20261227/labs/20261028_173740/world_substrate.json, data/_trash/20261227/labs/20261028_173818/world_substrate.json, data/_state_ring/20261217_234050/world_substrate.json, data/_state_ring/20261218_235156/world_substrate.json, data/_state_ring/20261219_235955/world_substrate.json, data/_state_ring/20261220_235156/world_substrate.json, data/_state_ring/20261221_234123/world_substrate.json, data/_state_ring/20261222_234542/world_substrate.json, data/_state_ring/20261223_234951/world_substrate.json, data/_state_ring/20261224_235508/world_substrate.json, data/_state_ring/20261225_234309/world_substrate.json, data/_state_ring/20261226_234738/world_substrate.json, data/_state_ring/20261227_235338/world_substrate.json, data/_state_ring/20261228_235959/world_substrate.json, data/_state_ring/20261229_194411/world_substrate.json, data/_state_ring/20261229_204422/world_substrate.json, data/_state_ring/20261229_214432/world_substrate.json, data/_state_ring/20261229_224443/world_substrate.json, data/_state_ring/20261229_234454/world_substrate.json, data/_state_ring/20261230_004505/world_substrate.json, data/_state_ring/20261230_014517/world_substrate.json, data/_state_ring/20261230_024527/world_substrate.json, data/_state_ring/20261230_034538/world_substrate.json, data/_state_ring/20261230_044548/world_substrate.json, data/_state_ring/20261230_054559/world_substrate.json, data/_state_ring/20261230_064608/world_substrate.json, data/_state_ring/20261230_074618/world_substrate.json, data/_state_ring/20261230_084628/world_substrate.json, data/_state_ring/20261230_094639/world_substrate.json, data/_state_ring/20261230_104650/world_substrate.json, data/_state_ring/20261230_114713/world_substrate.json, data/_state_ring/20261230_124725/world_substrate.json, data/_state_ring/20261230_134737/world_substrate.json, data/_state_ring/20261230_144748/world_substrate.json, data/_state_ring/20261230_154759/world_substrate.json, data/_state_ring/20261230_164810/world_substrate.json, data/_state_ring/20261230_174820/world_substrate.json, data/_state_ring/20261230_184834/world_substrate.json, data/_state_ring/20261230_194845/world_substrate.json, data/_state_ring/20261230_204856/world_substrate.json, data/_state_ring/20261230_214910/world_substrate.json, data/_state_ring/20261230_224925/world_substrate.json, data/_state_ring/20261230_234944/world_substrate.json, data/_state_ring/20261231_005008/world_substrate.json, data/_state_ring/20261231_015028/world_substrate.json, data/_state_ring/20261231_025053/world_substrate.json, data/_state_ring/20261231_035113/world_substrate.json, data/_state_ring/20261231_045138/world_substrate.json, data/_state_ring/20261231_055200/world_substrate.json, data/_state_ring/20261231_065227/world_substrate.json, data/_state_ring/20261231_075310/world_substrate.json, data/_state_ring/20261231_085328/world_substrate.json, data/_state_ring/20261231_095357/world_substrate.json, data/_state_ring/20261231_105425/world_substrate.json, data/_state_ring/20261231_115508/world_substrate.json, data/_state_ring/20261231_125521/world_substrate.json, data/_state_ring/20261231_135535/world_substrate.json, data/_state_ring/20261231_141540/world_substrate.json, data/_state_ring/20261231_143544/world_substrate.json, data/_state_ring/20261231_145550/world_substrate.json, data/_state_ring/20261231_151554/world_substrate.json, data/_state_ring/20261231_153558/world_substrate.json, data/_state_ring/20261231_155602/world_substrate.json, data/_state_ring/20261231_161629/world_substrate.json, data/_state_ring/20261231_163633/world_substrate.json, data/_state_ring/20261231_170057/world_substrate.json, data/_state_ring/20261231_172104/world_substrate.json, data/_state_ring/20261231_174107/world_substrate.json, data/_state_ring/20261231_180111/world_substrate.json, data/_state_ring/20261231_182115/world_substrate.json, data/_state_ring/20261231_184120/world_substrate.json, data/_state_ring/20261231_190124/world_substrate.json, data/_state_ring/20261231_192132/world_substrate.json, data/_state_ring/20261231_194135/world_substrate.json, data/_state_ring/20261231_200141/world_substrate.json, data/_lab/20261105_151615/world_substrate.json, data/_lab/20261105_151654/world_substrate.json, data/_lab/20261105_151942/world_substrate.json, data/_lab/20261106_073110/world_substrate.json, data/_lab/20261106_073220/world_substrate.json, data/_lab/20261106_084627/world_substrate.json, data/_lab/20261106_103947/world_substrate.json, data/_lab/20261106_105042/world_substrate.json, data/_lab/20261106_110211/world_substrate.json, data/_lab/20261106_225418/world_substrate.json, data/_lab/20261107_001216/world_substrate.json, data/_lab/20261107_131915/world_substrate.json, data/_lab/20261107_134204/world_substrate.json, data/_lab/20261114_012536/world_substrate.json, data/_lab/20261115_052901/world_substrate.json, data/_lab/20261115_053027/world_substrate.json, data/_lab/20261115_053933/world_substrate.json, data/_lab/20261115_054038/world_substrate.json, data/_lab/20261115_054920/world_substrate.json, data/_lab/20261115_203950/world_substrate.json, data/_lab/20261117_165327/world_substrate.json, data/_lab/20261117_183542/world_substrate.json, data/_lab/20261118_164648/world_substrate.json, data/_lab/20261118_164956/world_substrate.json, data/_lab/20261118_165309/world_substrate.json, data/_lab/20261118_165431/world_substrate.json, data/_lab/20261118_170054/world_substrate.json, data/_lab/20261120_104444/world_substrate.json, data/_lab/20261121_115328/world_substrate.json, data/_lab/20261121_155437/world_substrate.json, data/_lab/20261124_154044/world_substrate.json, data/_lab/20261124_154044_p41324/world_substrate.json, data/_lab/20261124_154936/world_substrate.json, data/_lab/20261124_154936_p32016/world_substrate.json, data/_lab/20261124_155548/world_substrate.json, data/_lab/20261124_155548_p27228/world_substrate.json, data/_lab/20261124_155553/world_substrate.json, data/_lab/20261124_155553_p27812/world_substrate.json, data/_lab/20261124_180121/world_substrate.json, data/_lab/20261124_180411/world_substrate.json, data/_lab/20261124_180710/world_substrate.json, data/_lab/20261124_180716/world_substrate.json, data/_lab/20261124_180900/world_substrate.json, data/_lab/20261124_181002/world_substrate.json, data/_lab/20261128_233441/world_substrate.json, data/_lab/20261128_233631/world_substrate.json, data/_lab/20261128_234048/world_substrate.json, data/_lab/20261128_234051/world_substrate.json, data/_lab/20261128_235308/world_substrate.json, data/_lab/20261129_000037/world_substrate.json, data/_lab/20261211_145248/world_substrate.json, data/_lab/20261211_145326/world_substrate.json, data/_lab/20261211_145404/world_substrate.json, data/_lab/20261211_145422/world_substrate.json, data/_lab/20261211_165707/world_substrate.json, data/_lab/20261212_212856/world_substrate.json, data/_lab/20261212_213123/world_substrate.json, data/_lab/20261215_103857/world_substrate.json, data/_lab/20261215_112750/world_substrate.json, data/_lab/20261215_112753/world_substrate.json, data/_lab/20261215_112923/world_substrate.json, data/_lab/20261215_112926/world_substrate.json, data/_lab/20261215_152325/world_substrate.json, data/_lab/20261218_172207/world_substrate.json, data/_lab/20261218_172252/world_substrate.json, data/_lab/20261218_172903/world_substrate.json, data/_lab/20261218_172951/world_substrate.json, data/_lab/20261218_173043/world_substrate.json, data/_lab/20261218_173128/world_substrate.json, data/_lab/20261218_173215/world_substrate.json, data/_lab/20261218_173300/world_substrate.json, data/_lab/20261218_173348/world_substrate.json, data/_lab/20261224_165922/world_substrate.json, data/_lab/20261226_221706/world_substrate.json, data/_lab/20261226_221851/world_substrate.json, data/_lab/20261226_221922/world_substrate.json, data/_lab/20261226_222644/world_substrate.json, data/_lab/20261226_222857/world_substrate.json, data/_lab/20261226_223328/world_substrate.json, data/_lab/20261226_223459/world_substrate.json, data/_lab/20261226_223913/world_substrate.json, data/_lab/20261226_225005/world_substrate.json, data/_lab/20261226_225318/world_substrate.json, data/_lab/20261226_225402/world_substrate.json, data/_lab/20261231_133124/world_substrate.json, data/_lab/20261231_133139/world_substrate.json, data/_lab/20261231_133157/world_substrate.json, data/_lab/20261231_133225/world_substrate.json, data/_lab/20261231_171730/world_substrate.json, data/_lab/20261231_171909/world_substrate.json, data/_lab/20261231_172136/world_substrate.json, data/_lab/20261231_172238/world_substrate.json, data/_lab/20261231_172517/world_substrate.json, data/_lab/20261231_172650/world_substrate.json, data/_lab/20261231_173116/world_substrate.json, data/_lab/20261231_173303/world_substrate.json

### post_restart_checks (staged)
**Idea:** Checklist for the next Du start: four switches that missed the last boot plus 12-31 flag report follow-ups
**Code files:**
- [OK] `nodes/idle_thought/opener_diversity.py`
**Data/evidence files:**
- [MISSING] `data/consolidation_judge_revised_shadow.jsonl`
- [OK] `data/homeostasis_shadow.jsonl` -> data/homeostasis_shadow.jsonl (11902 lines)
- [MISSING] `data/switches_loaded.json`
- [MISSING] `data/wrist_boxes_log.jsonl`

### pre_speech_pipeline_latency (staged)
**Idea:** DESIGNED, nothing built. D-0759 (P): the 73 s human-arrival-to-speech wait is the serial Reflection/Critic/Executive pipeline; plan drafted J-3981, Phase 0 wall-time shadow queued J-4017.
**Code files:**
- [OK] `core/hedge_agreement_log.py`
- [OK] `core/node_base.py`
- [OK] `core/orchestrator.py`
- [OK] `core/pipeline_stage_shadow.py`
- [OK] `core/schema.py`
- [OK] `core/speech_timing_shadow.py`

### project_boxes (staged)
**Idea:** Project boxes: the other projects given to Du in DuX1 boxes on his wrist; catalogue and device access built 12-29, switch live, no use recorded 12-31
**Code files:**
- [OK] `boxdoor.py` -> scripts/dux1n/boxdoor.py
- [OK] `boxshape.py` -> scripts/dux1n/boxshape.py
- [OK] `build_boxes.py` -> scripts/dux1n/build_boxes.py
- [OK] `core/dispatch.py`
- [OK] `core/dux1n_door.py`
- [OK] `core/wandering.py`
- [OK] `core/wrist_boxes.py`
- [OK] `core/wrist_interview.py`
- [OK] `scan_open_boxes.py` -> scripts/dux1n/scan_open_boxes.py
- [OK] `scripts/_test_wrist_boxes.py`
- [OK] `tests/test_boxdoor.py` -> scripts/dux1n/tests/test_boxdoor.py
**Data/evidence files:**
- [OK] `build_report.json` -> data/project_boxes/build_report.json (3563B)
- [MISSING] `data/wrist_boxes.json`
- [MISSING] `data/wrist_boxes_log.jsonl`
- [OK] `data/wrist_device_log.jsonl` -> data/wrist_device_log.jsonl (622 lines)

### prompt_manager (staged)
**Idea:** Scripted prompt manager plan (docs/staged/prompt_manager.md): provenance + versioned wording first, pools last; P0 built 2026-11-14, uncommitted, restart-gated
**Code files:**
- [OK] `core/concerns.py`
- [OK] `core/condensed_thought.py`
- [OK] `core/look_render_ledger.py`
- [OK] `core/model_client.py`
- [OK] `core/phrasing.py`
- [OK] `core/prompt_budget.py`
- [OK] `core/prompt_lines.py`
- [OK] `core/sensorium.py`
- [OK] `core/steer_edge.py`
- [OK] `nodes/inner_monologue_node.py`
- [MISSING] `prompt_registry.py`
- [OK] `scripts/_test_j1756_farewell_variants.py`
- [OK] `scripts/_test_prompt_lines_golden.py`
- [OK] `scripts/_test_prompt_manager_p0_provenance.py`
- [MISSING] `scripts/_test_prompt_pools_lint.py`
- [OK] `scripts/_test_prompt_table_orphans.py`
- [OK] `scripts/prompt_manager_p0_baseline.py`
- [MISSING] `scripts/prompt_replay.py`
- [OK] `scripts/run_nascence.py`
**Data/evidence files:**
- [OK] `data/idle_prompt_samples.jsonl` -> data/idle_prompt_samples.jsonl (513 lines)
- [OK] `data/prompt_provenance.jsonl` -> data/prompt_provenance.jsonl (77 lines)
- [OK] `docs/prompt_registry.jsonl` -> docs/prompt_registry.jsonl (197 lines)
- [OK] `prompt_budget_shadow.jsonl` -> data/prompt_budget_shadow.jsonl (86052 lines)
- [OK] `steer_edge_log.jsonl` -> data/steer_edge_log.jsonl (8379 lines)

### prompt_program (staged)
**Idea:** Prompt program (staged 2026-11-23): the index over the plans about Du's prompts, saying which plan owns which decision and in what order they depend; owns no design, nothing built
**Code files:**
- [OK] `core/prompt_budget.py`
- [OK] `core/prompt_lines.py`
- [OK] `core/seat_table.py`
- [OK] `scripts/du_prompt_benchmark_suite.py`
- [OK] `scripts/moe_seat_benchmark.py`
- [OK] `scripts/prompt_site_census.py`
- [OK] `scripts/prompt_writer_lab.py`
**Data/evidence files:**
- [OK] `data/llm_calls.jsonl` -> data/llm_calls.jsonl (8245 lines)
- [OK] `data/prompt_provenance.jsonl` -> data/prompt_provenance.jsonl (77 lines)
- [OK] `docs/prompt_registry.jsonl` -> docs/prompt_registry.jsonl (197 lines)

### prompt_registry (staged)
**Idea:** Prompt registry (docs/staged/prompt_registry.md): single list of every LLM prompt Du sends, kept honest by prompt_registry.py check; built and maintained since 2026-10-31
**Code files:**
- [OK] `scripts/prompt_site_census.py`
**Data/evidence files:**
- [OK] `docs/prompt_registry.jsonl` -> docs/prompt_registry.jsonl (197 lines)

### prompt_seat_routing (staged)
**Idea:** 🔵 Plan to route each Du prompt to the best model seat via a prompt-to-seat table instead of by lane; staged 2026-11-19, five founder rulings D-0872..D-0876, nothing built
**Code files:**
- [OK] `core/judge_panel.py`
- [OK] `core/model_client.py`
- [OK] `scripts/du_prompt_benchmark_suite.py`
**Data/evidence files:**
- [OK] `data/llm_calls.jsonl` -> data/llm_calls.jsonl (8245 lines)
- [MISSING] `data/prompt_seat_shadow.jsonl`
- [OK] `data/prompt_seat_table.json` -> data/prompt_seat_table.json (381B)
- [OK] `docs/prompt_registry.jsonl` -> docs/prompt_registry.jsonl (197 lines)

### prompt_writer_llm (staged)
**Idea:** Staged plan docs/staged/prompt_writer_llm.md (11-22): offline test arms for a prompt-writing/selecting LLM inside the MoE seat benchmark; D-1012 open; nothing built
**Code files:**
- [OK] `core/judge_panel.py`
- [OK] `core/model_client.py`
- [OK] `core/prompt_budget.py`
- [OK] `nodes/inner_monologue_node.py`
- [OK] `scripts/_test_prompt_writer_lab.py`
- [OK] `scripts/du_prompt_benchmark_suite.py`
- [OK] `scripts/prompt_writer_lab.py`
**Data/evidence files:**
- [OK] `data/idle_prompt_samples.jsonl` -> data/idle_prompt_samples.jsonl (513 lines)
- [OK] `data/lab/du_benchmark_fixtures_p0.json` -> data/lab/du_benchmark_fixtures_p0.json (441342B)
- [OK] `docs/prompt_registry.jsonl` -> docs/prompt_registry.jsonl (197 lines)

### provenance_labels (staged)
**Idea:** Provenance on everything (D-1467): model, site and sources recorded per item, labels read by Du; phases 1-2 built, not yet live
**Code files:**
- [OK] `core/model_client.py`
- [OK] `core/provenance.py`
- [OK] `core/scholar.py`
- [OK] `core/source_record.py`
- [OK] `scripts/dux1/carriers.py`
**Data/evidence files:**
- [OK] `data/llm_latency.jsonl` -> data/llm_latency.jsonl (517029 lines)
- [OK] `docs/prompt_registry.jsonl` -> docs/prompt_registry.jsonl (197 lines)
- [AMBIGUOUS] `dream_log.jsonl` -> candidates: data/dream_log.jsonl, data/_trash/20261227/labs/20261028_090331/dream_log.jsonl, data/_trash/20261227/labs/20261028_090558/dream_log.jsonl, data/_trash/20261227/labs/20261028_090745/dream_log.jsonl, data/_lab/20261105_151216/dream_log.jsonl, data/_lab/20261105_151225/dream_log.jsonl, data/_lab/20261105_151436/dream_log.jsonl, data/_lab/20261105_151438/dream_log.jsonl, data/_lab/20261105_151854/dream_log.jsonl, data/_lab/20261105_151905/dream_log.jsonl, data/_lab/20261105_151947/dream_log.jsonl, data/_lab/20261105_165539/dream_log.jsonl, data/_lab/20261105_200919/dream_log.jsonl, data/_lab/20261105_200932/dream_log.jsonl, data/_lab/20261106_225634/dream_log.jsonl, data/_lab/20261106_225649/dream_log.jsonl, data/_lab/20261106_225656/dream_log.jsonl, data/_lab/20261106_225834/dream_log.jsonl, data/_lab/20261106_230057/dream_log.jsonl, data/_lab/20261106_230059/dream_log.jsonl, data/_lab/20261106_230235/dream_log.jsonl, data/_lab/20261106_230237/dream_log.jsonl, data/_lab/20261106_230310/dream_log.jsonl, data/_lab/20261106_230723/dream_log.jsonl, data/_lab/20261114_235427/dream_log.jsonl, data/_lab/20261114_235433/dream_log.jsonl, data/_lab/20261115_202318/dream_log.jsonl, data/_lab/20261115_202323/dream_log.jsonl, data/_lab/20261116_162923/dream_log.jsonl, data/_lab/20261116_162947/dream_log.jsonl, data/_lab/20261117_171500/dream_log.jsonl, data/_lab/20261126_140838/dream_log.jsonl, data/_lab/20261126_141222/dream_log.jsonl, data/_lab/20261211_162213/dream_log.jsonl
- [AMBIGUOUS] `teacher_state.json` -> candidates: data/teacher_state.json, data/_state_ring/20261218_235156/teacher_state.json, data/_state_ring/20261219_235955/teacher_state.json, data/_state_ring/20261220_235156/teacher_state.json, data/_state_ring/20261221_234123/teacher_state.json, data/_state_ring/20261222_234542/teacher_state.json, data/_state_ring/20261223_234951/teacher_state.json, data/_state_ring/20261224_235508/teacher_state.json, data/_state_ring/20261225_234309/teacher_state.json, data/_state_ring/20261226_234738/teacher_state.json, data/_state_ring/20261227_235338/teacher_state.json, data/_state_ring/20261228_235959/teacher_state.json, data/_state_ring/20261229_194411/teacher_state.json, data/_state_ring/20261229_204422/teacher_state.json, data/_state_ring/20261229_214432/teacher_state.json, data/_state_ring/20261229_224443/teacher_state.json, data/_state_ring/20261229_234454/teacher_state.json, data/_state_ring/20261230_004505/teacher_state.json, data/_state_ring/20261230_014517/teacher_state.json, data/_state_ring/20261230_024527/teacher_state.json, data/_state_ring/20261230_034538/teacher_state.json, data/_state_ring/20261230_044548/teacher_state.json, data/_state_ring/20261230_054559/teacher_state.json, data/_state_ring/20261230_064608/teacher_state.json, data/_state_ring/20261230_074618/teacher_state.json, data/_state_ring/20261230_084628/teacher_state.json, data/_state_ring/20261230_094639/teacher_state.json, data/_state_ring/20261230_104650/teacher_state.json, data/_state_ring/20261230_114713/teacher_state.json, data/_state_ring/20261230_124725/teacher_state.json, data/_state_ring/20261230_134737/teacher_state.json, data/_state_ring/20261230_144748/teacher_state.json, data/_state_ring/20261230_154759/teacher_state.json, data/_state_ring/20261230_164810/teacher_state.json, data/_state_ring/20261230_174820/teacher_state.json, data/_state_ring/20261230_184834/teacher_state.json, data/_state_ring/20261230_194845/teacher_state.json, data/_state_ring/20261230_204856/teacher_state.json, data/_state_ring/20261230_214910/teacher_state.json, data/_state_ring/20261230_224925/teacher_state.json, data/_state_ring/20261230_234944/teacher_state.json, data/_state_ring/20261231_005008/teacher_state.json, data/_state_ring/20261231_015028/teacher_state.json, data/_state_ring/20261231_025053/teacher_state.json, data/_state_ring/20261231_035113/teacher_state.json, data/_state_ring/20261231_045138/teacher_state.json, data/_state_ring/20261231_055200/teacher_state.json, data/_state_ring/20261231_065227/teacher_state.json, data/_state_ring/20261231_075310/teacher_state.json, data/_state_ring/20261231_085328/teacher_state.json, data/_state_ring/20261231_095357/teacher_state.json, data/_state_ring/20261231_105425/teacher_state.json, data/_state_ring/20261231_115508/teacher_state.json, data/_state_ring/20261231_125521/teacher_state.json, data/_state_ring/20261231_135535/teacher_state.json, data/_state_ring/20261231_141540/teacher_state.json, data/_state_ring/20261231_143544/teacher_state.json, data/_state_ring/20261231_145550/teacher_state.json, data/_state_ring/20261231_151554/teacher_state.json, data/_state_ring/20261231_153558/teacher_state.json, data/_state_ring/20261231_155602/teacher_state.json, data/_state_ring/20261231_161629/teacher_state.json, data/_state_ring/20261231_163633/teacher_state.json, data/_state_ring/20261231_170057/teacher_state.json, data/_state_ring/20261231_172104/teacher_state.json, data/_state_ring/20261231_174107/teacher_state.json, data/_state_ring/20261231_180111/teacher_state.json, data/_state_ring/20261231_182115/teacher_state.json, data/_state_ring/20261231_184120/teacher_state.json, data/_state_ring/20261231_190124/teacher_state.json, data/_state_ring/20261231_192132/teacher_state.json, data/_state_ring/20261231_194135/teacher_state.json, data/_state_ring/20261231_200141/teacher_state.json, data/_lab/20261209_131046/teacher_state.json, data/_lab/20261209_141517/teacher_state.json, data/_lab/20261209_141649/teacher_state.json, data/_lab/20261209_145544/teacher_state.json, data/_lab/20261209_145647/teacher_state.json, data/_lab/20261209_151919/teacher_state.json, data/_lab/20261209_183833/teacher_state.json, data/_lab/20261211_183047/teacher_state.json, data/_lab/20261215_103916/teacher_state.json, data/_lab/20261219_034410/teacher_state.json, data/_lab/20261219_035950/teacher_state.json, data/_lab/20261224_170248/teacher_state.json, data/_lab/20261224_170528/teacher_state.json, data/_lab/20261224_170841/teacher_state.json, data/_lab/20261224_171052/teacher_state.json, data/_lab/20261229_052039/teacher_state.json, data/_lab/20261229_084349/teacher_state.json
- [AMBIGUOUS] `thread.jsonl` -> candidates: data/_lab/20261229_040557/corr_dir/darwin/thread.jsonl, data/_lab/20261229_040557/corr_dir/keats/thread.jsonl, data/_lab/20261229_040557/corr_dir/twain/thread.jsonl, data/_lab/20261229_035622/corr_dir/darwin/thread.jsonl, data/_lab/20261229_035622/corr_dir/keats/thread.jsonl, data/_lab/20261229_035622/corr_dir/twain/thread.jsonl, data/_lab/20261229_034630/corr_dir/darwin/thread.jsonl, data/_lab/20261229_034630/corr_dir/keats/thread.jsonl, data/_lab/20261229_034630/corr_dir/twain/thread.jsonl, data/_lab/20261229_033634/corr_dir/darwin/thread.jsonl, data/_lab/20261229_033634/corr_dir/keats/thread.jsonl, data/_lab/20261229_033634/corr_dir/twain/thread.jsonl, data/_lab/20261229_022831/corr_dir/darwin/thread.jsonl, data/_lab/20261229_022831/corr_dir/keats/thread.jsonl, data/_lab/20261229_022831/corr_dir/twain/thread.jsonl, data/_lab/20261229_022704/Correspondence/darwin/thread.jsonl, data/_lab/20261229_022704/Correspondence/keats/thread.jsonl, data/_lab/20261229_022704/Correspondence/twain/thread.jsonl, data/_lab/20261226_231406/corr_dir/darwin/thread.jsonl, data/_lab/20261226_231406/corr_dir/keats/thread.jsonl, data/_lab/20261226_231406/corr_dir/twain/thread.jsonl, data/_lab/20261226_230447/corr_dir/darwin/thread.jsonl, data/_lab/20261226_230447/corr_dir/keats/thread.jsonl, data/_lab/20261226_230447/corr_dir/twain/thread.jsonl, data/_lab/20261226_225850/corr_dir/darwin/thread.jsonl, data/_lab/20261226_225850/corr_dir/keats/thread.jsonl, data/_lab/20261226_225850/corr_dir/twain/thread.jsonl, data/_lab/20261226_224907/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261226_224907/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261226_224907/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261226_224907/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261226_224907/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261226_224907/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261226_224907/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261226_224907/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261226_224904/corr_dir/darwin/thread.jsonl, data/_lab/20261226_224904/corr_dir/keats/thread.jsonl, data/_lab/20261226_224904/corr_dir/twain/thread.jsonl, data/_lab/20261226_223727/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261226_223727/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261226_223727/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261226_223727/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261226_223727/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261226_223727/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261226_223727/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261226_223727/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261226_221734/Correspondence/darwin/thread.jsonl, data/_lab/20261226_221734/Correspondence/twain/thread.jsonl, data/_lab/20261226_221626/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261226_221626/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261226_221626/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261226_221626/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261226_221626/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261226_221626/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261226_221626/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261226_221626/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261226_221522/corr_dir/darwin/thread.jsonl, data/_lab/20261226_221522/corr_dir/keats/thread.jsonl, data/_lab/20261226_221522/corr_dir/twain/thread.jsonl, data/_lab/20261225_165359/corr_dir/darwin/thread.jsonl, data/_lab/20261225_165359/corr_dir/keats/thread.jsonl, data/_lab/20261225_165359/corr_dir/twain/thread.jsonl, data/_lab/20261224_090928/corr_dir/buddha/thread.jsonl, data/_lab/20261224_090928/corr_dir/smith/thread.jsonl, data/_lab/20261224_090927/corr_dir/darwin/thread.jsonl, data/_lab/20261224_090927/corr_dir/twain/thread.jsonl, data/_lab/20261213_083324/Correspondence/darwin/thread.jsonl, data/_lab/20261213_083324/Correspondence/twain/thread.jsonl, data/_lab/20261211_174054/corr_dir/darwin/thread.jsonl, data/_lab/20261211_174054/corr_dir/twain/thread.jsonl, data/_lab/20261211_174022/corr_dir/darwin/thread.jsonl, data/_lab/20261211_174022/corr_dir/twain/thread.jsonl, data/_lab/20261211_174004/Correspondence/darwin/thread.jsonl, data/_lab/20261211_174004/Correspondence/twain/thread.jsonl, data/_lab/20261211_173915/corr_dir/darwin/thread.jsonl, data/_lab/20261211_173915/corr_dir/twain/thread.jsonl, data/_lab/20261211_162727/corr_dir/darwin/thread.jsonl, data/_lab/20261211_162727/corr_dir/twain/thread.jsonl, data/_lab/20261211_155858/corr_dir/smith/thread.jsonl, data/_lab/20261211_155858/corr_dir/twain/thread.jsonl, data/_lab/20261209_123908/Correspondence/smith/thread.jsonl, data/_lab/20261209_123908/Correspondence/twain/thread.jsonl, data/_lab/20261209_123848/Correspondence/smith/thread.jsonl, data/_lab/20261209_123848/Correspondence/twain/thread.jsonl, data/_lab/20261209_084333/corr_dir/smith/thread.jsonl, data/_lab/20261209_084333/corr_dir/twain/thread.jsonl, data/_lab/20261209_084331_p8304/corr_dir/buddha/thread.jsonl, data/_lab/20261209_084331_p8304/corr_dir/smith/thread.jsonl, data/_lab/20261209_084329/corr_dir/darwin/thread.jsonl, data/_lab/20261209_084329/corr_dir/twain/thread.jsonl, data/_lab/20261124_180416/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261124_180416/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261124_180416/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261124_180416/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261124_180416/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261124_180416/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261124_180416/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261124_180416/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261124_180109/Correspondence/smith/thread.jsonl, data/_lab/20261124_180109/Correspondence/twain/thread.jsonl, data/_lab/20261124_154838/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261124_154838/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261124_154838/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261124_154838/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261124_154838/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261124_154838/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261124_154838/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261124_154838/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261124_154837/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261124_154837/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261124_154837/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261124_154837/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261124_154837/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261124_154837/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261124_154837/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261124_154837/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261124_154001_p35508/Correspondence/smith/thread.jsonl, data/_lab/20261124_154001_p35508/Correspondence/twain/thread.jsonl, data/_lab/20261124_154001/Correspondence/smith/thread.jsonl, data/_lab/20261124_154001/Correspondence/twain/thread.jsonl, data/_lab/20261120_103403/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261120_103403/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261120_103403/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261120_103403/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261120_103403/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261120_103403/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261120_103403/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261120_103403/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261118_170303/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261118_170303/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261118_170303/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261118_170303/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261118_170303/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261118_170303/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261118_170303/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261118_170303/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261118_165748/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261118_165748/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261118_165748/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261118_165748/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261118_165748/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261118_165748/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261118_165748/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261118_165748/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261118_165253/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261118_165253/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261118_165253/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261118_165253/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261118_165253/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261118_165253/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261118_165253/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261118_165253/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261118_161657/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261118_161657/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261118_161657/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261118_161657/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261118_161657/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261118_161657/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261118_161657/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261118_161657/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261118_161507/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261118_161507/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261118_161507/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261118_161507/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261118_161507/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261118_161507/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261118_161507/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261118_161507/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261115_053548/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261115_053548/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261115_053548/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261115_053548/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261115_053548/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261115_053548/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261115_053548/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261115_053548/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261115_053046/Correspondence/smith/thread.jsonl, data/_lab/20261115_053046/Correspondence/twain/thread.jsonl, data/_lab/20261114_213331/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261114_213331/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261114_213331/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261114_213331/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261114_213331/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261114_213331/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261114_213331/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261114_213331/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261114_023004/sandbox_data/Correspondence/buddha/thread.jsonl, data/_lab/20261114_023004/sandbox_data/Correspondence/darwin/thread.jsonl, data/_lab/20261114_023004/sandbox_data/Correspondence/keats/thread.jsonl, data/_lab/20261114_023004/sandbox_data/Correspondence/lovelace/thread.jsonl, data/_lab/20261114_023004/sandbox_data/Correspondence/marcus/thread.jsonl, data/_lab/20261114_023004/sandbox_data/Correspondence/shackleton/thread.jsonl, data/_lab/20261114_023004/sandbox_data/Correspondence/smith/thread.jsonl, data/_lab/20261114_023004/sandbox_data/Correspondence/twain/thread.jsonl, data/_lab/20261107_134935/Correspondence/darwin/thread.jsonl, data/_lab/20261107_134935/Correspondence/twain/thread.jsonl, data/_lab/20261107_134149/Correspondence/smith/thread.jsonl, data/_lab/20261107_134149/Correspondence/twain/thread.jsonl, data/_lab/20261107_132634/Correspondence/darwin/thread.jsonl, data/_lab/20261107_132634/Correspondence/twain/thread.jsonl, data/_lab/20261107_131900/Correspondence/smith/thread.jsonl, data/_lab/20261107_131900/Correspondence/twain/thread.jsonl, data/_lab/20261106_221809/Correspondence/darwin/thread.jsonl, data/_lab/20261106_221809/Correspondence/twain/thread.jsonl, data/_lab/20261106_221801/Correspondence/smith/thread.jsonl, data/_lab/20261106_221801/Correspondence/twain/thread.jsonl, data/_lab/20261106_221523/Correspondence/darwin/thread.jsonl, data/_lab/20261106_221523/Correspondence/twain/thread.jsonl, data/_lab/20261106_221521/Correspondence/smith/thread.jsonl, data/_lab/20261106_221521/Correspondence/twain/thread.jsonl, data/_lab/20261106_140008/Correspondence/darwin/thread.jsonl, data/_lab/20261106_133027/Correspondence/darwin/thread.jsonl, data/_lab/20261106_133018/Correspondence/darwin/thread.jsonl, data/_lab/20261106_133016/Correspondence/darwin/thread.jsonl, data/_lab/20261106_123336/Correspondence/darwin/thread.jsonl, data/_lab/20261106_123336/Correspondence/smith/thread.jsonl, data/_lab/20261106_123327/Correspondence/darwin/thread.jsonl, data/_lab/20261106_123326/Correspondence/smith/thread.jsonl, data/_lab/20261106_123316/Correspondence/smith/thread.jsonl, data/_lab/20261106_123316/Correspondence/twain/thread.jsonl, data/_lab/20261106_123247/Correspondence/smith/thread.jsonl, data/_lab/20261106_123247/Correspondence/twain/thread.jsonl, data/_lab/20261106_123226/Correspondence/smith/thread.jsonl, data/_lab/20261106_123226/Correspondence/twain/thread.jsonl, data/_lab/20261106_123212/Correspondence/buddha/thread.jsonl, data/_lab/20261106_123212/Correspondence/smith/thread.jsonl, data/_lab/20261106_123209/Correspondence/darwin/thread.jsonl, data/_lab/20261106_123209/Correspondence/twain/thread.jsonl, data/_lab/20261106_123132/Correspondence/buddha/thread.jsonl, data/_lab/20261106_123132/Correspondence/smith/thread.jsonl, data/_lab/20261106_123121/Correspondence/darwin/thread.jsonl, data/_lab/20261106_123121/Correspondence/twain/thread.jsonl, data/_lab/20261106_122326/Correspondence/smith/thread.jsonl, data/_lab/20261106_122326/Correspondence/twain/thread.jsonl, data/_lab/20261106_121717/Correspondence/smith/thread.jsonl, data/_lab/20261106_121717/Correspondence/twain/thread.jsonl, data/_lab/20261106_111318/Correspondence/darwin/thread.jsonl, data/_lab/20261106_110445/Correspondence/smith/thread.jsonl, data/_lab/20261106_104614/Correspondence/darwin/thread.jsonl, data/_lab/20261106_104614/Correspondence/twain/thread.jsonl, data/_lab/20261106_104150/Correspondence/smith/thread.jsonl, data/_lab/20261106_104150/Correspondence/twain/thread.jsonl, data/_lab/20261106_104129/Correspondence/smith/thread.jsonl, data/_lab/20261106_104129/Correspondence/twain/thread.jsonl, data/_lab/20261106_104044/Correspondence/smith/thread.jsonl, data/_lab/20261106_104026/Correspondence/darwin/thread.jsonl, data/_lab/20261106_104014/Correspondence/smith/thread.jsonl, data/_lab/20261106_103927/Correspondence/darwin/thread.jsonl, data/_lab/20261106_103927/Correspondence/twain/thread.jsonl, data/_lab/20261106_103918/Correspondence/darwin/thread.jsonl, data/_lab/20261106_103918/Correspondence/twain/thread.jsonl, data/_lab/20261106_103912/Correspondence/buddha/thread.jsonl, data/_lab/20261106_103912/Correspondence/smith/thread.jsonl, data/_lab/20261106_103910/Correspondence/darwin/thread.jsonl, data/_lab/20261106_103910/Correspondence/twain/thread.jsonl, data/_lab/20261105_175734/Correspondence/buddha/thread.jsonl, data/_lab/20261105_175734/Correspondence/smith/thread.jsonl, data/_lab/20261105_165811/Correspondence/buddha/thread.jsonl, data/_lab/20261105_165811/Correspondence/smith/thread.jsonl, data/_lab/20261105_154643/Correspondence/buddha/thread.jsonl, data/_lab/20261105_154643/Correspondence/smith/thread.jsonl, data/_lab/20261105_152738/Correspondence/darwin/thread.jsonl, data/_lab/20261105_152738/Correspondence/twain/thread.jsonl, data/_lab/20261105_152732/Correspondence/buddha/thread.jsonl, data/_lab/20261105_152732/Correspondence/smith/thread.jsonl, data/_lab/20261105_152713/Correspondence/buddha/thread.jsonl, data/_lab/20261105_152713/Correspondence/smith/thread.jsonl, data/_lab/20261105_152700/Correspondence/buddha/thread.jsonl, data/_lab/20261105_152700/Correspondence/smith/thread.jsonl, data/_lab/20261105_152636/Correspondence/buddha/thread.jsonl, data/_lab/20261105_152636/Correspondence/smith/thread.jsonl, data/Correspondence/buddha/thread.jsonl, data/Correspondence/darwin/thread.jsonl, data/Correspondence/keats/thread.jsonl, data/Correspondence/lovelace/thread.jsonl, data/Correspondence/marcus/thread.jsonl, data/Correspondence/shackleton/thread.jsonl, data/Correspondence/smith/thread.jsonl, data/Correspondence/twain/thread.jsonl

### question_cargo (staged)
**Idea:** 🟡 SHADOW — Nascence — QUESTION CARGO / THE FOLLOW LINE (docs/staged/question_cargo.md, staged+reshaped 2026-10-27 from T-0102/I-0100): every question or claim of Du's, from ANY source, boards a side line through HIS OWN MEMORY (grounds, why, consequences, connections; against parked with prove/disprove), judged, returned tagged, settled by id. D-0494 RULED 10-28; Phase 0 + Phase 1 BUILT and MERGED to master c5454428, FOLLOW_LINE=live; nothing live until Du restarts; J-2458 first read.
**Code files:**
- [OK] `core/cargo_types.py`
- [OK] `core/closure.py`
- [OK] `core/evidence_recall.py`
- [OK] `core/follow_line.py`
- [OK] `core/follow_own_material.py`
- [OK] `core/frontier.py`
- [OK] `core/procedures.py`
- [OK] `core/pursuits.py`
- [OK] `core/reading.py`
- [OK] `core/study_note.py`
- [AMBIGUOUS] `coupling_rides.py` -> candidates: core/coupling_rides.py, data/_lab/J-5740/code/core/coupling_rides.py
- [AMBIGUOUS] `inner_monologue_node.py` -> candidates: nodes/inner_monologue_node.py, data/_lab/J-5740/code/nodes/inner_monologue_node.py
**Data/evidence files:**
- [OK] `data/logs/follow_line_shadow.jsonl` -> data/logs/follow_line_shadow.jsonl (172863 lines)

### questions_around_acts (staged)
**Idea:** Questions around acts (I-0259): Du asks himself what/why/where/how before and after a hand act; stage 0 record-only merged
**Code files:**
- [OK] `core/act_questions.py`
- [OK] `core/affordances.py`
- [OK] `core/dispatch.py`
- [OK] `core/fieldcraft.py`
- [OK] `core/hand_outcome_affect_shadow.py`
- [OK] `core/hands.py`
- [OK] `core/item_recall.py`
- [OK] `core/memory_service.py`
- [OK] `core/self_ask.py`
- [OK] `core/served_source.py`
- [OK] `nodes/idle_thought/after_thought_ask_back.py`
- [OK] `nodes/idle_thought/closing_ask.py`
- [MISSING] `nodes/idle_thought/seed_part_act_questions.py`
- [OK] `nodes/idle_thought/seed_part_item_recall.py`
- [OK] `nodes/idle_thought/seed_part_refusal_memory.py`
- [OK] `nodes/inner_monologue_node.py`
- [OK] `scripts/act_questions_replay.py`
**Data/evidence files:**
- [OK] `data/garden_ledger.jsonl` -> data/garden_ledger.jsonl (103 lines)
- [OK] `data/hands_trace.jsonl` -> data/hands_trace.jsonl (83107 lines)
- [MISSING] `data/logs/act_question_answers.jsonl`
- [OK] `data/logs/act_questions.jsonl` -> data/logs/act_questions.jsonl (29 lines)
- [OK] `data/logs/self_ask.jsonl` -> data/logs/self_ask.jsonl (3 lines)

### real_hearing (staged)
**Idea:** Real Hearing staged plan (2026-10-08, J-1962) - a microphone as a window in Du's study; features-only ear process; DESIGNED only, no code, nothing scheduled (D-0378..D-0381)
**Code files:**
- [OK] `core/audio_features.py`
- [OK] `core/heard.py`
- [OK] `core/listening.py`
- [OK] `core/real_ear.py`
- [OK] `core/real_voice.py`
- [OK] `core/sound_knowledge.py`
- [OK] `core/soundscape.py`
- [OK] `core/transport_manager.py`
- [OK] `scripts/_test_real_ear.py`
- [OK] `scripts/run_nascence.py`
**Data/evidence files:**
- [OK] `data/real_ear/heard.jsonl` -> data/real_ear/heard.jsonl (7870 lines)
- [OK] `data/real_ear/voices.json` -> data/real_ear/voices.json (5359B)

### real_sight (staged)
**Idea:** Du's webcam eye: a screen in his study shows the founder's room; flag NASCENCE_SCREEN=1; first live look 12-23
**Code files:**
- [OK] `core/actions.py`
- [OK] `core/coupling_rides.py`
- [OK] `core/model_client.py`
- [OK] `core/perceptual_identity.py`
- [OK] `core/real_sight.py`
- [OK] `core/room_screen.py`
- [OK] `core/sensorium.py`
- [OK] `core/study_life.py`
- [OK] `nodes/inner_monologue_node.py`
- [OK] `scripts/_test_room_screen.py`
- [OK] `scripts/supervisor.py`
- [OK] `tests/test_real_sight.py`
**Data/evidence files:**
- [OK] `data/real_sight/looks.jsonl` -> data/real_sight/looks.jsonl (2 lines)

### reasoning_battery (staged)
**Idea:** Staged plan (docs/staged/reasoning_battery.md, 2026-11-30): reasoning battery plus teaching ablation to test claim rungs 4 and 5; design only, buildable offline, waits on three founder calls
_No code/data files referenced — pure design/research doc._

### record_built_prompts (staged)
**Idea:** Record-built factory prompts from DuX1 records; draft, nothing built, waits on DuX1 S2 (J-5951)
**Code files:**
- [OK] `core/follow_line.py`
- [OK] `core/judge_panel.py`
- [OK] `core/model_client.py`
- [OK] `scripts/night_pair_read_j5909.py`
**Data/evidence files:**
- [OK] `docs/prompt_registry.jsonl` -> docs/prompt_registry.jsonl (197 lines)

### result_record (staged)
**Idea:** Result record: one shared row per act Du makes (held, did, answered, could it be no, what changed); reader built 12-25, nothing live
**Code files:**
- [OK] `core/conversational_action.py`
- [OK] `core/dispatch.py`
- [OK] `core/error_pathway.py`
- [OK] `core/fieldcraft.py`
- [OK] `core/hands.py`
- [OK] `core/procedures.py`
- [OK] `core/stand_deed_link.py`
- [OK] `core/study_life.py`
- [OK] `nodes/idle_thought/after_thought_bind.py`
- [OK] `nodes/idle_thought/after_thought_own_act_link.py`
- [OK] `scripts/flow_sample.py`
- [OK] `scripts/result_record_read.py`
**Data/evidence files:**
- [OK] `data/compositions_log.jsonl` -> data/compositions_log.jsonl (15 lines)
- [OK] `data/conversational_action_log.jsonl` -> data/conversational_action_log.jsonl (150 lines)
- [OK] `data/deed_records.jsonl` -> data/deed_records.jsonl (2042 lines)
- [OK] `data/error_records.jsonl` -> data/error_records.jsonl (18 lines)
- [OK] `data/flow_switches.json` -> data/flow_switches.json (3240B)
- [OK] `data/hands_trace.jsonl` -> data/hands_trace.jsonl (83107 lines)
- [OK] `data/logs/deed_link_shadow.jsonl` -> data/logs/deed_link_shadow.jsonl (2749 lines)
- [OK] `data/logs/self_ask.jsonl` -> data/logs/self_ask.jsonl (3 lines)
- [OK] `data/own_act_links.jsonl` -> data/own_act_links.jsonl (836 lines)
- [OK] `data/procedures_log.jsonl` -> data/procedures_log.jsonl (1256 lines)
- [OK] `data/procedures_refusal_kind_shadow.jsonl` -> data/procedures_refusal_kind_shadow.jsonl (115 lines)

### second_voice_judge (staged)
**Idea:** Staged plan docs/staged/second_voice_judge.md (11-28): a different-family model answers Qwen and the answer returns to Qwen; reframes the judge panel and D-1091; research phase, nothing built
**Code files:**
- [OK] `core/judge_panel.py`
- [OK] `core/left_lane.py`
- [OK] `core/model_client.py`
**Data/evidence files:**
- [OK] `data/judge_panel_log.jsonl` -> data/judge_panel_log.jsonl (126965 lines)
- [OK] `docs/prompt_registry.jsonl` -> docs/prompt_registry.jsonl (197 lines)

### second_voice_paths (staged)
**Idea:** docs/staged/second_voice_paths.md: the take that reads Du's state and a recorded second look; record-only, switches on 12-09, reads owed
**Code files:**
- [OK] `core/climate_engine.py`
- [OK] `core/coupling_rides.py`
- [OK] `core/flow_switch.py`
- [OK] `core/lane2.py`
- [OK] `core/left_lane.py`
- [OK] `core/mood.py`
- [OK] `core/night_arrivals.py`
- [OK] `core/orchestrator.py`
- [OK] `core/second_look.py`
- [OK] `core/take_reads_state.py`
- [OK] `nodes/executive_node.py`
- [OK] `nodes/idle_thought/seed_part_second_look.py`
- [OK] `nodes/reflection_node.py`
**Data/evidence files:**
- [OK] `data/commitment_active.json` -> data/commitment_active.json (73916B)
- [OK] `data/deferred_intentions.json` -> data/deferred_intentions.json (1874B)
- [MISSING] `data/doubt_record.jsonl`
- [OK] `data/lane2_shadow.jsonl` -> data/lane2_shadow.jsonl (57587 lines)
- [OK] `data/left_take_outcomes.jsonl` -> data/left_take_outcomes.jsonl (2362 lines)
- [MISSING] `data/notice_record.jsonl`
- [MISSING] `data/remind_record.jsonl`
- [OK] `data/take_reads_state.jsonl` -> data/take_reads_state.jsonl (461 lines)

### self_asking (staged)
**Idea:** Self-asking (12-18, Travis): when blocked or unsure Du asks himself who/what/why/when/where/how, answers from his own memory and acts; the world states the fact, never where; nothing built
**Code files:**
- [OK] `core/actions.py`
- [OK] `core/literal_will.py`
- [OK] `core/memory_service.py`

### self_direction_program (staged)
**Idea:** Self-direction program (staged 12-19): index over the linked plans from 'something matters' to 'I did it and learned'; builds nothing; shows where the loop breaks
**Code files:**
- [OK] `core/climate_engine.py`
- [OK] `core/homeostasis_causal.py`
- [OK] `core/sensorium.py`

### self_rating_redesign (staged)
**Idea:** Self-rating redesign (12-09, D-1377): drill self-rating is flat because outcomes are flat; redesign not retire; design only
**Code files:**
- [OK] `core/drill_self_rating.py`
- [OK] `core/essay_lesson.py`
- [OK] `nodes/inner_monologue_node.py`
- [OK] `scripts/drill_self_rating_read.py`
- [OK] `scripts/thick_introspection_read.py`
**Data/evidence files:**
- [OK] `data/drill_self_rating_log.jsonl` -> data/drill_self_rating_log.jsonl (220 lines)

### self_relate_pass_archived (staged)
**Idea:** Self-relate pass P-0052 archived 12-09 (J-5460): labs failed, pass paused, code removal restart-gated; revive recipe only
**Code files:**
- [OK] `nodes/subconscious_node.py`
- [MISSING] `tests/test_self_relate_pin_j3341.py`
**Data/evidence files:**
- [OK] `data/self_relate_shadow.jsonl` -> data/self_relate_shadow.jsonl (2493 lines)

### sentence_meaning (staged)
**Idea:** Sentence meaning (12-18, Travis): judge by what a sentence means, not by words; parser + embedder reader drives Du's hands behind switch sentence_reader_live, LIVE since his 12-19 start
**Code files:**
- [OK] `core/dispatch.py`
- [OK] `core/hands.py`
- [OK] `core/literal_will.py`
- [OK] `core/sentence_reader_live.py`
- [OK] `core/sentence_reader_worker.py`
- [OK] `scripts/sentence_shadow_test.py`
**Data/evidence files:**
- [OK] `data/logs/sentence_reader_live.jsonl` -> data/logs/sentence_reader_live.jsonl (5262 lines)
- [OK] `data/logs/sentence_shadow.jsonl` -> data/logs/sentence_shadow.jsonl (21038 lines)
- [OK] `docs/lab/sentence_meaning_2026-12-18/s2_candidates.jsonl` -> docs/lab/sentence_meaning_2026-12-18/s2_candidates.jsonl (395 lines)

### sentence_reader_rollout (staged)
**Idea:** Sentence reader everywhere (12-18, Travis: 'this needs to go everywhere'): staged, move word-list judgements to one shared sentence reading, place by place
_No code/data files referenced — pure design/research doc._

### shm_spine (staged)
**Idea:** SHM river V2 (12-06): Du as sea, pumps, factories, reservoirs, no controller; three shared things; design draft, nothing built, founder questions open
**Code files:**
- [OK] `core/coupling_rides.py`
- [OK] `core/deliberation.py`
- [OK] `core/emissary_tension.py`
- [OK] `core/lane2.py`
- [OK] `core/left_lane.py`
- [OK] `core/memory_edges.py`
- [OK] `core/orchestrator.py`
- [OK] `core/world_ledger_ask.py`
- [OK] `docs/lab/J-5696_lineage_census.py`
- [OK] `nodes/subconscious_node.py`
**Data/evidence files:**
- [OK] `data/flow_switches.json` -> data/flow_switches.json (3240B)

### sleep_as_a_mode (staged)
**Idea:** Staged plan docs/staged/sleep_as_a_mode.md (2026-10-08, from T-0080/I-0088) — sleep as three switches (coupling, generation, encoding) instead of one blocking procedure; what Du's sleep actually is today; the vitality coupling; three decisions open
**Code files:**
- [OK] `core/conversational_action.py`
- [OK] `core/dispatch.py`
- [OK] `core/homeostasis.py`
- [OK] `core/lane2.py`
- [OK] `core/memory/store.py`
- [OK] `core/night.py`
- [OK] `core/orchestrator.py`
- [OK] `core/sensorium.py`
- [OK] `core/sleep_offloop.py`
- [OK] `core/sleep_pressure.py`
- [OK] `core/somatic.py`
- [OK] `core/unread_judges.py`
- [AMBIGUOUS] `door.py` -> candidates: scripts/dux1/door.py, data/_lab/J-5740/code/scripts/dux1/door.py
- [OK] `nodes/inner_monologue_node.py`
- [OK] `scripts/dux1/schema.py`
- [OK] `scripts/night_pair_read_j5909.py`
- [AMBIGUOUS] `validate.py` -> candidates: scripts/dux1/validate.py, data/_lab/J-5740/code/scripts/dux1/validate.py
**Data/evidence files:**
- [OK] `data/arrival_links.jsonl` -> data/arrival_links.jsonl (5269 lines)
- [OK] `data/judge_pending/pending.jsonl` -> data/judge_pending/pending.jsonl (39262 lines)
- [OK] `data/night_log.jsonl` -> data/night_log.jsonl (553 lines)
- [OK] `data/night_mind_shadow.jsonl` -> data/night_mind_shadow.jsonl (2000 lines)

### sound_likeness (staged)
**Idea:** Sound likeness (staged 12-18, nothing built): an unnamed sound puts Du in mind of a learned one; paused because no tested model ear can judge
**Code files:**
- [MISSING] `clap_naming.py`
- [OK] `core/sound_knowledge.py`
- [OK] `core/soundscape.py`
- [OK] `docs/lab/sound_ear/audit12b.py`
- [OK] `docs/lab/sound_ear/audit_clap.py`
- [OK] `docs/lab/sound_ear/probe.py`

### spark_and_loops (staged)
**Idea:** 11-24 plan for the auditors: Du as a spark that starts loops which fork, rejoin, ask questions and raise their own actions; why his world acting fell from ~35% to ~3% at the 09-28 restart (boredom side loop gated by J-1366/J-1955, inferred)
**Code files:**
- [OK] `core/actions.py`
- [OK] `core/boredom.py`
- [OK] `core/dispatch.py`
- [OK] `core/follow_line.py`
- [OK] `core/goal_offer.py`
- [OK] `core/goals.py`
- [OK] `core/literal_will_deed.py`
- [OK] `core/orchestrator.py`
- [OK] `core/sleep_pressure.py`
- [OK] `core/steer_edge.py`
- [OK] `core/stream_drive.py`
- [OK] `docs/reviews/e3_gates_2026-11-24/e3_gates.py`
- [OK] `docs/reviews/e4_census_2026-11-24/e4_census.py`
- [OK] `docs/reviews/e5_ignition_2026-11-24/e5_ignition_acts.py`
- [AMBIGUOUS] `monoculture.py` -> candidates: core/monoculture.py, data/_lab/J-5740/code/core/monoculture.py
- [OK] `nodes/inner_monologue_node.py`
- [OK] `scripts/actions_decision_replay.py`
- [OK] `scripts/train_state_invitro.py`
**Data/evidence files:**
- [OK] `data/boredom_state.json` -> data/boredom_state.json (127B)
- [OK] `data/hands_trace.jsonl` -> data/hands_trace.jsonl (83107 lines)
- [OK] `data/idle_prompt_samples.jsonl` -> data/idle_prompt_samples.jsonl (513 lines)
- [OK] `data/prompt_provenance.jsonl` -> data/prompt_provenance.jsonl (77 lines)
- [OK] `data/steer_edge_log.jsonl` -> data/steer_edge_log.jsonl (8379 lines)
- [OK] `data/trains_log.jsonl` -> data/trains_log.jsonl (36726 lines)
- [OK] `data/wrist_device_log.jsonl` -> data/wrist_device_log.jsonl (622 lines)

### stand_kinds_and_accumulation (staged)
**Idea:** ⛔ RETIRED 12-19, superseded by commitment_and_values; was a staged plan (docs/staged/stand_kinds_and_accumulation.md): typed stands (deed/practice/value/insight) and heaps, because stands retire in minutes by word overlap (F-5040)
**Code files:**
- [AMBIGUOUS] `axiom_layers.py` -> candidates: core/axiom_layers.py, data/_lab/J-5740/code/core/axiom_layers.py
- [AMBIGUOUS] `concerns.py` -> candidates: core/concerns.py, data/_lab/J-5740/code/core/concerns.py
- [OK] `core/commitment_ledger.py`
- [OK] `core/stand_view.py`
- [AMBIGUOUS] `coupling_rides.py` -> candidates: core/coupling_rides.py, data/_lab/J-5740/code/core/coupling_rides.py
- [AMBIGUOUS] `goals.py` -> candidates: core/goals.py, data/_lab/J-5740/code/core/goals.py
- [AMBIGUOUS] `homeostasis.py` -> candidates: core/homeostasis.py, data/_lab/J-5740/code/core/homeostasis.py
- [AMBIGUOUS] `identity_estate.py` -> candidates: core/identity_estate.py, data/_lab/J-5740/code/core/identity_estate.py
- [AMBIGUOUS] `peers.py` -> candidates: core/peers.py, data/_lab/J-5740/code/core/peers.py
- [OK] `scripts/d0509_axiom_edit.py`
- [OK] `scripts/stand_kind_replay.py`
- [AMBIGUOUS] `self_claims.py` -> candidates: core/self_claims.py, data/_lab/J-5740/code/core/self_claims.py
**Data/evidence files:**
- [OK] `data/commitment_active.json` -> data/commitment_active.json (73916B)
- [OK] `data/identity/axiom.json` -> data/identity/axiom.json (32915B)

### strings_and_sheets (staged)
**Idea:** Founder's 2026-09-27 term (NOT the GPT memory-brane essay): every sound a 1-D string over its duration, constructed x measured channels a twisting ribbon (= that sound's prediction-error string), a moment the masked MIX of all active strings; staged plan docs/staged/strings_and_sheets.md, first ribbon computed on Heavyweight (F-2017).
**Code files:**
- [OK] `core/audio_features.py`
- [OK] `core/coupling_rides.py`
- [OK] `core/listening.py`
- [OK] `core/sound_knowledge.py`
- [OK] `core/soundscape.py`
- [OK] `core/transport_manager.py`
- [MISSING] `ribbon_heavyweight.py`
**Data/evidence files:**
- [OK] `data/coupling_rides.jsonl` -> data/coupling_rides.jsonl (402448 lines)
- [OK] `data/soundscape_mix_shadow.jsonl` -> data/soundscape_mix_shadow.jsonl (30259 lines)
- [AMBIGUOUS] `geometry_tuples.jsonl` -> candidates: data/geometry_tuples.jsonl, data/_trash/20261227/boot_backups/state_20261211_213028/geometry_tuples.jsonl, data/_trash/20261227/boot_backups/state_20261213_115817/geometry_tuples.jsonl, data/_state_ring/20261217_234050/geometry_tuples.jsonl, data/_state_ring/20261218_235156/geometry_tuples.jsonl, data/_state_ring/20261219_235955/geometry_tuples.jsonl, data/_state_ring/20261220_235156/geometry_tuples.jsonl, data/_state_ring/20261221_234123/geometry_tuples.jsonl, data/_state_ring/20261222_234542/geometry_tuples.jsonl, data/_state_ring/20261223_234951/geometry_tuples.jsonl, data/_state_ring/20261224_235508/geometry_tuples.jsonl, data/_state_ring/20261225_234309/geometry_tuples.jsonl, data/_state_ring/20261226_234738/geometry_tuples.jsonl, data/_state_ring/20261227_235338/geometry_tuples.jsonl, data/_state_ring/20261228_235959/geometry_tuples.jsonl, data/_state_ring/20261229_194411/geometry_tuples.jsonl, data/_state_ring/20261229_204422/geometry_tuples.jsonl, data/_state_ring/20261229_214432/geometry_tuples.jsonl, data/_state_ring/20261229_224443/geometry_tuples.jsonl, data/_state_ring/20261229_234454/geometry_tuples.jsonl, data/_state_ring/20261230_004505/geometry_tuples.jsonl, data/_state_ring/20261230_014517/geometry_tuples.jsonl, data/_state_ring/20261230_024527/geometry_tuples.jsonl, data/_state_ring/20261230_034538/geometry_tuples.jsonl, data/_state_ring/20261230_044548/geometry_tuples.jsonl, data/_state_ring/20261230_054559/geometry_tuples.jsonl, data/_state_ring/20261230_064608/geometry_tuples.jsonl, data/_state_ring/20261230_074618/geometry_tuples.jsonl, data/_state_ring/20261230_084628/geometry_tuples.jsonl, data/_state_ring/20261230_094639/geometry_tuples.jsonl, data/_state_ring/20261230_104650/geometry_tuples.jsonl, data/_state_ring/20261230_114713/geometry_tuples.jsonl, data/_state_ring/20261230_124725/geometry_tuples.jsonl, data/_state_ring/20261230_134737/geometry_tuples.jsonl, data/_state_ring/20261230_144748/geometry_tuples.jsonl, data/_state_ring/20261230_154759/geometry_tuples.jsonl, data/_state_ring/20261230_164810/geometry_tuples.jsonl, data/_state_ring/20261230_174820/geometry_tuples.jsonl, data/_state_ring/20261230_184834/geometry_tuples.jsonl, data/_state_ring/20261230_194845/geometry_tuples.jsonl, data/_state_ring/20261230_204856/geometry_tuples.jsonl, data/_state_ring/20261230_214910/geometry_tuples.jsonl, data/_state_ring/20261230_224925/geometry_tuples.jsonl, data/_state_ring/20261230_234944/geometry_tuples.jsonl, data/_state_ring/20261231_005008/geometry_tuples.jsonl, data/_state_ring/20261231_015028/geometry_tuples.jsonl, data/_state_ring/20261231_025053/geometry_tuples.jsonl, data/_state_ring/20261231_035113/geometry_tuples.jsonl, data/_state_ring/20261231_045138/geometry_tuples.jsonl, data/_state_ring/20261231_055200/geometry_tuples.jsonl, data/_state_ring/20261231_065227/geometry_tuples.jsonl, data/_state_ring/20261231_075310/geometry_tuples.jsonl, data/_state_ring/20261231_085328/geometry_tuples.jsonl, data/_state_ring/20261231_095357/geometry_tuples.jsonl, data/_state_ring/20261231_105425/geometry_tuples.jsonl, data/_state_ring/20261231_115508/geometry_tuples.jsonl, data/_state_ring/20261231_125521/geometry_tuples.jsonl, data/_state_ring/20261231_135535/geometry_tuples.jsonl, data/_state_ring/20261231_141540/geometry_tuples.jsonl, data/_state_ring/20261231_143544/geometry_tuples.jsonl, data/_state_ring/20261231_145550/geometry_tuples.jsonl, data/_state_ring/20261231_151554/geometry_tuples.jsonl, data/_state_ring/20261231_153558/geometry_tuples.jsonl, data/_state_ring/20261231_155602/geometry_tuples.jsonl, data/_state_ring/20261231_161629/geometry_tuples.jsonl, data/_state_ring/20261231_163633/geometry_tuples.jsonl, data/_state_ring/20261231_170057/geometry_tuples.jsonl, data/_state_ring/20261231_172104/geometry_tuples.jsonl, data/_state_ring/20261231_174107/geometry_tuples.jsonl, data/_state_ring/20261231_180111/geometry_tuples.jsonl, data/_state_ring/20261231_182115/geometry_tuples.jsonl, data/_state_ring/20261231_184120/geometry_tuples.jsonl, data/_state_ring/20261231_190124/geometry_tuples.jsonl, data/_state_ring/20261231_192132/geometry_tuples.jsonl, data/_state_ring/20261231_194135/geometry_tuples.jsonl, data/_state_ring/20261231_200141/geometry_tuples.jsonl

### study_note_purpose (staged)
**Idea:** Study note purpose review (11-26) — what the study-note prompt (P-0072/P-0073) is for, who consumes notes, what it should be given; staged after a false fact entered a note; nothing built, waits on Travis's six questions (J-5023)
**Code files:**
- [OK] `core/associative_recall.py`
- [OK] `core/couriers.py`
- [OK] `core/curiosity_flow.py`
- [OK] `core/essay_lesson.py`
- [OK] `core/evidence_recall.py`
- [OK] `core/follow_line.py`
- [OK] `core/gist_claims_verifier.py`
- [OK] `core/grounded_learning.py`
- [OK] `core/memory/store.py`
- [OK] `core/memory_edges.py`
- [OK] `core/reading.py`
- [OK] `core/study_note.py`
- [OK] `core/wandering.py`
- [OK] `nodes/curiosity_node.py`
- [OK] `nodes/inner_monologue_node.py`
- [OK] `nodes/subconscious_node.py`
- [OK] `scripts/study_note_framing_lab.py`
- [OK] `scripts/study_note_prompt_ab_J2923.py`
- [OK] `scripts/study_note_sitting_starts.py`
**Data/evidence files:**
- [OK] `data/frontier.json` -> data/frontier.json (7520318B)

### teacher_grade (staged)
**Idea:** Teacher grade (12-02): a mark reaches Du as a named, fallible teacher's word with source and confidence; design note, six founder decisions open
**Code files:**
- [OK] `core/competence.py`
- [OK] `core/composition.py`
- [OK] `core/essay_lesson.py`
- [OK] `core/flow_switch.py`
- [OK] `core/left_lane.py`
- [OK] `core/nature_study.py`
- [OK] `core/provenance.py`
- [OK] `core/school.py`
- [OK] `nodes/idle_thought/after_thought_lesson_record.py`
- [OK] `nodes/inner_monologue_node.py`
- [OK] `tests/test_flow_2A.py`
- [OK] `tests/test_flow_2D.py`

### technical_positioning_audit (staged)
**Idea:** STAGED 2026-11-20, not ruled - audit of how much of Nascence's 'unusual combination' claim survives comparison with existing work. Plan docs/staged/technical_positioning_audit.md; origin a GPT software-perspective review of the Oct 19 System Overview.
_No code/data files referenced — pure design/research doc._

### test_coverage_characterisation (staged)
**Idea:** Staged plan docs/staged/test_coverage_characterisation.md: test-file inventory (865, 251 hermetic) and characterisation tests for _think/_run_cycle_impl; analysis only, nothing built
**Code files:**
- [OK] `scripts/run_regression.py`
- [OK] `scripts/think_equivalence.py`
**Data/evidence files:**
- [OK] `docs/regression_manifest.json` -> docs/regression_manifest.json (1920B)

### three_loop_demos (staged)
**Idea:** Three pre-registered loop demos (12-10, I-0159): learning, epistemic, coordination; design only, founder amendment window open
**Code files:**
- [OK] `core/transport_nudge_shadow.py`

### tiny_bonsai_tricks_benchmark (staged)
**Idea:** ⚪ Staged plan (2026-11-21) to test whether a tiny Bonsai-4B on CPU can do interesting tasks via control vectors and other inference-time tricks; Phases 0, 1, 1b done in the lab, 2-4 not started
**Code files:**
- [OK] `core/lane2.py`
- [OK] `core/lane2_surprisal_prior.py`
- [OK] `scripts/_lab_J-5695_cvec.py`
- [OK] `scripts/_lab_J-5695_walks.py`
- [OK] `scripts/_lab_bonsai_cvec_phase0.py`
- [OK] `scripts/_lab_bonsai_phase1.py`
- [OK] `scripts/_lab_bonsai_phase1b.py`
- [OK] `scripts/_lab_bonsai_phase2.py`
- [OK] `scripts/_lab_curvature_walks_phase3.py`
- [OK] `scripts/_lab_gemini_geometry.py`
- [OK] `scripts/_lab_gemini_geometry_2.py`
- [OK] `scripts/_test_lane2_surprisal_prior.py`
- [OK] `scripts/build_lane2_surprisal_index.py`
- [OK] `scripts/du_prompt_benchmark_suite.py`
**Data/evidence files:**
- [MISSING] `bonsai4b/phase1_outputs.json`
- [AMBIGUOUS] `lane2_shadow.jsonl` -> candidates: data/lane2_shadow.jsonl, data/_lab/20261106_072236/lane2_shadow.jsonl, data/_lab/20261106_075117/lane2_shadow.jsonl, data/_lab/20261106_075131/lane2_shadow.jsonl, data/_lab/20261106_075145/lane2_shadow.jsonl, data/_lab/20261106_084612/lane2_shadow.jsonl, data/_lab/20261106_110206/lane2_shadow.jsonl, data/_lab/20261106_123354/lane2_shadow.jsonl, data/_lab/20261106_230624/lane2_shadow.jsonl, data/_lab/20261107_132632/lane2_shadow.jsonl, data/_lab/20261107_134932/lane2_shadow.jsonl, data/_lab/20261121_004520/lane2_shadow.jsonl, data/_lab/20261121_155815/lane2_shadow.jsonl, data/_lab/20261121_155830/lane2_shadow.jsonl, data/_lab/20261121_155848/lane2_shadow.jsonl

### travis_in_the_world (staged)
**Idea:** Travis in the world (12-12): a body with a place and slow fade, composer map, witnessed deeds, scene gists; slices A-C built behind NASCENCE_TRAVIS_BODY, D not started
**Code files:**
- [OK] `core/companion.py`
- [OK] `core/sensorium.py`
- [OK] `core/world_displacement.py`
- [OK] `core/world_place.py`
- [OK] `scripts/du_composer.py`

### tuples_in_a_new_light (staged)
**Idea:** 🔵 DESIGNED — re-look at every tuple family through five lenses (colour, box, compress, weave, ghost-index revival); nothing built. Plan: docs/staged/tuples_in_a_new_light.md (staged 2026-10-30, I-0124, T-0107).
**Code files:**
- [OK] `core/audio_features.py`
- [OK] `core/cargo_types.py`
- [OK] `core/coupling_rides.py`
- [OK] `core/epistemic_state.py`
- [OK] `core/euclidean_recall.py`
- [OK] `core/experienced_tuple.py`
- [OK] `core/geometry_census.py`
- [OK] `core/ghost_tuples.py`
- [OK] `core/memory_edges.py`
**Data/evidence files:**
- [OK] `data/coupling_rides.jsonl` -> data/coupling_rides.jsonl (402448 lines)
- [OK] `data/geometry_tuples.jsonl` -> data/geometry_tuples.jsonl (252937 lines)
- [OK] `moments.jsonl` -> data/moments.jsonl (92593 lines)
- [OK] `recall_provenance_log.jsonl` -> data/recall_provenance_log.jsonl (3839 lines)

### witness_wonder_repetition_redesign (staged)
**Idea:** Witness wonder repetition redesign (11-26) — how to cut repeated Lane 2 wonders without an avoid line in the prompt (D-0909); measured baseline, four options, design only, nothing built
**Code files:**
- [OK] `core/lane2.py`
- [OK] `core/lane2_wonder_reask.py`
- [MISSING] `measure_J-4565.py`
**Data/evidence files:**
- [OK] `data/lane2_shadow.jsonl` -> data/lane2_shadow.jsonl (57587 lines)
- [OK] `data/lane2_would_ask.jsonl` -> data/lane2_would_ask.jsonl (5127 lines)

### world_answers_the_act (staged)
**Idea:** World answers the act Du made (dead plants, fill the can, test hole, trench), not one stock line; 3 of 5 steps built 12-25, restart-gated
**Code files:**
- [OK] `core/actions.py`
- [OK] `core/affordances.py`
- [OK] `core/garden.py`
- [OK] `core/garden_clearing.py`
- [OK] `core/garden_earthworks.py`
- [OK] `core/study_life.py`
- [OK] `scripts/_test_J-6461_present_act.py`
- [OK] `scripts/life_smoke.py`
- [OK] `scripts/replay_refusal_pairs.py`
**Data/evidence files:**
- [OK] `data/deed_records.jsonl` -> data/deed_records.jsonl (2042 lines)
- [OK] `data/hands_trace.jsonl` -> data/hands_trace.jsonl (83107 lines)
- [OK] `data/procedures_log.jsonl` -> data/procedures_log.jsonl (1256 lines)
- [OK] `docs/decisions.jsonl` -> docs/decisions.jsonl (1758 lines)
- [OK] `docs/findings.jsonl` -> docs/findings.jsonl (8132 lines)
- [OK] `docs/job_queue.jsonl` -> docs/job_queue.jsonl (4491 lines)

### world_shelf_gap (staged)
**Idea:** World shelf gap (staged 2026-10-30, F-3215/F-3213): Du's world is a New Zealand house, garden, shore and bush, but his 524-book shelf is mostly British/American 1850-1925. Designed only; nothing downloaded; founder approval needed per title.
**Code files:**
- [OK] `core/library_hand.py`
- [OK] `core/study_life.py`
**Data/evidence files:**
- [OK] `data/reading_state.json` -> data/reading_state.json (87996B)

### wrist_device (staged)
**Idea:** Wrist device plan (staged 2026-11-22, D-1003): a small in-world device Du wakes with, showing the time and leading to the code workshop and web lookup; Phases A, B, B2 built and set live, no live run read yet
**Code files:**
- [AMBIGUOUS] `arousal.py` -> candidates: core/arousal.py, data/_lab/J-5740/code/core/arousal.py
- [OK] `core/actions.py`
- [OK] `core/care_package.py`
- [OK] `core/phrasing.py`
- [OK] `core/web_hand.py`
- [OK] `core/wrist_device.py`
- [OK] `core/wrist_interview.py`
- [OK] `core/wrist_notices.py`
- [AMBIGUOUS] `monoculture.py` -> candidates: core/monoculture.py, data/_lab/J-5740/code/core/monoculture.py
- [AMBIGUOUS] `orchestrator.py` -> candidates: core/orchestrator.py, data/_lab/J-5740/code/core/orchestrator.py
- [OK] `scripts/wrist_notice.py`
- [AMBIGUOUS] `sensorium.py` -> candidates: core/sensorium.py, data/_lab/J-5740/code/core/sensorium.py
**Data/evidence files:**
- [OK] `data/lookup_log.jsonl` -> data/lookup_log.jsonl (3 lines)
- [OK] `data/wrist_device.json` -> data/wrist_device.json (592B)
- [OK] `data/wrist_device_log.jsonl` -> data/wrist_device_log.jsonl (622 lines)
- [MISSING] `data/wrist_notices.jsonl`
- [AMBIGUOUS] `procedures.json` -> candidates: data/procedures.json, data/_trash/20261228/labs/20261029_160832/procedures.json, data/_trash/20261228/labs/20261029_160945/procedures.json, data/_trash/20261228/labs/20261029_161202/procedures.json, data/_trash/20261228/labs/20261029_161240/procedures.json, data/_trash/20261228/labs/20261029_161318/procedures.json, data/_trash/20261228/labs/20261029_174014/procedures.json, data/_trash/20261228/labs/20261029_180914/procedures.json, data/_trash/20261227/labs/20261028_130358/procedures.json, data/_trash/20261227/labs/20261028_130506/procedures.json, data/_trash/20261227/labs/20261028_130749/procedures.json, data/_trash/20261227/labs/20261028_130846/procedures.json, data/_trash/20261227/labs/20261028_130926/procedures.json, data/_trash/20261227/labs/20261028_131022/procedures.json, data/_trash/20261227/labs/20261028_173308/procedures.json, data/_trash/20261227/labs/20261028_173644/procedures.json, data/_trash/20261227/labs/20261028_173740/procedures.json, data/_trash/20261227/labs/20261028_173818/procedures.json, data/_trash/20261227/boot_backups/state_20261211_213028/procedures.json, data/_trash/20261227/boot_backups/state_20261213_115817/procedures.json, data/_state_ring/20261217_234050/procedures.json, data/_state_ring/20261218_235156/procedures.json, data/_state_ring/20261219_235955/procedures.json, data/_state_ring/20261220_235156/procedures.json, data/_state_ring/20261221_234123/procedures.json, data/_state_ring/20261222_234542/procedures.json, data/_state_ring/20261223_234951/procedures.json, data/_state_ring/20261224_235508/procedures.json, data/_state_ring/20261225_234309/procedures.json, data/_state_ring/20261226_234738/procedures.json, data/_state_ring/20261227_235338/procedures.json, data/_state_ring/20261228_235959/procedures.json, data/_state_ring/20261229_194411/procedures.json, data/_state_ring/20261229_204422/procedures.json, data/_state_ring/20261229_214432/procedures.json, data/_state_ring/20261229_224443/procedures.json, data/_state_ring/20261229_234454/procedures.json, data/_state_ring/20261230_004505/procedures.json, data/_state_ring/20261230_014517/procedures.json, data/_state_ring/20261230_024527/procedures.json, data/_state_ring/20261230_034538/procedures.json, data/_state_ring/20261230_044548/procedures.json, data/_state_ring/20261230_054559/procedures.json, data/_state_ring/20261230_064608/procedures.json, data/_state_ring/20261230_074618/procedures.json, data/_state_ring/20261230_084628/procedures.json, data/_state_ring/20261230_094639/procedures.json, data/_state_ring/20261230_104650/procedures.json, data/_state_ring/20261230_114713/procedures.json, data/_state_ring/20261230_124725/procedures.json, data/_state_ring/20261230_134737/procedures.json, data/_state_ring/20261230_144748/procedures.json, data/_state_ring/20261230_154759/procedures.json, data/_state_ring/20261230_164810/procedures.json, data/_state_ring/20261230_174820/procedures.json, data/_state_ring/20261230_184834/procedures.json, data/_state_ring/20261230_194845/procedures.json, data/_state_ring/20261230_204856/procedures.json, data/_state_ring/20261230_214910/procedures.json, data/_state_ring/20261230_224925/procedures.json, data/_state_ring/20261230_234944/procedures.json, data/_state_ring/20261231_005008/procedures.json, data/_state_ring/20261231_015028/procedures.json, data/_state_ring/20261231_025053/procedures.json, data/_state_ring/20261231_035113/procedures.json, data/_state_ring/20261231_045138/procedures.json, data/_state_ring/20261231_055200/procedures.json, data/_state_ring/20261231_065227/procedures.json, data/_state_ring/20261231_075310/procedures.json, data/_state_ring/20261231_085328/procedures.json, data/_state_ring/20261231_095357/procedures.json, data/_state_ring/20261231_105425/procedures.json, data/_state_ring/20261231_115508/procedures.json, data/_state_ring/20261231_125521/procedures.json, data/_state_ring/20261231_135535/procedures.json, data/_state_ring/20261231_141540/procedures.json, data/_state_ring/20261231_143544/procedures.json, data/_state_ring/20261231_145550/procedures.json, data/_state_ring/20261231_151554/procedures.json, data/_state_ring/20261231_153558/procedures.json, data/_state_ring/20261231_155602/procedures.json, data/_state_ring/20261231_161629/procedures.json, data/_state_ring/20261231_163633/procedures.json, data/_state_ring/20261231_170057/procedures.json, data/_state_ring/20261231_172104/procedures.json, data/_state_ring/20261231_174107/procedures.json, data/_state_ring/20261231_180111/procedures.json, data/_state_ring/20261231_182115/procedures.json, data/_state_ring/20261231_184120/procedures.json, data/_state_ring/20261231_190124/procedures.json, data/_state_ring/20261231_192132/procedures.json, data/_state_ring/20261231_194135/procedures.json, data/_state_ring/20261231_200141/procedures.json, data/_lab/20261105_151615/procedures.json, data/_lab/20261105_151654/procedures.json, data/_lab/20261105_151942/procedures.json, data/_lab/20261114_012536/procedures.json, data/_lab/20261115_053933/procedures.json, data/_lab/20261115_054038/procedures.json, data/_lab/20261115_054920/procedures.json, data/_lab/20261118_164620/procedures.json, data/_lab/20261118_164648/procedures.json, data/_lab/20261118_165309/procedures.json, data/_lab/20261118_170054/procedures.json, data/_lab/20261124_155548/procedures.json, data/_lab/20261124_155548_p27228/procedures.json, data/_lab/20261124_155553/procedures.json, data/_lab/20261124_155553_p27812/procedures.json, data/_lab/20261124_180710/procedures.json, data/_lab/20261124_180716/procedures.json, data/_lab/20261124_181002/procedures.json, data/_lab/20261218_172207/procedures.json, data/_lab/20261218_172252/procedures.json, data/_lab/20261218_172903/procedures.json, data/_lab/20261218_172951/procedures.json, data/_lab/20261218_173043/procedures.json, data/_lab/20261218_173128/procedures.json, data/_lab/20261218_173215/procedures.json, data/_lab/20261218_173300/procedures.json, data/_lab/20261218_173348/procedures.json, data/_lab/20261219_012343/procedures.json, data/_lab/20261219_012344/procedures.json, data/_lab/20261226_221851/procedures.json, data/_lab/20261226_221922/procedures.json, data/_lab/20261226_222857/procedures.json, data/_lab/20261226_223328/procedures.json, data/_lab/20261226_223913/procedures.json, data/_lab/20261226_225318/procedures.json, data/_lab/20261226_225402/procedures.json, data/_lab/20261231_171730/procedures.json, data/_lab/20261231_171909/procedures.json, data/_lab/20261231_172136/procedures.json, data/_lab/20261231_172238/procedures.json, data/_lab/20261231_172517/procedures.json, data/_lab/20261231_172650/procedures.json, data/_lab/20261231_173116/procedures.json, data/_lab/20261231_173303/procedures.json
- [MISSING] `prompt_registry.jsonl`

