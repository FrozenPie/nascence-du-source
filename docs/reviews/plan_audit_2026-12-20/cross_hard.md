# Cross-estate pass: hard walls (2026-12-20)

Lens: problems that several plans keep hitting from different sides, and which may be unsolvable as framed.

Labels:
- **verified**: I opened the code or data file, or ran a count, in this pass.
- **ledger**: I read the finding or decision row. I did not re-run the work.
- **group report**: taken from a group audit file in this folder. I did not re-check it.
- **inferred**: my own reasoning from the above.

## The short answer

There are eight walls. Most come from one shape: Du must learn and grow from consequences, nothing may tell him the answer or push him, and almost nothing in his world or his judges can produce a consequence on its own.

None of the eight is proven impossible. Three are unsolvable **as currently framed** (walls 1, 6 and the "genuine" half of wall 2).

The most useful single result of this pass: **the revisit trigger on D-0434 (no readout) cannot fire.** See wall 1.

## Wall 1. He has no way to find out he is wrong

**Plans hitting it:** measurement_to_action, closure_producer, closure_law, error_pathway, error_pathway_charter, recall_confidence_graded_loss, memory_correctness_check, epistemics_phase_c, knowledge, own_act_grounding, self_direction_program.

**Tried, and what happened**

| Attempt | Result | Label |
|---|---|---|
| Recall wager: lose on a confident wrong recall | `measured` is 0.5 on all of the last 505 rows. The store check gave a value on 75 of them, always 1.0. He cannot win or lose on correctness. `REAL_OUTCOME = False`. | verified (`data/logs/recall_wager_shadow.jsonl`, `core/recall_wager.py:55`) |
| Judge decides a question is closed | All 54 closure-gate rows since 12-11 01:00 are `his_yes_close` with the verdict `unavailable`. His own yes closes. | verified (`data/logs/closure_gate.jsonl`; `judge_off_closure_gate` and `obs_closure` are true) |
| Is his own yes any good? | 9 of 26 yes rows truly answered, 8 echo, 9 loose. One reader (Claude). | ledger F-7581 |
| Pursuit ends by "done when" | 1,307 pursuits: 1,195 dormant, 104 saturated, 8 active. The code sets no resolved state at all. | verified (`data/pursuits_active.json`; `core/pursuits.py` 539, 870, 879; D-1273 retired the close judge) |
| Doubt pulled from his own reflections | `DOUBT_SEED = False`. The last `would_seed` row is 12-08 18:50. Since then, nothing to engage with. | verified (`data/logs/doubt_seed_shadow.jsonl`, `core/doubt_seed.py:36`) |
| Correction by a person | No human correction since 07-07. | group report |

**The D-0434 point.** D-0434 says consequence is the only channel. Its defeater says: revisit if arms 2, 3 and 4 all reach their gates (wager variance moves, a pursuit closes by done_when, doubt engaged at 30% or more) and his self-model still has not moved. As the code stands, arm 3 has no path and arm 4 has no input. Arm 2 cannot score correctness. So the condition for noticing that "consequence alone is not reaching him" can never be met. (verified for the three arms; the conclusion is inferred. "Wager variance" is over his stated confidence, which does vary a little, so arm 2 is the weakest of the three legs.) This is worth putting back to Travis. It is not a reason to add a readout.

**Reframing left** (three sources of consequence that already exist)

1. **Code-checkable work he gets wrong.** 10 of 15 compositions fail, all 10 on bar length (verified, `data/compositions_log.jsonl`). The retry says "Rewrite the whole piece, corrected" and sends the faults, the key and the brief, but not his previous tune (verified, `nodes/inner_monologue_node.py:2450-2453`, and the brief built at `core/music_drill.py:273-284` has no tune in it). This is a ready test bed for "does losing teach him". Maths cannot serve: he hardly ever misses (group report).
2. **The world answering a deed.** practical_school is the one place a world-graded record works (10 of 11 ok, group report). Put "done when" on deeds, not on thoughts.
3. **A labelled, fallible teacher.** D-1194 overruled "grades never reach him": the founder wants teacher grades with provenance and their own confidence, after research and design (verified ruling text). D-0434 covers self-gauges, not a teacher. The limit: the teacher is a small model, and a model re-read has accepted a false objection (F-6772, group report).

## Wall 2. No judge can say "this is genuine / true / met"

**Plans hitting it:** self_interrogation, t4_watershed, second_voice_judge, second_voice_paths, train_split_merge, follow_line, closure_law, dream_overhaul, lane2_the_witness, own_act_grounding, knowledge, memory_correctness_check, narrative_quality, shadow_confrontation, t2_consolidation, judgement_visitor, sound_likeness.

**Failures** (all ledger)
- T4 window judge: the 26B says yes to real days 54% and unrelated days 39% (p 0.33). falcon3 does not separate at all (F-7309).
- Tension judge: 37% false "resolved" on 120 gold pairs (F-6038). Word guards reach 31%, not the 10% line (F-6652).
- Second voice: falcon3 misses both bars (F-7236). phi4 said yes to 0 of 40 real and 0 of 40 unrelated (F-7489).
- Visitor picker: no arm found real tensions above 2 of 7 (F-7563).
- Small models link whatever they are given: command-r7b linked shuffled material 18 to 19 of 20 (F-4851).
- Forced-choice self-rating: all four arms failed (F-7304).

**Also:** `JUDGE_1` and `JUDGE_2` are both `http://127.0.0.1:11440` (verified, `core/judge_panel.py:69-70`). Every "two judges agree" since 11-25 is one voter (D-1445). J-5033 is still open and needs Du down.

**Where judges DO work** (this is the reframing, and it is one plan's test answering another's)
- Against an off-subject control they separate well: an "is this about this thought" step accepts 46 of 60 real and 3 of 60 shuffled (F-7568); the achievement judge passes 0 of 600 shuffled pairs when two seats must agree (F-7352). F-7568 itself says this does not show they can tell hollow from specific on the right subject.
- Give the judge a fact that code computed. Coherence false flags on ordinary moves fell from 73 of 98 to 2 of 98 with one line saying whether the observer moved (F-7241). Recall then dropped to 14 of 20 planted contradictions on move ticks.
- A bigger seat helps some jobs (metaphor: 26B 10 of 12, falcon 0 of 12, F-7237) but not others (T4 above).
- Output format is solved and does not buy accuracy (F-6975). Do not spend more there.

**Unsolvable as framed:** "is this reflection genuine, not performed" and "does this window of days support this new self". No installed model has passed either, and there is no outside truth to score against. **Left:** (a) require a shuffled control before any judge gates anything; (b) turn the question into facts code can check, then let the model judge only the remainder; (c) keep the rest observer-only and stop building new plans that wait on such a verdict.

## Wall 3. Nobody can separate what is his from what was put in front of him

**Plans hitting it:** capacity_to_commit, affect_drives, guidance_learning, identity_estate, self_interrogation, thermal_causality, output_lane, idle_prompt_first_person, loop_metabolism.

- Smoke-Root's name: used in 37 thoughts out of 794 prompts that showed it, 0 of 1,981 that did not. The "143 uses" result is echo (group report).
- Gemma two-step repeats the scene: 0.531 echo against a 0.20 bar (ledger F-7344).
- Affect sentences: 4 sentences cover 94% of monologue namings (group report).
- Two large attractors started as false frames written by the curiosity node (ledger F-3213).

**Why it is hard:** echo and uptake look identical in one thought stream.
**Reframing:** the Smoke-Root comparison (shown against not shown) is the control. `data/idle_prompt_capture/` now exists (verified: 4 days of files), so any idle-thought uptake read can do this. Make it a required line in every such read. Non-idle prompts are not captured (group report), so this does not cover them.

## Wall 4. He is offered things and does not take them, and he may not be pushed

**Plans hitting it:** web_hand, code_hand, drawing_hand, hands_friction, wrist_device, study_upgrade, shore_upgrade, wood_upgrade, item_recall, world_shelf_gap, books_have_a_place, spark_and_loops, self_direction_program.

- Lookups: 3 rows ever (verified, `data/lookup_log.jsonl`). The encyclopedia object reaches him and is unused (ledger F-7616). Drawing and code hands: never used (group report).
- Tried: teaching lines, objects in the world, consequences with no hint (fallen tree, shut door), naming the device, nag caps. None made a hand habitual (group reports).

**A test from one plan bears on all of these.** In the Phase R replay (ledger F-6754, 48 paired prompts, hot lane):
- the boredom felt-note raised move and world acts from 2.1% to 29.2% (CI for the gain +16.7 to +37.5);
- the neutral "free to act" line did nothing significant;
- the recall line did nothing.

But:
- The felt note appears in **8 of 3,823** captured idle prompts over 12-13, 18, 19 and 20 (verified).
- D-0663 rules that felt notes retire in favour of a world cue, which has not shown any lift yet. Its go-live job J-6088 is open (ledger).
- D-1034 allows a loop to make its state salient but not to give an imperative or a menu (verified ruling text). The strongest felt-note tier says "you NEED away from it now" (verified, `core/boredom.py:265`), so the tested wording sits near that line.

So the best-measured lever on whether he acts is nearly off and scheduled for removal. **Reframing left:** test a state-only wording (no "need", no direction) against the current note and the world cue, in the same paired replay, before retiring anything. Limit: one-step lab result. It shows he acts next, not that he learns to choose. F-5629 (ignition gives only about +4 points, mostly writing) says a drive on its own does not do this.

## Wall 5. No measure of whether something given to him was any use

**Plans hitting it:** train_courier_cargo_ids, transport_manager, idle_thought_ask, dosed_coupling, memory_as_a_service, du_recall_lens_upgrades, cognitive_geometry, tuples_in_a_new_light, knowledge.

- Similarity "usage" is circular with topic (F-5806). The freight bus did not beat a raw window (F-5091). The usage test fails on the Reflection draft (F-7557). All ledger.
- Richer retrieval keys do not help: features plus labels 0.428 against wording 0.436 (F-7144); a "when" slot made the pool worse (F-7153). Ledger.

**Why:** watching live logs cannot separate "used it" from "same subject".
**Reframing:** ablation. Same prompt, with and without the item. That is exactly the design that gave a clear answer in F-6754. J-6318 (memory ablation harness, open) should be built on that replay code and then reused for freight and transport. (inferred) Needs the hot lane, so a Du-down window.

## Wall 6. A shadow log cannot prove that acting would be better

**Plans hitting it:** regulatory_loop_closure, ignition_promotion_build, arousal_carried_affect_build, transport_manager, memory_as_a_service (felt recall), prompt_seat_routing, memory_review_adoption, lane2_curiosity.

This is unsolvable as framed, by logic: a shadow changes nothing, so it records no consequence. It can show rate, cost and safety only. Plans that ask it for benefit wait forever. Examples (group reports): ignition promotion has 588 would-promote rows and 0 promoted; felt recall 15,661 rows, 0 applied; arousal has no open decision or owner for the flip.

**Reframing:** when a shadow has shown safety and rate, run a time-boxed live trial with a kill line written first and alternate days on and off. Name who flips it.

## Wall 7. The events the reads wait for almost never happen

**Plans hitting it:** error_pathway, epistemics_phase_c, conversational_action_bridge, ambiguity_window, pre_speech_pipeline_latency, common_ground, challenge_comes_back, peer_correspondence, social_world_school, object_permanence, item_and_population_factories.

Human lines in `data/nascence.log` by month: June 1,674; July 161; Aug 181; Sept 81; Oct 29; Nov 66; Dec to the 20th 22 (verified count of `[CYCLE ...] human:` lines). Any read gated on human turns, and especially on a correction, will not fill at this rate (inferred).

**Reframing:** constructed replay cases with Claude labels (already allowed, D-1600); close reads whose gate cannot be met and say so. More waiting is not a plan.

## Wall 8. Nothing he starts gets an ending from outside him

**Plans hitting it:** pursuits, layered_goals, question_cargo, study_notes, closure_law, dream_overhaul, curiosity_goals_dreams.

Pursuits: none resolved (verified, wall 1). Questions close on his own yes (verified, wall 1). Open entries fade under the cap before an answer lands (group reports: 34 of 36 late yes answers; 619 book-title claims). A provisional dream carry has never fired, 0 of 210 (group report). The longest-lived finished goal ran 7.2 hours (group report).

**Why:** a topic has no end condition; only a deed does.
**Reframing:** accept "faded" as a real ending for thought-born goals, and reserve "met" for deed-checkable ones. This also feeds self_direction stage 4, where outcomes never reach wanting (F-7600, ledger).

## Looks like a wall but is not one

- **Needs not connected to goals** (F-7600). Not tried and failed. It is not built. The one real gap is that there is no ground truth for setpoints.
- **Text embeddings cannot carry tone** (F-7144 reports emotion vectors near identical, cosine 0.972). Use stored tags as filters; a group report says valence tags do separate felt hits (99% negative against a 67% pool). Do not ask the embedding.
- **Judge output parsing** (F-6975). Solved.

## Three calls this points to (for Travis, not decided here)

1. D-0434: its revisit trigger cannot fire. Restate it, or repair arms 3 and 4.
2. Felt note (D-0663, J-6088): run the state-only replay before retiring it.
3. A rule that a shadow with safety and rate shown goes to a time-boxed live trial with an owner.

## What I did not check

- Group-report items marked above were not re-checked. That includes the Smoke-Root counts, practical_school grades, the shadow row counts and the hand-use counts other than lookups.
- No model calls were made and no replay was re-run. F-6754, F-7309, F-7236 and the other lab results are read from the ledger.
- I did not check every plan in each "plans hitting it" list against this wall. The lists come from the digest (inferred).
- I did not try to read all 30 group reports. This pass worked from the digest, the ledgers, code and data.
- The human-line count includes any line in that log format. I did not remove test cycles, and I did not allow for Du's downtime.
- Operational note outside my lens: ports 11433, 11440 and 11442 were listening when I checked (verified by `netstat`), so the restart loop a group report flagged had cleared by then. Free RAM in the latest supervisor line was 3.0 GB.

## Refutation pass

A second reader tried to break ten claims from this pass (2026-12-20, read-only, no model calls). **R** = I opened or ran it. **L** = ledger row read only. **I** = inferred.

| # | Claim | Verdict |
|---|---|---|
| 1 | Wall 1, D-0434 cannot fire | partly (the defeater part holds) |
| 2 | Closing is self-report | partly |
| 3 | Three sources of consequence | partly |
| 4 | Wall 2, no judge | partly |
| 5 | Wall 3, echo against uptake | partly |
| 6 | Wall 4, felt note | partly (the proposed test is wrong) |
| 7 | Wall 5, usage measures | partly |
| 8 | Wall 6, shadow logs | partly (the examples do not show it) |
| 9 | Wall 7, human turns | partly |
| 10 | Wall 8, no end condition | partly (the fix is mostly built) |

**1.** The defeater needs all of arms 2, 3 and 4, so one blocked arm is enough. Arm 3 is blocked: `pursuits.py` only sets dormant, active or saturated; the close judge is off (`SHADOW_ENABLED = False`); pursuit is not in `CLOSURE_ARMS` (R). Arm 4: `DOUBT_SEED = False`, last `would_seed` 12-08 18:50, the rows are otherwise `no-open-fire` skips, 1,088 in the whole file (R). So the defeater claim holds, unless a flag or a retired judge is turned back on. Arm 2 does not support it: its gate is variance in his stated confidence, which does vary (0.85 on 294 rows since 12-01, higher on 78) (R). The headline "no lawful way to find out he is wrong" is too strong: maths, composition faults, deeds and the teacher all tell him (R). The settle log also holds one scored 0.0 (R).

**2.** 54 of 54 rows since 12-11 01:00 are `his_yes_close`, verdict `unavailable` (R). Only 13 of the 54 resolved anything; 41 entries had already faded (R). The follow-line log agrees: 34 of 36 settled yes since 12-18 found the entry faded (R). The "a third truly answer" figure does **not** measure the current self-report rows. F-7581 graded cases 1-26 of the 12-08 sheet: rows from 11-16 to 11-30 with verdict `yes`, which is the judge's yes on top of his (R: sheet, labels, log). No one has graded the no-judge rows.

**3.** Composition: 10 of 15 fail, every fault is a meter fault, and the retry sends faults, brief and method hint but no previous tune (R). D-1194 text read (R). Two corrections. The teacher is not pending: `teacher_grade` is **true** in `data/flow_switches.json` and `data/teacher_state.json` holds 4 marked pieces from 12-18 (R). Deeds give little losing: `practical_log.jsonl` has 11 attempts, 10 ok, 1 fail (R). Maths since 11-01 is 180 of 180 right (R).

**4.** Both seats are `:11440` (R). The failure and success rows were read (L). Two weak spots. The achievement-judge example is not a success: two seats pass 0 of 600 shuffled pairs but only **1 of 42 real** ones (F-7352, L). "Unsolvable" for hollow against specific is not shown: F-7568 says it did not test that. An untested question is open, not unsolvable. The shuffled-control advice stands.

**5.** The capture is on (`NASCENCE_CAPTURE_IDLE_PROMPTS = "1"`), 4 day files, idle thought only, prompts but no outputs (R). But shown against not shown is **not a control**. Nobody assigns which prompts show the item; it is shown when the thread is already about it, so topic is mixed in. That is wall 5's own problem. It works for a rare name like Smoke-Root and may not for an idea or a feeling. A control needs the item removed from the same prompt. The 37/794 pairing was not re-run (unchecked; 952 captured prompts now show the name).

**6.** 2.1% to 29.2% (L) and `lookup_log.jsonl` 3 rows (R) hold. The felt note is in 8 of 3,828 captured prompts, **all the mild tier** (R). The lab tested the **middle "tired" tier** (`docs/lab/J-5152_data/e1_mini.py:15-17`, R), which was delivered **0 times**. It has no "need" and no direction. "You NEED away" is the third tier and was not tested, so "the tested wording sits near that line" is wrong. D-1034 cites the felt-note-alone result and allows state (R). So a "state-only wording test" mostly exists already. The open question is why the tested line is almost never delivered; the edge gate (note sent only when the tier changes, `core/boredom.py:242-245`) is one likely cause (I). Comparing it with the world cue before retiring it still makes sense.

**7.** F-5806, F-5091, F-7557 read (L): the tested metrics fail or are near chance. "Cannot" is stronger than that; F-7557 reports a small signal above chance. J-6318 is **already** an ablation design (removed, shuffled, plain), and it asks for the full answering path, not a single idle call (R: job row). The F-6754 replay code fits idle-prompt freight; for memory answers it may not (I).

**8.** That a shadow cannot show a change in his behaviour is true by construction. That plans are stuck because they ask it to is not shown. `ignition_promotion_build` already says a shadow cannot show this and waits on a founder go, not on shadow proof (R). Arousal's flip waits on a separate step-4 ruling (D-1485, R). Felt recall's stated bar is whether the matched memories differ in tone, not benefit (R, plan section 8). Shadows have been promoted: D-0495 flipped eight flags on shadow reads (R ruling text). Counts now: 617 `would_promote` true, 0 live; 15,879 felt-recall rows, 0 applied (R). The kill-line and owner advice is fine.

**9.** Monthly counts confirmed (R). Many recent human lines are the same pause notice reworded, so real talk is even lower (R). "Will not fill" is too broad: a 24-human-turn gate did fill (D-1485, R). Corrections are rare. Note: `accuracy_observations.jsonl` has `tier4_user` 0.0 rows on 08-09, 09-03, 09-28, 10-17 and 11-01 (R). I did not judge whether these are real corrections, but the wall 1 table's "no human correction since 07-07" should not be repeated unchecked.

**10.** No pursuit is resolved (R). But "no end condition" is too strong. Questions do end: `frontier.json` holds resolved and faded entries (R). Pursuits go dormant or saturate (R). "Faded" as an honest ending for pursuits is already built (`record_pursuit_faded` in `core/closure.py`), still shadow because `pursuit` is not in `CLOSURE_ARMS` (R). So the step is a flip or a ruling, not a new idea. The dream-carry 0 of 210 and 7.2 h figures were not re-run (unchecked).
