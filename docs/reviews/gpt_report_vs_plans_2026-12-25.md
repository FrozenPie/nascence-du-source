# The outside review's shortcomings against current plans (2026-12-25)

Read-only check: estate cards, ledgers, code and the launcher. No model calls, nothing run or switched. "On" means read
in code or launcher today, not proven in the running process. "Judgement" marks my own reading. "None found" means card
search, plan-body grep and ledger grep found nothing; a differently worded plan could still exist.

Gap key: **NONE** = nothing covers it. **STALLED** = covered but stalled. **MOVING** = covered and moving.
**RULED** = deliberately decided against, in whole or part.

Plan names are files in `docs/plans/` or `docs/staged/` unless a folder is given.

## A. Return path (results of acts coming back)

| Shortcoming | Plan / job | In code, on? | Blocked by | Gap |
|---|---|---|---|---|
| A1  Deed outcome does not change needs, goals or beliefs | self_direction_program §4.3; affect_drives (item D owns the gap, not writing outcomes); knowledge. No plan owns the general write-back (collaboration.md §6.1) | Pieces only: error_pathway live; `core/stand_deed_link.py` shadow on (D-1536) | No shared result record; no plan owns it | **NONE** (general); STALLED (stands) |
| A2  Needs not read where goals are born | self_direction_program, core_affect_and_appraisal; F-7600 | Not read. Live offer is a random draw (F-7600) | Core-affect founder calls unruled. D-0764 keeps need pull out of selection until revisit; its readers now exist (J-6409) | **RULED** (D-0764), revisit readable |
| A3  Satisfaction not steering | affect_drives item D; affect_drives_item_d_satisfaction_normalisation; J-5283 | `core/satisfaction.py`; `NASCENCE_SATISFACTION_NORM_SHADOW=1` | Not waiting on rows (corrected 12-25, J-6500): 1,192 of 672 rows held, J-5283 and J-6029 done, gates a, b, c all read (F-6983, F-7029, D-1517). Waits on an unopened design question: whether to design a drive_note or ignition term at all | **STALLED** |
| A4  Action-outcome learning (expect, compare, change) | motor_system (M0 record-only rows), maker_hands | None general. `core/procedures.py` counts successes, but practical success is a dice roll | motor_system Phase R not done | **STALLED** |
| A5  Same-turn grounding of spoken deeds | conversational_action_bridge (J-6152); own_act_grounding (J-5425) | Bridge live. J-2057 is marked done but Phase 2 was **not built** (F-5966: no data to design against). `own_act_link` true in `data/flow_switches.json` although the plan card still says flip pending | Too few real dispatched replies | **STALLED** |
| A6  Refusals not carried across hours | self_asking; J-6317; noticing_and_doing | Refusal reaches the next thought, then is gone in minutes (F-7431). `self_ask_record` on (record only) | self_asking unbuilt beyond the record | **STALLED** |

## B. Choice and control

| Shortcoming | Plan / job | In code, on? | Blocked by | Gap |
|---|---|---|---|---|
| B1  No unified idle attention allocator | `docs/shelf/idle_executive_plan.md` | `core/idle_allocator.py` shadow only, fed three inputs, no real choice (F-5439) | Plan deferred; re-entry trigger unmet | **STALLED** (parked) |
| B2  Transport / salience dispatcher shadow | transport_manager; D-0064 | `TRANSPORT_LIVE=False`, `NUDGE_LIVE=False`; winner is discarded (F-6397) | Usage test failed (F-7557); ablation not built (D-1597) | **STALLED** / RULED "not now" (D-1597) |
| B3  Attention-schema control off | the_consciousness_program | `AST_CONTROL=False` (`core/attention_schema_loop.py:98`) | Schema must first predict; task-mode cycles get no schema at all (F-6998) | **STALLED** |
| B4  Idle thought gets no AttentionVector | none found | Confirmed: no `attention_vector` use in `nodes/inner_monologue_node.py` | Nobody owns it | **NONE** |
| B5  Option generation (imagining possible acts) | spark_and_loops research topic only; motor_system nearby | none found | No design | **NONE** (judgement: a research line is not a plan) |
| B6  Inhibition is many separate brakes | commitment_and_values (idea), spark_and_loops Q14 | Many independent gates and cooldowns | No plan unifies them | **NONE** (unifying); not shown to be a fault (judgement) |
| B7  Goal selection policy unproven | layered_goals | Offers live; softmax arm retired (F-7545) | Acting mostly counted lapses; no working instrument | **STALLED** |
| B8  Lost ignitions | ignition_promotion_build; J-6434 | `PROMOTION_LIVE = True` (`core/ignition_promotion.py:53`, D-1619); plan card still says False. Collisions were 1 of 207 rows (F-5191, after F-3414), under the 10% bar for a fix | Live window unread | **MOVING** |
| B9  No shared policy for work that cannot run now | none found (idle allocator is the nearest) | Each module has its own retry or cooldown | No owner | **NONE** |

## C. Knowing and being wrong

| Shortcoming | Plan / job | In code, on? | Blocked by | Gap |
|---|---|---|---|---|
| C1  Provenance recorded, not read by recall or belief | provenance_labels; knowledge; executive_world_grounding | Labels built, not yet run live. Recall ranking reads no source label (grep of `core/associative_recall.py`; only an edge-origin filter). PERCEIVE-over-RECALL rule live (D-0068; read inconclusive, F-5080) | Restart; untested whether a label changes what he says | **STALLED** |
| C2  No independent-evidence counting | knowledge (rule for how independent support is) | Lab only; most support is lineage, not independent (knowledge §1) | K4 waits on live write door and founder go | **STALLED** |
| C3  Summaries lose how-known | journal_consolidation_pyramid (faithfulness only); knowledge | Faithfulness shadow; no how-known carry found | No plan says a summary must keep source and confidence | **NONE** (judgement) |
| C4  No conflict management (two explanations, find evidence, revise) | knowledge; object_epistemic_loop; spec in collaboration.md §3.3 | Hypothesis read-back off; observed outcomes empty | Reach-limited (F-5358); no conflict test built | **STALLED**; "find discriminating evidence" is **NONE** |
| C5  No general factual / logic check | epistemics_phase_c; judge charter J-5382 (done) | Contradiction path built; accuracy gate unmet | Founder line: judges never feed world truth into his thought; D-0434 (no readout) | **RULED** as a judge that tells him; checking through consequence is STALLED |
| C6  World prediction shadow | the_consciousness_program | `core/world_model.py`, shadow only, delivers nothing | Has not beaten "nothing changes" convincingly (per the review; not re-checked) | **STALLED** |
| C7  Object knowledge and recognition weak | object_permanence, perceptual_identity, object_epistemic_loop, real_sight, item_recall | Belief ledger shadow on; matcher shadow; screen sight live; item recall on | Row gates (J-5331: 37 of 100; J-4398) | **MOVING** slowly |
| C8  Concepts not shared across representations | jsondu (DuX1), perceptual_identity | Designed; no live write door (J-5946 held) | Benchmark S2 first | **STALLED** |
| C9  Typed memory edges used in few paths | memory_multiway_linking; I-0195 | `co_recalled_developing` and relational trail live | Usage rows gate (J-2369); typing relations is only an idea | **MOVING** / relation types NONE |
| C10  Memory service slots unused | memory_as_a_service; F-6489, F-7153 | Five loops call it, mainly "what"; composite slots built. A two-slot composite cue was worse (F-7153) | Evidence went against widening | **RULED** (D-0292: nothing unasked); wider slots not supported by F-7153 |

## D. Self and others

| Shortcoming | Plan / job | In code, on? | Blocked by | Gap |
|---|---|---|---|---|
| D1  Capability beliefs vs measured accuracy | D-1574; du_capability_assessment test 3 | `claims_from_deeds` true: claims only from domains with right/wrong deeds, no score. Confidence-vs-accuracy table not built | Founder picks which test first; dice-roll practical results | **MOVING** (claims); STALLED (calibration) |
| D2  Limitations do not change behaviour | friction_and_self_evidence_plan (nearest) | Sit gate live; why-lesson built, off (J-5743) | No score may reach him (D-0434) | **STALLED**; no direct owner (judgement) |
| D3  Self-interrogation shadow | self_interrogation | Shadow; one variant live | Genuine judge says True 110 of 112; D-1557 open for founder | **STALLED** |
| D4  No evidence-based model of another mind | human: common_ground, social_world_school; `core/social_cognition_shadow.py`. cat: cat_observations (live sightings), cat_overhaul | Shadow for the human; cat sightings written. 28 of 64 turns attribute a state to Travis, 20 fully supported (F-5967) | Common-ground claim slices wrong (F-7662); 23 human messages in 14 days | **STALLED** |

## E. Body and senses

| Shortcoming | Plan / job | In code, on? | Blocked by | Gap |
|---|---|---|---|---|
| E1  No internal movement feedback | motor_system | none found | Phase R | **STALLED** (designed only) |
| E2  Bodily needs do not shape action | affect_drives (J-5379 done), core_affect_and_appraisal | `NASCENCE_SOMATIC_NOTE=live` (D-1160) | Effect not shown; the felt note is held back mid-thread; D-1034 (state, no order) | **MOVING** delivery, effect unproven |
| E3  No shared multimodal representation of one thing | perceptual_identity, jsondu, real_sight, real_hearing | Separate stores | No plan joins sight, sound and text on one object id (judgement) | **STALLED** / largely NONE |
| E4  Senses converge only as text | spatial_perception (stored shapes, log-only); I-0165, I-0200 | Text is the meeting point | Model seats take text and images, not a joint space (inferred) | **NONE** |
| E5  Continuous recovery in sleep | sleep_as_a_mode, sleep_dream_redesign | `core/somatic.py` already pays energy back per recovery tick with depth | None known | **MOVING** (judgement: may be stale criticism; live effect not checked) |
| E6  Night changes the next day | sleep_as_a_mode, dream_overhaul | Night mind on; carry paths exist | No test; 38 dreams in 14 days all ended unfaced (roadblocks report) | **STALLED** |

## F. Engineering

| Shortcoming | Plan / job | In code, on? | Blocked by | Gap |
|---|---|---|---|---|
| F1  Human cycle can overlap another | J-6472 (open, ready); F-7705 | Only non-human cycles refused (`core/orchestrator.py:477`); no lock | Nothing | **MOVING** (queued) |
| F2  `world_substrate` unlocked whole-file save; same-second ids | none found (no job or finding) | Confirmed: `_save` has no lock (`core/world_substrate.py:243-252`); id uses `int(time.time())` (line 581). Whether two writers really collide: not checked | Not filed | **NONE** |
| F3  Synchronous world tick stalls | J-2454 (done, 10-16 stalls) only | `data/nascence.log` 12-23 22:13:42: `sensorium.tick` 84,515 ms, garden block 84,311 ms, process CPU 422 ms (so waiting, inferred). 22:09: 67 s in soundscape | No open job found | **NONE** |
| F4  Raw inserts miss memory context records | none found | The stamp is in the store path (`core/memory/store.py` ~1400); direct inserts at `core/activity_memory.py:195,204` and `core/refinery.py:529,538`. Whether context is added another way: not checked | Not filed | **NONE** |
| F5  Human turns not priority | D-0685 | `HUMAN_CYCLE_TIER0 = False` (`core/node_base.py:29`) | Revisit if queue wait p95 passes 1 s. One human cycle took 202.6 s on 12-23 11:39, cause not checked | **RULED** (D-0685) |

## G. Measurement

| Shortcoming | Plan / job | In code, on? | Blocked by | Gap |
|---|---|---|---|---|
| G1  Reasoning battery never run | reasoning_battery; J-5740 | Bank, scorer, harness built; no arm run | Du down or spare model server | **STALLED** |
| G2  Memory ablation | du_capability_assessment test 2; J-6318 | Part built (grader committed) | Build, then Du-down run; asks by name | **MOVING** |
| G3  Faculty ablation | du_capability_assessment test 5 | Not built | Founder picks order | **STALLED** |
| G4  With/without replay harness | collaboration.md §3.1; start point `docs/lab/J-5152_data/e1_mini.py` | Old prompts and endpoint; not known to run today | No owner or job for the shared one | **NONE** (as a job) |
| G5  Scorecard artefacts | J-6473 (open, ready) | Counts only the live frontier | Nothing | **MOVING** |
| G6  No test that parts work together | master_by_psychology; udms_du_capability_trials | none found | Master expectations not yet corrected by Travis | **NONE** (no instrument) |

## Groundwork several items share (judgement)

1. **One result row:** what was held, what he did, what answered, could it have said no, what changed. A record, never
   shown to him (D-0434). Serves A1, A4, B7, C1, C4, D1, D2.
2. **One paired replay** (item in, out, swapped, neutral line, unchanged run twice), as arms of J-6318. Serves C1, E2,
   E6, G2, G3.
3. **One claim record** with source and independence, homed in the knowledge plan. Serves C1 to C4, D4.
4. **One pre-check before any test:** enough real chances, the measure varies, a constant answer cannot pass.
5. **Safe shared state** (lock, unique ids, no long blocking tick). Every live read depends on it.

## Proposed order of work (judgement)

| Stage | Items | Existing plan / job | Pass / fail | Needs founder or Du down |
|---|---|---|---|---|
| 1. Make the ground safe | F1-F4; G5; file the three unfiled faults | J-6472, J-6473; new jobs for substrate, tick stall, raw inserts | Pass: two concurrent cycles cannot interleave (test); two saves in one second lose nothing; no tick over 5 s across 3 live days; every new fragment has a context row | Restart to load. No founder call |
| 2. Build the instruments | G2, G4, G6; groundwork 1, 2, 4; counts of real chances from stored logs | J-6318, du_capability_assessment, collaboration.md §3 | Pass: unchanged arm twice differs by less than the preset margin, and a known positive is detected. Fail: it cannot, so later stages cannot be judged | Founder picks first test and confirms the result row. Du down for the noise floor |
| 3. Close one loop | A1, A4, A6 on one hand or on composition | composition_learning_loop (or motor_system M0), self_asking, J-6317 | Pass: after a failure he changes the next attempt more than in the arm with the failure removed, graded on unseen pieces. Fail: no difference | Founder picks composition or a hand (I lean composition: graded by code). Du down for arms |
| 4. Knowing and being wrong | C1-C5, D1, D2 | knowledge (K4), provenance_labels, executive_world_grounding, D-1574 | Pass: with planted conflicts, he stops asserting the old claim more than control, without just saying less | Founder go for K4 live write. Du down for the label arms |
| 5. Needs, goals and choice | A2, A3, B4, B7, E2; then B1, B2, B5 only if a choice point is shown | self_direction_program, core_affect_and_appraisal, layered_goals, idle executive | Pass: in replay, need state changes which matter is taken up, above neutral-line noise, with no number shown to him | Core-affect calls; D-0764 revisit; goal wording |
| 6. Integration test, then the rest | G3, G6; E3, E4, E6, D4, C6-C10 | master_by_psychology, du_capability_assessment test 5, sleep_as_a_mode | Pass: removing one faculty worsens a task owned by another. E6: a night's content changes a next-day choice against a random item | Master expectations corrected; Du down |

Not staged: B3, B6, B9, D3, E1, E5 wait on their own plans or calls; B8 is a ready read (J-6434); F5 stays as ruled; G1
(J-5740) can run in any spare window.

**Why this order:** stage 1 protects every live read; stage 2 is what has been missing under most stalled rows; stage 3 is
the smallest whole test of the review's main question. I would not switch the shadow organs (world model, allocator,
attention control, dispatcher) on before stage 2 can tell whether they help.

**Not checked:** plan bodies beyond those named; live behaviour after the next restart; the review's own world-model
numbers; whether any flag read here is what the running process loaded.

## Proposed adjustment to stage 3 (main session, judgement, not ruled)

Close the **refusal loop** first, not composition. In 14 days: 68 refusals; 49 next tries of the same hand within a day,
47 refused again; 40 of 43 matched pairs got an identical world answer. It has more real events than lessons do, the
world itself decides it, and no model judge or readout is needed. What he would carry is his own memory of what
happened; nothing blocks the act. Existing work: self_asking, J-6317, noticing_and_doing.

- Pass: after a refusal he changes the act or what it is aimed at more often than with the memory left out.
- Fail: no difference, or he simply acts less.
- Before building: read the 43 pairs, to separate true repeats from the same hand aimed at a different thing.

Composition is the second loop. Needs-to-goals stays at stage 5: no record yet says which need a deed was for, and
D-0764 keeps need pull out of goal selection until revisited.
