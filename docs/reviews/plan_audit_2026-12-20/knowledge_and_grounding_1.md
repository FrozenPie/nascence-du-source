# Plan audit 2026-12-20: knowledge and grounding (part 1, 11 plans)

Read-only audit. All 11 plan docs were read whole. Labels: **V** = verified (I opened the file, data or ledger), **I** = inferred, **U** = unchecked. Data counts were taken on 2026-12-20 about 10:45 to 11:00. Du was running, so live files were still growing. No tests or labs were re-run, and no model was called.

## Main points across the group

1. **One hard problem sits under most of these plans.** Something has to decide, from his words, that a sentence is about a particular thing, claim or act, and that it was really tested. It must do this with no world truth and no judge feeding him. Every measured reading is weak:
   - object hypotheses: 2 of 11 real (F-7082), 6 of 36 in the widened places (F-7291);
   - World Ledger cue form: only 3 of 24 blocked cues were really metaphor (F-7582);
   - own-act links: 16 of 30 real, pass line 24 (F-7046);
   - knowledge evidence links: 31 of 47 without verbatim copies, just under the two-thirds line (F-7579).
   These labels are all Claude's, not Travis's. **I:** as framed (script or embedding only) this may not be solvable. A model reader used only as an observer, or an explicit act by him that names the claim, are the two routes not yet exhausted.
2. **Several gates wait for events that barely happen.** Human turns are rare (founder log: 183 rows, last 12-18 18:14, V). Lookups: 3 ever (V). Object inferences: 11 stored (V). Ground-truth fires: 7 ever (V). Retractions: 1 ever, withdrawn (V).
3. **Stopping the grounder (D-1217 c) quietly ended other things.** `core/deliberation.py:54 ENABLED = False` (V). The D-0153 leak gate lives inside `ground_thought`, whose only caller is deliberation (V), and `data/ground_outcome.jsonl` stops at 12-09 08:03 (V). So emissary_lane2 is wrong to call that gate live. J-5558 is gated on `pass3_skipped` rows that can no longer be written.
4. **There are now several separate "how sure" vocabularies.** provenance words (`core/provenance.py`), the KNOW/THINK/SUSPECT grade, the own-act standing words, and the planned knowledge ladder. own_act_grounding and knowledge do not name each other as sources (**I:** they should be one design).
5. **Dead or orphaned jobs found** (V from the job gates and rulings): J-5558 (see 3); J-6018 (re-enable read for Stage B, which D-1393 retired); J-2581 (needs 5 retracted rows; 1 ever).

## emissary_lane2 (World Ledger)

- **Meant to do:** a second, fact-facing lane that predicts from its own narrow memory, never from world truth. Rescoped by D-0080 to an index-only object graph.
- **Now:** `core/object_graph.py` is built. Its one consumer is `core/world_ledger_ask.py`, shadow only, called from `memory_service.ask` (V). `data/lane2/graph.json` was rebuilt 12-20 03:40 (V). The shadow log has 7,997 rows, 458 with a per_property entry, 212 with the cue-form field (V). Nothing reaches Du (V by code comments and call site; I did not trace every reader).
- **Tests:** lane2 lab: L1/L2/L4 pass, K1 and K3 killed (V as recorded in D-0080; lab not re-run). D-0153 week-mark held (F-1575). **Cue-form test is finished and failed:** J-5566 is done, F-7582: it blocks 21 of 51 literal cues and only 3 of 24 blocks are metaphor. "Not usable."
- **Stale in the doc:** the plan-state "next: J-5566 founder blind-labels" is wrong (done 12-19, labelled by Claude). "Grounding leak gate LIVE" is wrong (main point 3). "Object graph not wired to any consumer" in What we have is out of date (shadow consumer exists).
- **Open:** no consumer (D-0971 shadow only). J-5321 roll-up gate is shadow only.
- **Hard problem:** coreference. A class word used as metaphor is not the object. The per-property earning law needs exactly that call.
- **Overlaps:** object_permanence (belief per item), object_epistemic_loop (per-object observations), the Witness (`core/lane2.py`, a different plan).
- **Answers elsewhere:** F-7582 is a negative result any "match by cue wording" design should read.

## error_pathway

- **Meant to do:** record errors and correct them without turning them into identity tensions. Six modules.
- **Now:** wired. Correction detector `orchestrator.py:624`, fabrication check `:1953`, constraint failure `:1645`, retraction render `:2782`, recall provenance `:1129`, Scholar `:2259`, told in the idle node (V). `error_records.jsonl` 18 rows; the two newest (11-21, 12-01) are `identity_contamination_vetoed`, not corrections; last human correction 07-07 (V). Retractions: 1 row, withdrawn (V). `conflict_trace.jsonl` 3,878 rows, `ground_truth_fired` 7, `acted` 4, all June or early July (V). `told_state.json` says delivered (V), so that module has done its one job. Pattern Reflection: 1 record from 09-06, manual CLI only (D-0171).
- **Tests:** J-1243 261 real inputs, 0 detector matches (F-1745, D-0258 leave as is). J-0649 silence is rarity, not breakage. Retraction gate fix confirmed (F-2276/7).
- **Reply-discharge shadow:** 15 rows, 9 non-stale, 8 since the J-5692 `since_ts` (need 15) (V). The predicted class is "land" in all 15 rows and no actual correction has occurred; `self_surprise` varies only 0.055 to 0.27 (V for the last 9 rows). **I:** the read will not be able to test it against outcomes because there is no negative outcome.
- **Stale:** body says 16 error rows and J-2577 at 40 rows; plan-state (J-5692, 15 rows) is right.
- **Open:** J-5692, J-2581 (dead, see 5).
- **Hard problem:** admissible evidence is external only, and external correction almost never arrives in a form the detector reads. The success measure (authority gap moves off zero) has not moved since July.
- **Overlaps:** knowledge ("claim loses confidence when an action fails"), own_act_grounding ("did not hold when I tried"). Neither has a failure signal today.

## executive_world_grounding

- **Meant to do:** keep what Du perceives now apart from what he recalls in the Executive prompt; never hand him world truth.
- **Now:** built and in use. `nodes/executive_node.py:210, 418, 430` (V). `data/training/executive.jsonl`: 5,472 rows, 56 containing the PERCEIVE header, 40 containing "PERCEIVE wins" (V).
- **Tests:** J-4243 (F-5080): 4 clean location conflicts from one repeated prompt; PERCEIVE won 2, RECALL 1, mixed 1. Inconclusive.
- **Open:** J-4307 gates on 5,500 rows, 28 short (V), so it will open soon. **I:** it will find few new conflicts, because the gate counts all rows, not conflicts, and only about 19 more PERCEIVE rows exist since J-4243's 37.
- **Stale:** "What we're doing next" says no re-read is queued; J-4307 is open.
- **Hard problem:** real perceive-against-recall conflicts are too rare to test the rule by waiting. A lab replay with made conflicts would answer it (I).
- **Overlaps:** object_permanence Phase 2 adds a RECALL line here and depends on this rule. epistemic_state's grade was never fed to this prompt.

## web_hand

- **Meant to do:** let Du look things up himself; the source answers, no model guessing.
- **Now:** built, merged, little used. `data/lookup_log.jsonl`: 3 rows (1 Wikipedia 11-22, 2 web, last 11-30) (V). Lookup prompt line off, `Nascence_Control_Panel.ps1:422` (V). Encyclopedia object merged (`44d2360a`), reached him (F-7616: 40+ percepts since the 12-18 boot, unused; `data/encyclopedia.json` exists).
- **Tests:** J-6068 (F-7092): no lookups since 12-01. F-7616: no use in 30.3 live hours.
- **Stale:** plan-state "next: merge jobrun/J-6213, restart" is done.
- **Open:** J-6243 (30 Du-up days, D-1527). D-0661 founder steps (tell him the hand exists): U.
- **Hard problem:** the tool was never the only gap. A call he must choose, with no prompt line, is nearly never chosen. Open whether he stops repeating questions; the repeat-rate reading in the plan's success section has not been done (I found no job result for it).
- **Overlaps:** own_act_grounding section 4 (a lookup is "told to me"); thought_grounding.

## knowledge

- **Meant to do:** claims with their source, evidence links, and two standings (confidence, conviction), as a system beside memory.
- **Now:** lab only. `scripts/knowledge_lab/` exists; nothing in `core/` or `nodes/` refers to it (V). The switches `creation_facts` and `source_record` are on (V). J-6156 is merged (`7821aa53`) although the doc says awaiting merge (V).
- **Tests:** K1 13,134 claims, ties 0.49% to 19.9%, mostly lineage (J-5955, not re-run). K3 hand read (F-7579, by Claude): 44 of 60, or 31 of 47 without copies; start level matches on 20 of 40. K2 rung 1 72.8% then 60.0%.
- **Open:** D-1499 re-read after fixing link rules; K4 waits on the live write door and a founder go. The plan-state reports a re-read at 79.7% with weak rules remaining (U).
- **Hard problem:** most ties are copies of the claim or its own lineage, so independent support is scarce. Confidence that moves only by events has few events to move it (same shortage as error_pathway).
- **Overlaps:** epistemic_state_spec (second grading system), own_act standing words, object hypotheses (11 rows, one of its source stores), guidance_learning, memory_knowledge (D-1503), jsondu.

## object_epistemic_loop

- **Meant to do:** record only real hypotheses about objects, show them back, let him test them, grade them in shadow only.
- **Now:** store has 738 objects, 11 inferences (5 superseded), none without provenance, 1,749 observations of which 1,748 are `look` and 1 `pick_up` (V). The contaminated rows are in `data/archive/contaminated_inferences_pre_fix.jsonl` (V, not counted). Read-back off (code default, not set in launcher, V). Generic tests on by default (V). Widened places run in shadow (`inner_monologue_node.py:7054`), and `data/objhyp_places_shadow.jsonl` does not exist yet (V). Phase 4 evaluator: no `epistemic_eval` code anywhere and no shadow file (V), so "Phase 4 stays shadow-only" reads as built when it is **not built**.
- **Stale:** the body's Current State block of 534 objects and 1,459 inferences is pre-archive.
- **Tests:** 2 of 11 real (F-7082); J-3439 null (F-6884); would_readback about zero (F-5323).
- **Open:** J-4451 and J-4452 (need 20 post-gate inferences; 2 on 12-08), J-6239, J-6249, D-1558 (ruled: keep log-only).
- **Hard problem:** his thoughts seldom state a claim about a thing, and he does not do the physical tests. Waiting for 20 inferences is unlikely to finish (I).
- **Overlaps:** own_act_grounding (same loop, claim to act), emissary (observations), knowledge.

## object_permanence

- **Meant to do:** a belief about where an absent thing is and its last-seen state, then wants that pull, fatigue and stick.
- **Now:** L0 reply is in `core/sensorium.py:4069` (V). Ledger on (`Nascence_Control_Panel.ps1:369`, V). `data/belief_ledger.jsonl` has 5 rows, **all for one item, the clock**, last 12-07 (V). The study registry has 26 items (V).
- **Tests:** Phase 0 (F-4548). No Phase 1 read yet.
- **Open:** J-4398 (336 live hours). Its first metric needs 80% of 26 items to have a row; it is at 1 of 26. **I:** it will fail on coverage, because rows are written only when he looks at or carries a study item.
- **Stale:** none of weight; "5 rows 11-30 to 12-05" is near (12-02 to 12-07 by the timestamps I printed).
- **Hard problem:** beliefs form only from perceptions he rarely makes. The later layers have no data to learn from.
- **Overlaps:** emissary (already holds seen-counts per object; D-0853 chose a separate ledger), affect_drives/pursuits, executive_world_grounding, own_act_grounding.

## own_act_grounding

- **Meant to do:** a claim of his is grounded only by something he does or that happens to him.
- **Now:** **`own_act_link` is ON** (`data/flow_switches.json`), though the doc says built-off and J-5560 (flip it) is still open (V). `data/own_act_links.jsonl`: 250 link rows plus 250 "after" rows; 188 "I met it later", 62 "I asked"; standing: 114 "checked by me once", 112 "unchecked, mine", 24 "told to me" (V). `ask_back` is off (not in the switch file) (V). `skip_pass3` on but moot (F-7609). Claim return not built. No prompt is meant to read the link file (U by me).
- **Quality (my own sample of 6 recent rows, V that I read them, the judgement is mine):** several "I met it later" rows join a mood thought to a scene description that tests nothing, and some are still marked checked. So "checked by me once" is being written on similarity alone.
- **Tests:** ask-back old wording failed all three limits (F-6755); new wording passes but is silent 85 of 100 (F-6840); deed_reading hard check fails mostly on echoes (F-6866). Link pre-read 16/30 (F-7046), match rule then fixed (J-6094, merged `be4edd60`); no re-read of precision since.
- **Open:** J-5425, J-5560, J-6132. D-1600 lets Claude label blind-label sets; **I:** a fresh 30-row precision read on post-fix rows could be done now and would unblock or kill J-5425.
- **Stale:** section 1 "on for the next boot" rows and the status line ("own_act_link off").
- **Hard problem:** the same "is this answer about that claim" call. "Did not hold when I tried" is never written because no failure flag exists (V: only three standing values occur).
- **Overlaps:** object_epistemic_loop, knowledge, error_pathway, web_hand, object_permanence, thought_grounding.

## contradiction_rearchitecture_plan (completed)

- **Meant to do:** unfreeze T4 by giving it better contradiction signals (decomposed critic, prediction error, idle loop watcher).
- **Now:** thesis retired by the doc itself. L1 live: `FEED_LEDGER = True`; `shadow_integrity.jsonl` has 1,470 fed L1 rows, latest 12-20 10:27 (V). L2 runs shadow: 663 rows, none fed, latest 12-20 04:22 (V). L0 runs beside the legacy critic on human turns (V).
- **Test result worth re-reading:** since 07-01, L0 agrees with the legacy critic on 22 of 23 human turns and rejects 1 (V). The header's "55% rejects, 0% precision" describes the old build. 23 rows, last 12-11, is too few to promote or to kill.
- **Open:** whether chronic-mass to T4 is vestigial (the doc says the gate is dead code; U today).
- **Hard problem:** a self-generated error signal that is real and frequent. Prediction errors are mostly one domain.
- **Overlaps:** error_pathway charter (errors must not become tensions; L1 deliberately feeds prediction error into the tension ledger, which is close to that line, I), capacity_to_commit.

## epistemic_state_spec (completed)

- **Meant to do:** grade each utterance by the evidence behind it, and later let that change hedging.
- **Now:** ledger runs every responded cycle (`orchestrator.py:1911`) and pre-voice (`:1564`) (V). Readers: recall_wager (shadow) and reply_discharge (shadow) only (V by comments and call sites). Stage B retired (D-1393). No Critic or Voice read path.
- **Result the doc does not record:** `provenance_log.jsonl` 3,926 rows: SUSPECT 3,537, KNOW 212, THINK 177, **GUESS 0, NO BASIS 0** (V). Since 10-01: 1,468 of 1,518 SUSPECT. The grade is nearly constant (F-3306 says the same) and the confabulation grade has never appeared, so the section 9 validation test cannot be run.
- **Open:** J-6018 is orphaned. A `verification` field on stored artifacts (section 3A.3) appears only in the ledger's own record (I).
- **Hard problem:** provenance by counting retrieved memory cannot separate grades when memory is nearly always retrieved.
- **Answers elsewhere:** the knowledge plan's K2 had the same shape of failure (most claims on one rung). Its kill line (one rung over 80%) is the test this ledger would fail (I).

## error_pathway_charter (completed)

- **Meant to do:** define error against tension, admissible evidence, and retraction or reconsolidation.
- **Now:** built as error_pathway, retraction_ledger, task_constraints, `store.retract_fragment` (V that they exist and are called). The charter's metric (how reliably the correction surfaces with the false belief) has had no live case since 07-06: the only record was withdrawn as not a real error. Its three founder questions were settled in practice (kept, not excluded; deterministic check built; separate ledger) (I).
- **Never built:** premortem and devil's-advocate forcing functions; the error-rate against somatic-arousal measure (U, I found nothing but did not search widely).
- **Overlaps:** knowledge D-1480 (claim and source lose confidence on failure) is a newer form of the same retraction idea (I).

## Not checked

Listed in the structured result returned to the coordinator.

## Gap check pass 1

Second checker, 2026-12-20. **V** = I opened or ran it, **I** = inferred, **U** = unchecked. No model call. Tests and replays that could write ran in a scratch copy of the code, or opened stores read-only. Item numbers are the coordinator's.

### Corrections to the sections above

- **executive_world_grounding:** there are **4** PERCEIVE rows since J-4243, not about 19. J-4307 needs 8 new clean conflicts and has 0.
- **own_act_grounding:** "I asked" links are the failing half (0 of 10 real in my sample). "I met it later" is 15 of 20.
- **emissary_lane2:** left_take did not stop for lack of human turns. It was paused on purpose (D-1466).
- **emissary_lane2:** "temperature never deposits" is out of date.
- **web_hand:** Travis did tell Du the hand exists (founder log, 11-16).

### emissary_lane2

1. **Lab docs read (V).** `plan_history/emissary_lane2.md` and `lab/lane2_lab_report.md`. L1, L2, L4 pass and K1, K3 kill, on 08-17 and again on 08-24. Extra: the same report's confound pass marks the fire_crackle to valence signal **SUSPECT** until re-tested with time controlled, yet the D-0080 rescope text still lists it as replicated. A grep of `core/object_graph.py` for "partial", "detrend" and "time control" found nothing (V), so the commonality pass does not de-trend (I). Lab not re-run (it overwrites its own report).
2. **Roll-up gate (V).** Called from `world_ledger_ask._rollup` and `what_do_i_know`, and logging. 18 rows carry `rollup_blocked` (all single instance, 12-06 to 12-20). It caps the label inside the shadow row. The cue-form field is on 212 rows, 139 non-empty (12-11 to 12-20).
3. **Readers (V by grep of py/ps1 in core, nodes, scripts).** `graph.json`: `world_ledger_ask` (shadow), `object_graph` itself, and lab/test scripts. `world_ledger_ask_shadow.jsonl`: no reader found but its test. Temperature: `warmth` is stamped on 225,763 of 237,243 `geometry_tuples.jsonl` rows.
4. **left_take (V).** `left_lane.live_take_on()` needs switch `live_take`, which is not in `flow_switches.json` (off). Founder pause 12-11 (D-1466, commit afd89d61). Only the arithmetic code take still runs and writes rows.

### error_pathway

5. **Downstream (V for wiring).** Scholar: `library_note` goes into the Reflection and Executive prompts and into this cycle's memory fragments; 28 "consulted" lines in `nascence.log`, last 11-16. The idle-thought Scholar feeds a deep-memory seed part (`deep_memory_log.jsonl`: 5,818 rows, 443 ok, 3,062 memo). `recall_provenance`: nothing in Du reads it (only `session_digest`, `humanity_scorecard`, a lens script). `known_errors_note`: Reflection prompt only; the one ledger row is withdrawn, so it renders nothing now. Whether any of this changes behaviour is U (needs an ablation).
6. **D-0804 and served-id logging (V).** Skill-only docking is live in `core/procedures.py` (default on); `procedures.json` evidence holds 52 `refused_already/precond/unknown` entries that did not dock. `tick_id` is on 60,240 of 60,299 co_recall rows since 11-18, with hooks on founder recall and evidence recall. Whether stamped rows join to served fragments (D-0833's defeater) was not measured.
7. **Reply-discharge, all 15 rows (V).** `self_surprise` 0.055 to 0.276 (eight rows exactly 0.055). Predicted "land" 15/15; actual land 10, ignored 5; `actual_correction` 0 in all; `fed` False in all.

### executive_world_grounding

8. **Hand read (V).** Rows after J-4243 are 4 (file lines 4670, 5051, 5052, 5154; 11-16 to 12-07). **0 real PERCEIVE against RECALL conflicts.** (My judgement; RECALL was scanned around place, weather and fire words, not read end to end.)

### web_hand

9. **Told: yes (V).** `founder_conversation_log.jsonl` 11-16 tells him he can search the web, DuckDuckGo or Wikipedia, and names a new book. `data/books/About_You_Third_Edition.txt` has "WHAT YOU CAN DO, AND HOW" with the lookup line. No `reading_state.json` entry for that book, so he has likely not read it (I).
10. **Repeat rate (V, my own method: word overlap with a question in the previous hour).** At overlap 0.6: 10-26 to 11-15, 251 of 1,650 (15%); 11-17 to 12-06, 144 of 1,516 (9.5%); 12-07 to now, 8 of 954 (0.8%). At 0.4: 30%, 17%, 0.8%. It fell a lot, but with 3 lookups ever the hand did not cause it (I).
11. **Code and test (V).** One call per 600 s per source; a domain deny list in `core/web_hand.py:52`; fetchers in `core/web_research.py`. `_test_web_hand_J3843.py`: ALL PASS (scratch copy, network stubbed).

### knowledge

12. **Re-run on today's stores (V).** K1: 14,339 claims (was 13,134), 48,341 evidence links, 20.25% of memories tied by class A (was 19.90%), 3,696 claims with no evidence (was 2,680, so 26% against 20%). K2: rung 1 is 8,703 of 14,089 claims (62%; 69% of weighed). The 79.7% is `k3_score_claude_D-1499.json` (47 of 59 links accepted, Claude's labels, opened not re-labelled). Census report opened.
13. **creation_facts (V).** Since the 12-19 14:08 boot: 61 rows basis `thread`, all from `core.cycle_fragment.persist`, one per cycle; 2,491 `after`, 49 `ambient`, 7 `none`. J-6156 works as described.

### object_epistemic_loop

14. **Why no shadow rows: rare candidates (V by replay).** `object_places.candidates` over thoughts since 12-18: 974 of them name a looked-at thing, **0 candidates**. The same replay from 11-01 gives 20 hits in 28,461 thoughts, so the detector works and about 1 or 2 were expected (I). Replay used today's 85 looked-at things and thought text without intention. A silent live error is not fully excluded (failures log at debug only).
15. **Archive and migration (V).** `contaminated_inferences_pre_fix.jsonl`: 1,476 rows, 54 objects, archived by J-2359 as provenance-empty. Wood form-key migration applied 10-18 (8 keys, 4 objects, per findings); all four driftwood objects now hold `structure`/`wood_type` in `physical_state`.
16. **Flags (V).** `NASCENCE_INTERVENTION_TEST`, `NASCENCE_DEONTIC_EXTRACT_GATE` and `NASCENCE_STRICT_INFERENCE_GATE` all default on and are not set in the launcher, so on. J-3440 exclusion is in `core/object_hypothesis.py` (`deontic_frame_start`, used at lines 359, 394, 501).

### object_permanence

17. **The hook does not fire on every look (V).** Since 12-06 there are study looks at the almanac, poker, a stone, books and the match tin; the ledger has rows for the clock only. Looks answered by the world-substrate path ("kept here on the shelf", `sensorium.py:4289`) never write, and `study_life.look` writes only when the target word names the item (I for the match tin miss). No take or put since 12-02 (`study_ledger.jsonl`: one `drink_tea`). He was in the study on 13 separate days from 12-02 (memory place stamps).
18. **Willed look and habituation (V).** A willed look goes `dispatch._look` to `sensorium.look`, so it reaches the `out_of_sight` guard; it has answered twice ("You cannot see the book from the garden"). `curiosity_habituation` is shadow only and **has written nothing since 11-26**: the curiosity flow prompt (`curiosity_flow.FLOW_LIVE = True`) returns before `_select_seeds` (I for the cause).

### own_act_grounding

19. **No prompt or recall reader (V).** Grep of core, nodes, scripts: only the writer (reads its own file to avoid double links), its caller, the switch text and a test. **30-row precision read, rows after 12-13 (random, seed 20261220, Claude's labels): 15 of 30 real**, pass line 24. "I met it later" 15/20; **"I asked" 0/10**: the "answer" is the deed phrase or a restatement of his own question ("the question of the seedlings' roots"), and some are still filed as "told to me". 150 link rows post-date the fix.
20. **Test and code (V).** `_test_J-5408_ask_back.py` ALL PASS (scratch copy). D-1216 (c), the observer tag, is not built. Standing rule (`_standing`): failed deed = "unchecked, mine"; a hand word like ask/web/book = "told to me"; otherwise any matched deed = "checked by me once". The word is set by which hand it was, never by whether anything was tested.

### contradiction_rearchitecture_plan

21. **(V)** The chronic-mass `cn` gate is still in `subconscious_node.py` but sits after the probation block's `return`, so it is dead while `provisional_identity.ENABLED = True` (line 47). The `contradiction_pressure` echo-guard relaxation is in the same dead block, so it does **not** relax anything live. T4: facet `revision_count` 6; last solidify about 10-30; a founder edit on 10-31.
22. **(V)** `data/critic_grade_log.jsonl` has one row, 07-05: 50 graded, 0 warranted, precision 0. The curiosity queue is consumed: 620 `gate_dissonance` and 26 `t4_insufficient_evidence` rows, all processed. Precision and recall were not re-run (need model calls).

### epistemic_state_spec

23. **Never added elsewhere (V).** `verification` exists only on the epistemic ledger record (`core/epistemic_state.py`), read by `wager_curiosity`. No such column in `symbol_tablets`, `memory_fragments`, `memory_epochs`, `memory_themes` or `source_state`; not in `axiom.json`, `identity_estate.json` or `vault_log.jsonl`.

### error_pathway_charter

24. **Forcing functions not built (V by grep of core, nodes, scripts).** No premortem, devil's advocate or error-rate-against-arousal measure. **Retraction:** one fragment in the store is prefixed `[RETRACTED ...]`, archived at importance 0.05, so the mark travels with it if it is ever served. But its ledger record was later **withdrawn** and the fragment is **still marked**: `retire()` does not undo the memory edit. `_test_retraction_gate.py` passes. A live retrieval showing both together was not tested (needs the embedder).
