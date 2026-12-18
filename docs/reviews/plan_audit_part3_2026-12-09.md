# Plan audit part 3 of 3, 2026-12-09

Plans 86-127 of 127 (alphabetical, `docs/plans` + `docs/staged`; perceptual_identity to wrist_device), 42 plans. Read-only: nothing closed, no model calls, Du stopped.
Sources: plan-state blocks, `docs/job_queue.jsonl` read through `job_gate.gate_status` (the queue's own have/need/unit), `data/flow_switches.json` (67 names, all true; a name absent = off), launcher env lines in `Nascence_Control_Panel.ps1`, code constants. Live-hour gates count 65 s heartbeats (361.6 h is the all-boots total; per-gate `have` already applies its own boot/since rule). "undeclared" = the gate counts rows with no unit declared. Standing = `docs/reviews/plan_standing_2026-12-09.md`.
Proof column: `JQ plan X` = `python C:/Users/USER/.claude/skills/job-queue/job_queue.py list --plan X`; `PS X` = `plan_state.py show X`; `SW` = `python -c "import json;print(json.load(open('data/flow_switches.json')))"`.

| Plan | True state | Standing right? | Waiting for (number) | Proof |
|---|---|---|---|---|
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

## Counts by true state (42)
- Waiting on evidence: 18 (perceptual_identity, pre_speech_pipeline_latency, prompt_registry, pursuits, second_voice_paths, social_world_school, sound_world_expansion, spatial_perception, stand_kinds_and_accumulation, strings_and_sheets, t4_watershed, the_consciousness_program, tiny_bonsai_tricks_benchmark, transport_manager, web_hand, within_cycle_reentry, wood_upgrade, world_shelf_gap)
- Still to build/test: 8 (prompt_seat_routing, prompt_writer_llm, reasoning_battery, second_voice_judge, self_interrogation, shm_spine, sleep_as_a_mode, study_note_purpose)
- Waiting on founder: 6 (prompt_manager, question_cargo, ramses_second_tier, real_hearing, self_rating_redesign, technical_positioning_audit)
- Switched off / awaiting flip or restart: 5 (t5_procedural, teacher_grade, train_split_merge, witness_wonder_repetition_redesign, wrist_device)
- Parked: 4 (prompt_program, spark_and_loops, test_coverage_characterisation, tuples_in_a_new_light)
- Finished: 1 (sleep_dream_redesign)
- Stale-wrong: 0 as a state; the staleness is in the prose and ledger rows listed below.

## Corrections to plan_standing_2026-12-09
1. sleep_dream_redesign: listed "still to build"; it is finished (stage live, no job, no gate). Closable.
2. test_coverage_characterisation: listed "finished and closable"; steps 4-5 not started and unowned, stage partial. Not closable without a ruling or jobs.
3. question_cargo: listed "switched off"; nothing is off (FOLLOW_LINE live, closure writes live). Only J-5132 (founder answers) is open.
4. second_voice_paths: listed "switched off"; both switches are true. Waiting on read rows.
5. transport_manager: listed "switched off"; reflection_freight_record is true. Waiting on 0/150 rows.
6. stand_kinds_and_accumulation: listed "switched off"; the flips follow the J-5706 read (7.6/48 h).
7. spatial_perception: sketch flag is already True and committed; J-5308 is a stale open job. Real founder item is J-5709 (tide).
8. wrist_device: launcher already sets NASCENCE_WRIST_MISHEARD; J-5555 (hands_friction) is stale.
9. teacher_grade: the switch is true in flow_switches.json; the remaining step is a restart plus reads, with no job.
10. t5_procedural: listed "still to build"; first step is a flip (J-5701), launcher line missing.
11. sleep_as_a_mode: listed "switched off"; the gate is a lab test (J-5758), not a flip.
12. self_rating_redesign: missing from the standing list (a 122nd plan); its job J-5819 has an empty plan field.
13. Stale `next` lines naming finished jobs: question_cargo (J-5595), shm_spine (J-5751, J-5744, J-5651), the_consciousness_program (J-5248).

## Plans with no owner (no open job under the slug, no gate, no open decision)
- prompt_seat_routing: P2 not queued.
- real_hearing: waits for a founder go that has no decision or job.
- teacher_grade: needs restart then reads; no job holds them.
- wrist_device: Phases C and D unbuilt; open wrist jobs sit under hands_friction.
- test_coverage_characterisation: steps 4-5 unowned.
- self_rating_redesign: job exists but is not linked to the plan.
- sleep_dream_redesign: no owner because it is done (closable).
- spark_and_loops, tuples_in_a_new_light, prompt_program: parked by ruling; have named reopen conditions or another plan's jobs, not orphans.
