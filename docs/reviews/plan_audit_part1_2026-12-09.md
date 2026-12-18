# Plan audit, part 1 of 3, 2026-12-09

Scope: 43 plans, alphabetical slugs 0 to 42 of 127 (`docs/plans` + `docs/staged`, `DEFERRED_PLANS` to `emotion_rethink`). Read-only; nothing closed, moved or flipped. Du stopped.
Sources: plan-state blocks, `docs/job_queue.jsonl` open rows with `job_gate.gate_status` (have/need, unit), `docs/decisions.jsonl` (only 2 decisions are open in the whole ledger: D-1371 with no plan, D-1400), `data/flow_switches.json` (all 67 keys True = set for next restart), `data/life_flags.json`, `Nascence_Control_Panel.ps1` env lines, code constants, `docs/findings.jsonl`.
Gate units: "live-hr" = Du heartbeat hours (65 s rows); "rows" = undeclared row counts. Evidence gates only move while Du runs.
Proof column: `jq J-N` = `python C:/Users/USER/.claude/skills/job-queue/job_queue.py show J-N`; `est X` = `python C:/Users/USER/.claude/skills/estate/estate.py get X`; `grep` lines name the file checked.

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

## Counts by state (43 plans)

| State | n |
|---|---|
| finished | 1 |
| waiting on evidence | 15 |
| switched off, awaiting flip | 6 |
| waiting on founder | 9 |
| still to build or test | 4 |
| parked | 5 |
| stale-wrong / orphaned | 3 |

## Corrections to plan_standing_2026-12-09

- Standing is right on 24 of 43, partly right on 4, wrong on 12, and omitted 3 plans (it counts 121 plans; the folders hold 127).
- Missing: `challenge_comes_back`, `design2_objection_test`, `dux1_live_essay_box`.
- Wrong: `affect_drives` (live, not off), `affect_drives_item_d` (read done, F-6749), `affect_drives_item_e` (D-1342 ruled; it waits on a flag flip, not the founder), `affect_drives_item_g` (a lab test, not evidence), `cat_dux1_subject`, `cat_observations`, `cat_overhaul` (`cat_tom_visit_shape` already True), `curiosity_goals_dreams` (D-1400 open), `curiosity_ignition_question` (live, labels owed), `dream_overhaul` (D-1335 ruled), `du_prompt_model_benchmark`, `du_recall_lens_upgrades`.
- Partly: `ambiguity_window` (flag is already True in source), `closure_law`, `closure_producer`, `condensed_thought` (switch is set).
- Stale plan prose: `continuous_stream` still calls D-1324 open (ruled); `dream_overhaul` still calls D-1335 open (ruled).
- Stale open jobs: J-5290 (flag already True), J-5788 (`essay_sections` already True).
- Gates met and not yet read: J-2341 (245.7/168), J-4001 (8918/400), J-4996 (86/48).
- Seven jobs were closed at 12-08 19:47 with no done_note (J-2574, J-5140, J-5248, J-5283, J-5457, J-5554, J-5651); two (J-5283, J-5457) left their plans with nothing watching.

## Plans with no owner

Open job, gate and open decision all absent, and not closed or parked:
`affect_drives_item_d_satisfaction_normalisation`, `ambiguity_window`, `cat_dux1_subject`, `cat_hole`, `cat_observations`, `du_prompt_model_benchmark`, `du_recall_lens_upgrades`, `dux1_live_essay_box`.
Partly ownerless: the `emotion_rethink` flip, the `closure_producer` switch `closing_words_recall`, and the `drawing_hand` launcher line.
Parked or finished with no job by design: `DEFERRED_PLANS`, `dux1_edge_writer`, `dux1_entities_beyond_cat`, `dux1_stream_harvest`, `conversational_redirect`.
