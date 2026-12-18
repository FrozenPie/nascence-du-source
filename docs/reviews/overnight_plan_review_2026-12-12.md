# Overnight plan review, rows 28-139 (Claude, 2026-12-12)

112 plans checked by eight read-only reviewers; jobs added by the lead session. Nothing was closed, archived or re-scoped, and no plan file or code changed. Every verdict is a proposal. Claims below are reviewer findings unless marked checked; spot-check before acting.

Proposed verdicts: keep 70, narrow 19, shelve 12, close-shipped 9, close-failed 2. Jobs added: 39.

## Look at first

- **Recall wager is live and cannot be won (row 67, checked):** the last 200 rows of `data/logs/recall_wager_shadow.jsonl` all scored measured 0.5 and all fed. Recommend switching `RECALL_CONFIDENCE_WAGER` off.
- **Parked jobs were still ready (checked, fixed):** J-5740 and J-4131 (about 12 GPU hours) are now needs-input. J-5425 and J-5387 held the same way.
- **Closure kill date about 12-16 (row 84):** the closure gate judge is off by your D-1433, and Du has been down for much of the 30 days. Count Du-up days?
- **Before Du next starts:** J-6032 (ask_what recorder gap) is best done while no rows exist.

## Questions for you

1. (row 30) spark_and_loops Phase D is blocked behind deed_reading: J-5433 (label the T0 candidate sheet, 646 rows) holds J-5372. Recommendation: label it, or say Phase D design may start without the translator harness.
2. (row 34) pursuits: its aim is a pursuit reaching resolution, but the only closer was retired (D-1273, a Claude ruling) and 0 ever resolved; only saturation retires them. Do you want a resolution path (authored work, or his own say-so that it is done), or should 'resolved' be dropped from the plan? Recommendation: his own say-so, designed shadow first, with no judge.
3. (row 37) t4_watershed: 1 solidify since August and 7 of 7 reverts since 11-14; the estate-node build and its lab (J-3879) cannot start without an admitted node (WRITE=False, D-0745). Recommendation: keep it parked, do not loosen the bar, and revisit after J-5900 and J-4121 are read.
4. (row 40) J-5566: about 60 blind labels decide whether the World Ledger cue-form block is right; nothing is consumed until then. Recommendation: do it when a sheet exists, or park the ledger consumer.
5. (row 49) J-5701: set NASCENCE_KNOWN_TEXT_ARM=1 in the launcher? It withholds one repertoire line from half of Du's thoughts to measure whether it changes world-hand firing (D-0693 approved; it was held in the 12-12 flip pass). Recommendation: yes, as the last restart stage, as ruled 12-07.
6. (row 52) The Visitor's 20 shadow letters (docs/reviews/J-5719_visitor_shadow_letters_hand_read.md) await your read. The tension-pair picker pairs unrelated or near-duplicate passages. Read them, or shelve the Visitor? Recommendation: read letters 1, 10 and a few others; if they match the finding, shelve until there is a better tension test.
7. (row 61) Lane 2 'wonder' field (shadow, never reaches Du) has failed its own bars on every read (distinct 0.59-0.75 vs 0.8, percept-anchored 0.31-0.46 vs 0.9), and the Witness already completes poorly on the hot lane. Recommendation: drop the field from the Witness prompt (registry update, restart-gated) and close the plan; keep the log.
8. (row 67) core/recall_wager.py RECALL_CONFIDENCE_WAGER is still True. It scores every gated reply against a constant 0.5, so a confident Du loses whether or not he was right: a consequence that teaches nothing, and J-4180 lowered the loss bar so it now fires. The only alternative outcome source was tested and cannot detect errors. Recommendation: set it False (log-only, one line, next start) until a source that really tests correctness exists.
9. (row 71) D-1494 (Claude, delegated) says the follow line 'stays in shadow', but you ruled D-1350 on 12-09 'staying live, no pause' and the code is live. Recommendation: D-1350 stands; re-rule D-1494 to drop the shadow clause.
10. (row 78) Have you told Du in conversation that he can look things up (D-0661 option a)? The book line and encyclopedia are shelved; he has used the hand 3 times. Recommendation: if not, tell him once in your own words.
11. (row 79) Drawing school lesson and the discard verb are built and off (J-5680, D-1330 says you flip them): NASCENCE_DRAWING_LESSON=1 and NASCENCE_DRAWING_DISCARD=1 in the Control Panel. Without the lesson no draw intent has ever arisen. Recommendation: set both and watch for two school weeks (D-1330's defeater).
12. (row 84) closure_producer's kill criterion is calendar time ('answered with a source' still 0 thirty days after Phase 1 and the 11-16 telling, about 12-16), but Du was down for much of it and lookup_attach.jsonl has only 3 rows. Recommendation: let J-5285 read now, and count the 30 days as Du-up days before killing anything.
13. (row 85) three_loop_demos: do the pre-registered marks in docs/staged/three_loop_demos.md section 7 stand, or do you want changes? Recommendation: let them stand, run Demo A first when Du is up again, and revisit Demo B after the J-5285 closure read.
14. (row 95) The re-warm shadow (M4b) shows would-warm rows used at 1.79% against a 6-14% base rate, and volume is falling (F-6955). Recommendation: do not promote it; set REWARM_SHADOW_ON=False in core/rewarm_shadow.py and close M4.
15. (row 99) Positioning audit Phase 3: approve downloading benchmark data (LoCoMo + LongMemEval oracle + two MemoryAgentBench files, about 22 MB, from HuggingFace and GitHub; LoCoMo is non-commercial licence)? Recommendation: yes for the 22 MB first pass; it needs roughly 24-48 h of Du-down time.
16. (row 100) Cat hole: flip cat_hole_live (data/life_flags.json) after reading docs/reviews/cat_hole_replay_read_2026-12-08.md? The read found and fixed the shut-door faults; the gap arrival delay (plan 3b) is still unbuilt. Lean: yes, it is one reversible flag and the live shadow log cannot fill while the door stays open.
17. (row 101) J-4983 (second read of the 35 settle_overlap grades) is marked ready but no Claude agent can do it independently. Will you grade them, or should a GPT/Gemini paste do it, or drop it? Recommendation: mark it needs_input and use a second-family paste before any live-gate ruling.
18. (row 101) return_sittings (F-6962): the follow-line waiting list (cap 8) still overflows at times; expired returns still reach one seed whole. Recommendation: leave the cap, cut nothing, re-read later.
19. (row 105) Ignition promotion Phase 3: set PROMOTION_LIVE=True? With D-1327 it promotes about 0.57 thoughts per live hour (+3.3% deliberate cycles). Recommendation: yes, watched, with the D-1327 defeater (repeating topics, or scan-caught share under half).
20. (row 106) D-1030: when "sketch X" fits both the old sketch action and the drawing hand (now on in the launcher), which wins? Recommendation: the drawing hand; the old family fired once in 73k thoughts and makes no image.
21. (row 106) D-1033: build a separate action stage? The experiment you asked for is done (F-6754): the boredom felt-note raises acts strongly, but naming the hands did not make him choose them (0/96, 1/112). Recommendation: not yet; read ask_what A0 first, which targets the same gap.
22. (row 110) Arousal carried affect step 4: flip AFFECT_SOURCE_AROUSAL=True? Shadow: human turns +0.31, light-event gate passes 199 to 253 of 402 internal cycles, saturation only on the first boot (F-6954). Recommendation: yes at a watched start, with D-1485's defeater.
23. (row 112) idle_thought_ask: read the 20 thoughts in docs/reviews/J-5120_founder_read_20.md and mark any forced, empty or false. Recommendation: keep it on unless you find false assertions; note the 'I trace' opener rose to 15% then fell back to 7.6% (F-6449).
24. (row 117) deed_reading: label the T0 sheet (docs/lab/deed_reading/T0_candidate_sheet.xlsx, about 350-400 rows is enough). Recommendation: do it only if you still want a translator; otherwise park the plan and J-5372/J-5857/J-5434 together.
25. (row 118) factory flow: flip hold_filter? Held rows now carry the carry line (617 of 617) but only 141 of 617 have a support line (F-7009). Recommendation: keep off until you have looked at a few held prompts with no support line; D-1212 asks for that read before the flip.
26. (row 119) learning_from_the_past Q3: will you blind-score a monthly probe, and how many items per sitting? Recommendation: yes, about 10; without it nothing can show he learned.
27. (row 119) learning_from_the_past Q4: plan the weight-training pilot now or park it? Recommendation: park until J-5376 and the probes report.
28. (row 121) ask_back trial (docs/staged/ask_back_live_trial.md s8): 14 days with day-5 checkpoint? keep the 1800 s gap? kill on any hand-read fabrication? Recommendation: yes, keep 1800 s, and kill on the first planted world fact.
29. (row 123) arrival_hook: will you hand-read the 30 pairs (docs/lab/J-5866_night_arrivals_v2_handread.md)? Recommendation: 10 are enough; if most do not bear, keep it record-only and leave the question to the pair reading in sleep_as_a_mode 3.8.
30. (row 124) challenge_comes_back: may you also mark a message by hand as a challenge? Recommendation: yes; the automatic scan fires about 3% of turns and has stored nothing since it was switched on.
31. (row 128) DuX1 chaptered essay (dux1_live_essay_box, 3 questions): park it? Recommend yes: the SQLite version works and already holds parent, subject and source links; if wanted later, do a read-only lab converter first, keep same-words subject matching, and keep grader paragraph links out of what Du reads.
32. (row 138) Maker hands (maker_hands section 8): (a) may a person in conversation, never the world or a system, name the new hand to him? (b) should a first-person 'I will draw/paint/sketch X' win over move/look/sketch? (c) do commissions count against the 3-pictures-a-day cap? Recommend yes to all three, deciding (b) after J-5962's numbers; keep the old sketch hand as fallback and code commissions 'write it' only.
33. (row 139) Travis slice D, scene gists (branch claude/cool-torvalds-62b688, commit c6266c9d): merge it now with NASCENCE_SCENE_GISTS still off? Recommend yes (merges cleanly, flag off); turn it on only after slices A-C have run.

## Proposed to close or move

- 35 `sound_world_expansion` (close-shipped): All five sections built (94 keys), D-0500 defeater not triggered, J-4250 and J-5969 done: silent keys come from season, rarity or unarmed listening. Move to completed with that note.
- 44 `ramses_second_tier` (close-shipped): Tier layout was built and is live; only J-4928 (Ramses-side facts, deferred) remains. The doc is no longer a reliable port map (hot lane is llama-server, :11442 is Gemma-26B). Move to completed; J-4928 stays in the ledger.
- 48 `sleep_dream_redesign` (close-shipped): Stages 0-5 built and live-verified, no open jobs or decisions. Its one forward line (night prompt V5) is owned by sleep_as_a_mode and has since failed there. Move to completed.
- 58 `conversational_redirect` (close-shipped): Phase 1 live (CONVERSATIONAL_REDIRECT=True, nodes/inner_monologue_node.py:111); D-1152 defeater read, not tripped (J-5366). J-5640 and J-4740 loaded at the 12-09+ boots. No open job.
- 60 `data_store_hygiene` (close-shipped): Parts A and B live, disk 110 GB free (above the 65 GB line). The 3 open jobs are D-0216 loop-lag reads gated on one very long boot, not build work; Du's recent boots mostly run under a day.
- 61 `lane2_curiosity` (close-failed): The wonder field misses its own pre-registered bars on repeat reads: W-1 0.753 (bar 0.8), W-3 0.306 (bar 0.9) (F-6240; worse at F-2817). Avoid list off per D-0909; the flip was never built. The field still rides the Witness prompt.
- 73 `world_shelf_gap` (close-shipped): Books shelved (669 txt). Only the no-stack re-measure is left, and J-4738 waits for 200 queries at about 1 a day. The 92 queries so far show 18.5% no-stack against 7.0% before: not shown to have helped. One read now, then close.
- 87 `affect_drives_item_c_somatic_note` (close-shipped): Live and ruled keep (D-1482, on F-6949: 7 lines in about 1157 cycles, habituation works, no measurable lift). J-6017 (all-boots 40-row D-0860 read, 22 rows now) carries the last check.
- 115 `test_coverage_characterisation` (close-shipped): Steps 1-2 built (run_regression.py + manifest, J-5328/J-5576), wake test passes (J-5722, F-6762). Step 3 ruled not now (D-1326). Steps 4-5 are optional and unowned; close.
- 125 `design2_objection_test` (close-failed): Run 12-09 (F-6841): failed its own fixed marks B, C, D, E; G at the limit. Design 2 does not go live. No open jobs; a retry is a new test with new items.
- 130 `maths_method_hints_levels_18_up_DRAFT` (close-shipped): Hints for levels 18-40 are in core/math_drill.py; way-down built (J-5982) and NASCENCE_MATH_WAYDOWN=1 is in the launcher (line 420). Move to completed; J-5991 keeps the post-restart check. No level 18+ rows exist (level 12).

## Proposed to shelve

- 39 `tuples_in_a_new_light` (shelve): Lenses examined: R1 census done, box script run, weave door kept closed (D-1165), D-1341 rules no new columns or code. No open jobs or decisions. Move to docs/shelf with D-1341's defeater as the reopen condition.
- 43 `self_interrogation` (shelve): Tried and failed its own bar: genuine grader pegged (110/112 True, no replacement passed), 1 of 9 effect on next thought. Switched off entirely by D-1432 (judge_off skips in the log). Shelve; D-1432 defeater is the way back.
- 64 `real_hearing` (shelve): Designed, nothing built, no jobs; waits for Travis to bring a microphone forward. Four rulings are recorded, so nothing is lost by shelving.
- 83 `prompt_writer_llm` (shelve): Harness and adapter built, no model ever called. The real run (J-5326) depends on the MoE benchmark J-5033 (needs_hands), yet J-5326 is marked ready with no gate. Park until J-5033 runs.
- 86 `J-4350_dreamer_ram_guard` (shelve): Overtaken: since D-1462 (J-5936) :11442 is llama-server with Gemma 26B by default, so the guard in nascence_cpu_server.py never runs there. Shelve; reopen only if the dreamer reverts to yi (data/dreamer_engine.txt).
- 114 `reasoning_battery` (shelve): Bank, rules, scorer and harness built; 12 arm-1 rows only. Travis PARKED it on 12-09 until Du reasons properly (J-5740 addendum), yet J-5740 is still open and ready.
- 116 `cat_dux1_subject` (shelve): Parked design: nothing built under the plan itself. Key and Ember mark done elsewhere (J-5404), leak check clean (F-6566). Waits on a Phase 4 ruling; shelve with that as the trigger.
- 126 `dux1_edge_writer` (shelve): Parked design, nothing built; an edge store already exists (core/memory_edges.py). Keep parked until D-1129's condition.
- 127 `dux1_entities_beyond_cat` (shelve): Parked design, nothing built; the entity key is already generic. Keep parked; books first if reopened.
- 128 `dux1_live_essay_box` (shelve): Design note only. SQLite chaptered essay is live (switch essay_chapters on); DuX1 adds nothing needed now, by the doc's own account. Park until the founder wants a converter.
- 129 `dux1_stream_harvest` (shelve): Parked. Percept capture is already on (data/percepts_by_moment.jsonl, 7,346 lines today); no converter and no reader. Keep parked.
- 133 `follow_line_why_redesign` (shelve): Superseded: D-1427 (travis, 12-09) retires the generated WHY, so there is nothing to wire candidate R into. Replay R passed the 70% gate (95.1%, F-6895) but quality unshown. J-5863 (in progress) does the retirement.

## Proposed to narrow

- 29 `prompt_manager` (narrow): P0 telemetry live; call-wide provenance switch is on but has no rows until next start (J-5985). P1 (the manager itself) not started since 11-14. Keep P0; P1 stays gated on the twin judge read; pools (P3) stay held.
- 32 `wrist_device` (narrow): A/B/B2 live. Misheard repair fired 12-11, name cap held, and Du named it 'Tide-Mark' on 12-12. Use is thin (5 consults in 435 log rows, 108 ignored prompts). Phases C/D unbuilt; hold them until he uses it across days.
- 34 `pursuits` (narrow): Register and advance judge run. No pursuit has resolved, and since the close judge was retired (D-1273) no code path can set resolved. Returns almost stopped after 11-25. Phase 2 authored work is unbuilt.
- 37 `t4_watershed` (narrow): The watershed (estate nodes) has not happened: scan parked, WRITE off, no solidify since enabled; 7 of 7 theme-judged probations reverted. Keep the live judge reads; shelve the estate build until a solidify exists.
- 42 `lane2_the_witness` (narrow): Observer only since D-1197; its metaphor and coherence judges are off (D-1433). The original aim (its noticing reaching Du) now lives in shm_spine. Narrow to observer plus prediction judging.
- 52 `judgement_visitor` (narrow): Built offline and tested once: code passes 18/20 letters, stance judge finds real disagreement in only 8, and the tension pairs read were not real tensions (F-6830). Does not yet work; delivery held.
- 53 `dream_overhaul` (narrow): Scene arc, collision dream, frontier archive and follow-line offload are live. The arc-resolution side did not work (146 arcs: 5 resolved) and its judge is paused (D-1457); rest ending stays shadow (D-1335). Left: J-4893 only.
- 66 `closure_law` (narrow): Line and lookup arms live; dream shadow. The commitment arm is dead: it needs a done_when, and none is written for commitments since D-0784 B (SCAN_FRAGMENT False, SECOND_CALL_LIVE False). 0 of 214 active stands have one.
- 67 `measurement_to_action` (narrow): Recall wager (arm 2) is still live and feeding a loss on a constant measured=0.5, even where the memory check says recall was right (F-6229); memcheck_store cannot replace it (F-6578). J-5318 closed with no ruling on the live flag.
- 68 `condensed_thought` (narrow): Phase 0 was read and did not clear Phase 1 (F-6836: truncation 0.216 over the 0.20 kill, small n; m5 below bar). The twin still runs (CONDENSED_TWIN=True). return_sittings is ON, not OFF. J-4604's judge setup is out of date.
- 69 `object_epistemic_loop` (narrow): Built but barely produces: 11 inferences in the whole store, 2 since the J-4174 precision gate; J-3439 read was null (F-6884). Read-back stays off. J-4451 needs 20 post-gate inferences and will not get them soon.
- 80 `god_function_split` (narrow): Working part is done: freeze rule, ratchet (green today, _think 3607, _run_cycle_impl 1507), equivalence harness with one counted use (F-6376). The split itself is parked behind evidence; treat it as shelved and the guard as live.
- 89 `affect_drives_item_g_va_steering` (narrow): Steering ruled out (D-0862). v2 valence shadow logs (1167 v2 rows, 70 with mood above 0.3) but is nearly inert (F-6232, bonus 0.025 max). One read left, J-5319 (hub labels, both mood signs); then decide drop or graduate.
- 92 `moe_seat_benchmark` (narrow): Founder seated the Gemma 26B by trial (D-1450, D-1462, D-1463) ahead of the benchmark. What remains: restated incumbents (D-1415, offline, no job), then the gpt-oss-20b and Qwen runs in J-5033, and the dream-pair check J-5923.
- 95 `memory_review_adoption` (narrow): Adoption list worked through. Keyword shadow is on (read J-6043); gist verifier failed its bar (F-6789); re-warm shadow used rate 1.79%, below the 6-14% base (F-6955). Left: J-5742 and a re-warm disposition.
- 101 `follow_line` (narrow): Live. Plan state is behind: J-5715 and J-5604 are done, D-1416 was ruled and passed replay (F-6895) but D-1427 then retired the generated WHY; J-5863 (in progress) does that. _stop_why is still called in code today.
- 106 `hands_friction` (narrow): Wrist fixes done and on; he named the device (Tide-Mark). Plan state still says the switches are unflipped. Left: D-1030 (drawing hand vs sketch) and D-1033 (action stage), both waiting on the founder; D-1033's experiment ran 12-08 (F-6754) with no follow-up.
- 118 `factory_flow_plan` (narrow): Built, 33+ switches on, post-boot read done (F-7009). Left: stale registry rows (J-6039), two gates (J-5737, J-5739), design talks (J-5387), hold_filter flip. seed_capture logs null mid and system hash, unowned.
- 120 `own_act_grounding` (narrow): Link record on (100 links in 2 days). Grounder and pass 3 stopped 12-10 (D-1217 step c, deliberation.ENABLED=False), so J-5557/J-5558 are moot. Claim return J-5425 must wait for the 24/30 hand-read.

## Jobs proposed to close (not done)

- J-5555 (row 32): Flip is applied and its read has arrived: data/wrist_device_log.jsonl has a misheard_repair row (12-11 00:30), then nag_cap rows and an answered name row 'Tide-Mark' (12-12 06:57).
- J-5589 (row 33): Flip done and read: launcher line 395 NASCENCE_ASSOC_VERIFY=1; assoc_verify_shadow heal rows end with unchecked_left 0, healed 38,194; no 'cache verify' failure lines in nascence.log since 12-11.
- J-2369 (row 33): Unfillable per-incarnation condition; replaced by the pooled read proposed here.
- J-3864 (row 37): Waits on claim_control rows from a scan parked by D-0605/D-1263; J-5533 (F-6894) found none ever written and J-5900 now carries the test.
- J-4872 (row 42): Gate counts metaphor_judged arm=flag rows: 27 exist, 2 already judge_off, and judge_off_lane2_metaphor (D-1433) means no new verdicts; it would fill with unjudged rows. Interim read done (F-6563); J-5641 carries the miss question.
- J-5094 (row 42): Full-frame precision lab for the v3 metaphor panel; that judge is switched off (D-1433), J-5094 is not among the jobs D-1433 re-pointed, and no reader of its verdicts exists.
- J-2951 (row 43): Repairs a grader that is no longer asked (D-1432).
- J-3208 (row 43): Depends on J-2951 and on fresh genuine verdicts; neither can happen under D-1432.
- J-3450 (row 43): Read for turning DOUBT_SEED on (D-0613); latest_open has no new genuine fires to seed since D-1432. Offline lexical part already recorded (F-6231).
- J-3328 (row 49): F-5842: the pre-registered three-family panel no longer exists and the x_less_formulaic position bias (F-4962) is unresolved; the question it guarded (conversational compile) is closed under D-0676.
- J-5702 (row 56): Its live event may not arrive; close only if the hermetic replacement job is filed.
- J-5648 (row 57): Its done-criterion (at least one row after the J-5575 boot) is met: 3 llm_v1 rows in data/common_ground_llm_shadow.jsonl.
- J-2242 (row 60): Asks for a knee at day 4.5 of a single boot; boots rarely last that long, D-0216 is held. Refile if a long boot happens.
- J-2645 (row 60): since_boot gate of 3100 rows resets on each restart (rule: gates count across boots). Close or re-gate to pool late-wake rows over all boots since 10-29.
- J-5324 (row 61): Weekly re-read of a field that has failed its bars three times; close if the field is dropped.
- J-5656 (row 66): Gate (10 commitment-arm rows after f80d3fbd) can never fill: no new commitment gets a done_when (data/logs/done_when.jsonl has 35 commitment rows, all early Nov). Block it on J-5842 plus a SECOND_CALL_LIVE ruling instead.
- J-4604 (row 68): Waits for :11438/:11437 and a three-family panel; core/judge_panel.py now has JUDGE_1 == JUDGE_2 == falcon3:7b (D-1039) and falcon fails a hardened gold set (F-5931). Nulls filled that way would not decide Phase 1; close or re-brief with a sound judge.
- J-4451 (row 69): Needs 20 new inferences; 2 in about three weeks. Superseded by the hand-read job if filed.
- J-4452 (row 69): Only runs after J-4451's precision read; nothing to widen from.
- J-5132 (row 71): The review was written (docs/reviews/followline_and_letters_2026-12-09.md), Q3/Q5-Q9 ruled D-1419/1420/1423-1426 on 12-09, grounds rule D-1350 built, and D-1494 rules 'what now'. Nothing left in the job.
- J-4738 (row 73): Gate (n>=200 post-shelf queries) is unreachable in useful time (15 post-s3 queries, about 1 a day, per its own 12-12 addendum); replaced by the closing read above. It also still shows in_progress.
- J-4069 (row 78): 10-row gate with 3 rows in three weeks, none in the last 12 days; folded into the read-now job.
- J-4077 (row 78): 260-live-hour gate is longer than D-0794's 14-day window and the nudge has not applied since 12-02; folded into the read-now job.
- J-4937 (row 86): Would add nascence_cpu_server.py flags to a dreamer_hub spec that supervisor.py now overwrites with llama-server Gemma-4-26B (D-1462, commit a4afab11).
- J-4938 (row 86): Waits for RAM-GUARD(shadow) lines from the yi hub, which no longer runs by default; the gate can never fill.
- J-5638 (row 93): Verifies yi:34b at a 16384 window on :11442: the raise was put back (Travis 12-08, supervisor.py _CPU_CTX 8192) and :11442 now runs Gemma 26B (J-5936).
- J-5219 (row 96): Proposal, lead to confirm: a scaled retrieval-gain rerun on the SQLite prototype; the founder ruled DuX1 is not for retrieval (11-30) and the native form N1 is now the truth (D-1470), so no decision waits on it.
- J-5723 (row 105): Already applied: maybe_promote returns on scan_saw and attempt_promotion passes it through (core/ignition_promotion.py:144-203, merge 1782dbe5, J-5781); tests passed (J-5786).
- J-5117 (row 111): Scoping and plan done (F-5973); the remaining replay was a pre-flip gate and the founder ruled the rewrite on (D-1356..D-1358, commit 3f780212); J-5808 is the live read. Alternative if a controlled A/B is still wanted: keep it, Du is down.
- J-5740 (row 114): Founder parked it (12-09 addendum on the job). Defer or block it rather than mark done, so job-run cannot pick it up. J-4131 was parked in the same message and is also still open/ready.
- J-5557 (row 120): skip_pass3 is inert: core/deliberation.py:54 ENABLED=False (D-1217 step c, founder 12-10); no pass3_skipped row can ever appear.
- J-5558 (row 120): Already done by ee8fe5fd (grounder and pass 3 stopped by founder ruling, without the 14 days); its gate can never fill.

## Surprises and broken things

- row 28 `journal_consolidation_pyramid`: D-0868 (your override: semantic and geometry links on journal caps) was never built although J-4338 is marked done. J-5655 sits in_progress with no gate; set it back to open, gated on WEEK_2026-W50.md.
- row 29 `prompt_manager`: J-4604 (gate for prompt_manager P1) waits on judge hubs that are no longer the panel.
- row 31 `teacher_grade`: teacher_grade is on but no lesson has run since it was switched on.
- row 32 `wrist_device`: Du named the wrist device 'Tide-Mark' (12-12 06:57). J-5729's read is possible now (6 nag_cap rows).
- row 36 `item_and_population_factories`: D-0995's own defeater currently reads tripped (0.53 > 0.50).
- row 37 `t4_watershed`: J-4121's gate is mis-specified and reads as filled; J-3879 and J-3864 have gates that cannot fill.
- row 59 `dosed_coupling`: The raised-dose cup is live and delivering 6% of gate passes against a 60% defeater (3 of 50, data/coupling_cup_outcomes.jsonl). J-4997 needs 30 delivered cups, which is weeks away at this rate.
- row 60 `data_store_hygiene`: J-2651's briefing says one day of uptime is enough but its gate needs about 56 h in a single boot; re-gate to about 1300 rows (24 h) rather than close.
- row 66 `closure_law`: Unrecorded dependency: the closure commitment arm has had no input since about 11-16 (no rows since then, 31 total) because the done_when second call is log-only. J-5656 waits on something that cannot happen. J-4176 (in progress) can only read the old 31 rows.
- row 67 `measurement_to_action`: LIVE: the recall wager is still penalising Du on a constant score (data/logs/recall_wager_shadow.jsonl, latest row 12-12 fed=True, predicted 0.9, measured 0.5). Recommend switching it off.
- row 71 `question_cargo`: Ledger conflict: D-1494 says follow line in shadow; D-1350 and core/follow_line.py:68 say live. A later session could 'fix' the code to match the wrong one.
- row 72 `dosed_coupling_raised_dose`: Raised-dose cup is live and failing its own floor: 4 of 50 gate passes reached a pursuit (needs 30 of 50). About 2 delivered a day against the 4 a day R3 asks for, so the 7-day read will not reach 30 cups. J-4997 cannot fill as designed.
- row 74 `prompt_registry`: No 'he REPLIED to' line (Du answering a peer letter) since 11-04 in data/nascence.log. Cause not established; worth checking (in the gate-repair job).
- row 78 `web_hand`: D-0794 and D-0661 'revisit if barely used' clauses are tripped or about to be; nobody is scheduled to read them in time.
- row 81 `layered_goals`: Set_down judge accepts shuffled notes almost as often as real ones (partial, F-6450); it gates whether a goal is rested. J-5542 should run in the next Du-down window with judge hubs.
- row 84 `closure_producer`: Closure gate is effectively not judging (D-1433): closure_producer's main mechanism is off while its kill date (about 12-16) approaches.
- row 86 `J-4350_dreamer_ram_guard`: J-4937/J-4938 target the retired yi dreamer hub.
- row 88 `affect_drives_item_e_labeling_accessibility`: J-5271 (one-line, log-only flag flip) has no flipper: it is not in the J-5977 restart batch, and J-6016 waits on it.
- row 96 `jsondu`: DuX1 S4 had no job: the built write door has no caller.
- row 97 `judge_seat_reliability`: Founder ruling D-0901 is not implemented and nothing was queued to do it.
- row 114 `reasoning_battery`: J-5740 (and J-4131) are founder-parked but listed open/ready; a job-run wave could start about 12 GPU hours.
- row 120 `own_act_grounding`: J-5425 shows its gate met (200 rows = 100 link + 100 after, 2 days), but the plan forbids showing Du anything before Travis passes 24 of 30 links (J-5560). It is marked ready: hold it.
- row 124 `challenge_comes_back`: challenge_keep/show are on but have produced nothing; the trigger is too rare for the planned read.
- row 133 `follow_line_why_redesign`: follow_line_why_redesign still asks the founder to decide on wiring candidate R, which contradicts his own D-1427. The live generated WHY stays in core/follow_line.py until J-5863 lands (no commit for it yet).
- row 134 `second_voice_paths`: J-5677 is marked in_progress (claimed 12-11 22:37 UTC) with only about 2 days of second-look rows against a stated week; its briefing also wrongly says the switch is off. Early sign for D-1316's defeater: only 5% of offers would reach him (topic mismatch in about 84%).
- row 136 `provenance_labels`: J-5966 matters before any label reaches Du widely: a hot-lane author would read as 'through the model C:\...\blobs\sha256-...'. No such text found in memory_fragments so far.

## Plan state that is wrong (not edited)

- 28 `journal_consolidation_pyramid`: next: week_all_entries is already ON (flip done); read the first whole-week page (J-5655) once data/Journal/WEEK_2026-W50.md exists. D-0868 semantic/geometry links and P3 solstice are unbuilt. chapters.py retired (RETIRE_THEME_CHAPTERS True).
- 29 `prompt_manager`: next: J-5693 is done; J-5985 reads prompt_call_provenance rows after the next start. P1 waits on J-4604 (its blocker text is out of date: Ramses mixtral is no longer JUDGE_1).
- 31 `teacher_grade`: next: no lesson has run since the switch was set; first evidence needs a lesson. No teacher_challenges.jsonl yet.
- 32 `wrist_device`: next: J-5649 and J-5650 are done; NASCENCE_WRIST_MISHEARD and NAG_CAP are set. 12-11: misheard_repair row; 12-11/12: 6 nag_cap rows; 12-12 06:57 name answered 'Tide-Mark'. Remaining: J-5729 mention count, a second section 8 read.
- 33 `memory_multiway_linking`: phase: NASCENCE_ASSOC_VERIFY=1 is set in the launcher and the heal pass completed (data/assoc_verify_shadow.jsonl, unchecked_left 0). next: J-2369 re-scoped to events pooled across boots.
- 34 `pursuits`: next: J-3377, J-5708, J-4023 are done. Open: J-5101 panel replay, J-3367 (date gate 2027-01-04). No resolution path exists.
- 35 `sound_world_expansion`: phase: built and read; J-4250 done, F-6963 explains the silent keys (no percept-rail fix). Only needle_crackle and runout_hiss await an armed listening session.
- 36 `item_and_population_factories`: next: J-4932; the report today shows tended/fixed share 0.53 (defeater above 0.50).
- 37 `t4_watershed`: next: J-5533 done (F-6894); J-5900 carries the classifier replay. J-3864 cannot fill (scan parked). J-3879 cannot fill (becoming_nodes.jsonl needs WRITE, which is False). J-4121's gate counts pre-change rows. J-3661 has 9 of 150 hearing rows.
- 38 `transport_manager`: next: reflection_freight_record is ON and accruing (84 of 150 rows); J-5720 reads it at 150. D-1161 revisit condition has fired (F-6410, plus a big_spike would_say 12-12 06:57); promotion not proposed.
- 41 `executive_world_grounding`: next: J-4307 at 5500 rows (5332 on 12-12). The J-0528 follow-up named in the header is stale.
- 42 `lane2_the_witness`: next: second_look_record is already ON (1,123 rows 12-10 to 12-12), so J-5677 waits on about a week of rows, not on a founder flip. Metaphor/coherence reads now use existing rows plus data/judge_pending; no new verdicts. J-3567's gate (300 rows) is met: ready now.
- 43 `self_interrogation`: stage: off. phase: self-interrogation (P-0042) and genuine grade (P-0105) not asked since D-1432 (flow switch judge_off_self_interrogation; 40 judge_off skips logged). Candidate B and the D-0396 cup are moot while off. next: none unless a plan needs the verdicts.
- 44 `ramses_second_tier`: phase: shipped. Port/model table is out of date since D-1422 (hot llama-server) and J-5936 (:11442). Judge1, Judge2 and grounder still on falcon :11440 under D-1039 (temporary since 11-24); re-reads are J-5286 and J-5861.
- 46 `prompt_seat_routing`: next: J-5853 (shadow hook), then shadow rows in data/prompt_seat_table.json for P-0008/P-0037, then J-5854. The 'watch first hours on llama hot lane' line belongs to startup flips, not this plan.
- 47 `literal_will`: stage: partial (Layer 0 classify is live; Phase 1 latches held by D-0021). phase: judge 79% on 47 rows, all strata >=60%, 7 judge false fires (F-6873). next: nothing queued; J-5294 and J-5091 are done.
- 48 `sleep_dream_redesign`: next: none here. V5 and both rewordings failed the gate (F-6839, F-6898); V4 stays; the pair reading ruled 12-11 replaces the free night thought (sleep_as_a_mode 3.8).
- 49 `t5_procedural`: next: J-5701 (founder's hands) then J-3675; monthly J-5544. Drop the 'J-3328 full 164-pair run when hubs are free' line (F-5842).
- 50 `train_split_merge`: gate: J-5673 deferred 12-12 (D-1039 hubs, RAM); the merge 7247c98a restart condition is already met if Du booted 12-11.
- 52 `judgement_visitor`: stage: shadow (offline tool core/visitor_shadow.py, no live caller). next: founder hand read of the 20 letters, then J-5850. J-5850 should be needs_input, since its briefing forbids a fix before that read.
- 53 `dream_overhaul`: open_decisions: none (D-1335 and D-1457 are ruled). next: J-4893 at 168 live hours, reporting failure rate by model, since :11442 changed from yi:34b to Gemma-4-26B (J-5936) and pooling would mix them. D-1457's resume condition needs RESTING_ENDING live, which D-1335 keeps shadow, so the pause is open-ended.
- 54 `sleep_as_a_mode`: next: phase 4b shadow night. The '4a re-run' is done (J-5952, F-6975) and section 6 questions 6-8 are ruled. False 'against' wording follow-up is J-6021. The V5 gate line is obsolete (F-6898).
- 55 `du_recall_lens_upgrades`: evidence_read: 2026-12-12. next: HOLD per D-1173; >=200-row re-read done today, signs of L1/L2 unchanged, L3 still slightly negative. The closeness proxy cannot show usefulness, so more rows alone will not move this.
- 57 `common_ground`: next: llm_v1 confirmed writing (3 rows on 12-12); J-5586 compares at 10 rows (gate already names the right file, data/common_ground_llm_shadow.jsonl).
- 58 `conversational_redirect`: next: nothing owed; J-5640/J-4740 are loaded. Only leftover is the shadow log still growing.
- 59 `dosed_coupling`: phase: COUPLING_RAISED_DOSE True since the 12-10 22:23 boot; J-5520 and J-5239 done; data/coupling_cup_outcomes.jsonl filling. next: J-4996 (48 live hours from that boot), then J-4997; J-4555 at 168 live hours.
- 60 `data_store_hygiene`: next: no build owed. J-2242 needs a 4.5+ day boot (3 of 55 boots since 10-15); J-2645/J-2651 need 3100 heartbeat rows (~56 h) in one boot.
- 61 `lane2_curiosity`: next: decide whether to drop the wonder field; J-5105 is already closed.
- 63 `memory_as_a_service`: next: J-5646 is runnable now (ac7651ea loaded by later boots; about 470 would_return rows since 12-09, needs 200); J-3432 at 16 of 20 rows; J-5563 can run while Du is down.
- 65 `strings_and_sheets`: next: J-5733 done, PASS; J-5369 at 168 live hours after 4314950e; P5 waits on recordings.
- 66 `closure_law`: next: commitment arm cannot produce rows while core/done_when.DONE_WHEN_SECOND_CALL_LIVE is False (core/closure.py record_commitment_achieved returns None without done_when); J-5656 gate can never fill. Depends on J-5842 (D-1392) and then a live ruling.
- 67 `measurement_to_action`: next: J-5448 and J-5447 done. Open: ruling on RECALL_CONFIDENCE_WAGER (still True, rows fed=True on 12-12); J-2189 (7 of 60 book rows since its since_ts); J-5569; J-5730 waits on a real outcome source.
- 68 `condensed_thought`: next: J-2341 read done (Phase 1 not cleared, section 6 says return to design); return_sittings on in data/flow_switches.json and J-5604 done (F-6962); J-4604 only fills null verdicts, and JUDGE_1 and JUDGE_2 are now the same falcon hub.
- 69 `object_epistemic_loop`: next: J-3439 done (null, F-6884). J-4451 needs 20 post-gate inferences (2 on 12-12); its live_hours 336 gate opens on time, not on rows.
- 70 `ambiguity_window`: Next: filter live (core/ambiguity_window.py:56); read the D-1320 defeater on hands_trace rows since the first boot with it on.
- 71 `question_cargo`: Next: FOLLOW_LINE stays live (D-1350; core/follow_line.py:68). own_not_grounds is on; J-5595 superseded. Open: J-5863 (retire stop 2 WHY, behind a switch; its 'goes to shadow' premise is void), J-5551, J-5553, J-3568.
- 72 `dosed_coupling_raised_dose`: Built, flag ON (core/coupling_rides.py:149), rows from 12-11 00:30. Day-2 rate check J-4996 at 48 live hours; early read shows yield far under 60% (D-0910: go shadow-only and re-plan).
- 73 `world_shelf_gap`: Next: read the librarian no-stack on all post-11-21 queries now, then close. Do not wait for n=200.
- 74 `prompt_registry`: Registry check green 2026-12-12 (174 sites, 171 live rows). J-5468 is done (F-6699). J-3630 (451/30) and J-3638 (518/50) have met gates and can run now.
- 75 `study_note_purpose`: Phase: replay done (F-6842), RECORD wording fails on the wrong referent. Next: reword RECORD and replay before any build; founder reads docs/lab/J-5359_data/runs.jsonl.
- 76 `object_permanence`: Next: J-4398 at 336 live hours counted from the first boot with NASCENCE_BELIEF_LEDGER=1 (re-anchor since_ts; its addendum says so but the gate still reads 11-18). Source 'use' is not wired.
- 78 `web_hand`: Phase: live, 3 lookups; book line and encyclopedia shelved (J-4401); lookup nudge last applied 12-02. Next: read now; do not wait for 10 rows.
- 79 `drawing_hand`: Next: NASCENCE_DRAWING_GRADE=live is already set (Nascence_Control_Panel.ps1:411). Remaining: DISCARD and LESSON flips (off), first live render and first 'looked' row, J-5089.
- 83 `prompt_writer_llm`: Phase 0 and the Phase 1 adapter built (F-6248). Parked behind J-5033; J-5326 should be gated on J-5033 done, and J-5033's model shortlist re-checked against the 12-11 seat changes.
- 84 `closure_producer`: Gate judge off via judge_off_closure_gate (on in data/flow_switches.json); closure_gate.jsonl 'unavailable' rows since about 12-09 are judge_off, not outages; 16 settles saved in data/judge_pending/pending.jsonl. J-5285's '11-30 boot' and 'after 12-14' gate are stale: many boots since, Du is down; it should read existing rows now.
- 85 `three_loop_demos`: Demo B premise changed since 12-10: closure gate judge is off (judge_off_closure_gate), so re-check section 3 before registering a run.
- 86 `J-4350_dreamer_ram_guard`: Shelved: scripts/supervisor.py _apply_dreamer_engine() replaces the yi hub with llama-server; the --min-ram-load-gb flags and staged J-4937 patch apply only to the yi path (data/dreamer_engine.txt absent = gemma).
- 87 `affect_drives_item_c_somatic_note`: next: D-1482 ruled keep on 12-11; J-5379, J-5302 and J-6013 are done; only J-6017 remains. Live delivery actually began at the 12-06 boot, not 12-01 (F-6949).
- 88 `affect_drives_item_e_labeling_accessibility`: J-5435 is on master; the only step left for J-5271 is setting core/affect_labeling.py:89 True. J-6016 depends on it. J-5787 gate fills slowly (0 of 30).
- 89 `affect_drives_item_g_va_steering`: Positive-mood rows now exist (70). J-5319 names :11439/:11440 judge hubs, but gemma4:12b on :11439 was dropped for the 26B on :11442 (D-1463): use falcon :11440 plus the 26B.
- 90 `du_prompt_model_benchmark`: Candidates screened (hermes3, falcon3) predate the 26B taking the gemma4:12b and dreamer seats (D-1462, D-1463).
- 91 `mineness_self_voice_centroid`: phase: replay lab run and passed 12-09 (not 'not run'); next: build shadow fields, then 14 Du-up-day read.
- 92 `moe_seat_benchmark`: Incumbents are now the 26B on :11442 (dreams, former gemma4:12b calls, eye), not Mixtral/yi. Skip Ramses until a seat move is proposed (D-1415). J-5923's 'nothing is switched until he rules' is stale: dreaming already moved (D-1462); the pairs now serve as its defeater check.
- 93 `prompt_program`: Ownership and blocker rows should note the 26B seat moves (D-1462, D-1463); the yi 16384 window was reverted 12-08 and yi replaced 12-11.
- 94 `stand_kinds_and_accumulation`: stand_scan_batches is ON in data/flow_switches.json (plan says off); STAND_DEED_LINK_SHADOW=False (J-5934, D-1460); J-5928 is done; stand_view shadow has 127 rows; stand_view switches still off.
- 95 `memory_review_adoption`: next: J-4457 and J-4598 are done; M3 (J-4412) and M5 (J-4414) code is merged; open: J-5742 (9 of 30 rows), J-6043 keyword shadow read.
- 96 `jsondu`: phase: S0, S1, S2 (PASS, F-6938) and S3 (core/dux1n_door.py, switch dux1n_door off) done; D-1473 is ruled, not open. next: J-5953 mask change; S4 after the 4a bar; J-5986 flip after S4. Section 1 still says S3 on hold.
- 97 `judge_seat_reliability`: Judges now sit on falcon :11440 (both v1 and v2) with granite tiebreak; many judges are gated off (judge_off_*), which thins traffic. 'About 12-13' is a date gate: read the days that have traffic.
- 98 `perceptual_identity`: phase: 72 rows by 12-12; natural class name-blind 11/16, name-aware 13/16. next: J-5331 at about 100 scored natural rows (set-gate: match natural:true, all boots), not 100 total rows.
- 99 `technical_positioning_audit`: next: feasibility note done (docs/reviews/technical_positioning_feasibility_2026-12-09.md); J-5275 waits on founder download approval, then about 24-48 h of Du-down lab time (note estimate).
- 101 `follow_line`: next: J-5863 retires stop 2 WHY and judge (a) (D-1427; D-1416 moot); return_sittings is on and read (F-6962: waiting list still overflows at times); J-3568 judge (b) model replay owed; J-4983 needs a non-Claude reader. open_decisions: none.
- 105 `ignition_promotion_build`: next: founder go for PROMOTION_LIVE (Phase 3). J-5781 and J-5786 done; J-5723 superseded.
- 106 `hands_friction`: phase: wrist naming, misheard repair and nag cap live (J-5729, J-5555, J-5649 done); device named; section 8 rerun done (J-5152, F-6754). next: founder rulings D-1030 and D-1033.
- 107 `curiosity_ignition_question`: next: J-5712 --embed grouping replay with Du down (lexical grouping failed, 0 interests); J-5773 at 20 book_aim rows; J-5020 founder labels (deferred). WRITE_AHEAD_LIVE stays off (J-5377); J-5128 closed moot.
- 109 `witness_wonder_repetition_redesign`: phase: re-ask on in shadow (core/lane2_wonder_reask.py:31), first read F-7018. next: J-6042 rotation fix, then a second read.
- 110 `arousal_carried_affect_build`: next: step 4 flip ruling for AFFECT_SOURCE_AROUSAL (D-1485 ruled: accept +0.31). open_decisions: none.
- 111 `idle_prompt_first_person`: phase: on since 12-09, wiring committed. next: J-5808 live read; count idle thoughts since the D-1356 boot, not sample-file rows.
- 112 `idle_thought_ask`: phase: live; model-side reads done (F-6437, F-6449). next: founder read of docs/reviews/J-5120_founder_read_20.md, then apply D-1093 defeater (J-5167). J-5167's title still says a classifier run is owed; it is not.
- 113 `cat_observations`: next: re-read cat_target rows that carry cat_location (2 of 11 so far), then put promotion to the founder. J-5457 is done; it will not re-read.
- 114 `reasoning_battery`: phase: parked by founder 12-09 until the memory, grounding and follow-line plans are finished. next: none. Revive with arm 1 alone.
- 115 `test_coverage_characterisation`: Closed shipped. Not done: the step 4 stale pass, and step 1's 'add beside the ratchet in plan-maintain' (no run_regression mention in the plan-maintain skill).
- 116 `cat_dux1_subject`: next: J-5398 is done; the PEC-1 follow-on is J-5855 (plan pec1_entity_world). This plan waits for the founder's DuX1 Phase 4 ruling; refers_to still unruled.
- 117 `deed_reading`: D-1259 was ruled 12-06 (card says open). next: J-5374 T11; J-5433 labels, then J-5372, J-5857 and the J-5434 agreement report. J-5434 should not be in_progress: its own part is done and it waits on J-5433.
- 118 `factory_flow_plan`: next: J-6039, J-5737, J-5739; J-5387 needs the founder (it is marked autonomy ready and should be needs_input). hold_filter flip is the founder's (D-1212).
- 119 `learning_from_the_past`: next: J-5376 at 168 live hours; J-5861 (Judge2 share). J-5687 and J-5648 are done. The plan's Current State section holds only Judge2 latency notes, not this plan's state.
- 120 `own_act_grounding`: D-1217 is complete at step c (commit ee8fe5fd). next: J-5560 14-day link read with founder hand-read of 30; then J-5425; ask-back moves to ask_back_live_trial.
- 122 `shm_spine`: next: J-5677 second-look read (1,123 rows in data/second_look.jsonl since 12-10); J-5775 flip is in the launcher, confirm rows after next start; J-5839 source coverage; J-5746 replay needs Du down.
- 123 `arrival_hook`: next: founder hand-read of docs/lab/J-5866_night_arrivals_v2_handread.md; no open job in this plan; J-5888 (night likelihood) builds on it.
- 124 `challenge_comes_back`: next: J-5830, but its gate is out of reach. Built and on; no challenge stored yet.
- 125 `design2_objection_test`: Closed failed. J-5785 (judge-shaped second voice) is a different design and stays open.
- 128 `dux1_live_essay_box`: stage: deferred (not staged); next: nothing until the founder asks for a DuX1 essay converter.
- 130 `maths_method_hints_levels_18_up_DRAFT`: stage: shipped; next: none here. Way-down is built (J-5982) and flagged on in the launcher; its section saying 'Nothing below is built' is out of date. J-5991 checks demote rows after restart.
- 131 `memory_correctness_check`: next: J-5847 planted run; part B code has had a boot (12-11 21:31) but wrote no row; read it once 30 verdicts exist.
- 133 `follow_line_why_redesign`: stage: deferred; next: do not wire candidate R; D-1427 retired stop 2 WHY (J-5863). Reopen only on D-1427's defeater (his own whys prove thin).
- 134 `second_voice_paths`: next: take part is blocked on the take lane deadline (no owner until the job below); second look has about 2 days of rows (12-10 14:49 to 12-12 12:45), J-5677 wants about a week.
- 135 `knowledge`: open_decisions D-1499 is ruled (claude, delegated): K2 as built trips the kill line; split start-low by reread count and importance. J-5988's flip is done (creation_facts true since 12-12 12:16); only the row check after next boot remains (no creation_facts table yet).
- 136 `provenance_labels`: phase: phases 1 and 2 live, first read done (F-6948); next: J-5966 hot-lane model name, then phase 3 event record. 'restart Du so written_by fills' is done.
- 137 `record_built_prompts`: next: J-6021, then P1 lab module; P0 is done (J-5952) and no longer waits on J-5951.
- 139 `travis_in_the_world`: Current State lines saying the flag is not in the launcher and slice D is not started are out of date; the plan-state next is correct.

## Jobs added

- J-6047 (row 28): Build D-0868: journal caps get semantic-gist and geometry-neighbour links (not only distilled_from)
- J-6048 (row 28): Build P3 solstice capstone (from the season's moon caps), flag off
- J-6049 (row 29): Rescope J-4604 condensed-thought judge rerun to the current judge panel
- J-6050 (row 31): Read the first teacher-graded lessons, and find why composition lessons stopped after 12-01
- J-6051 (row 32): Second wrist_device section 8 read after the naming
- J-6052 (row 33): Read D-0287 relational usage rate on events pooled across all boots (replaces J-2369's per-boot rule)
- J-6053 (row 34): Find why pursuit returns nearly stopped after 11-25
- J-6054 (row 36): D-0995 defeater reads tripped: check the look-graduation exclusion filter now
- J-6055 (row 37): Fix J-4121's gate so it counts only theme-aware SOLIDIFY verdicts
- J-6056 (row 40): Build the blind label sheet for J-5566 (about 60 World Ledger cues)
- J-6057 (row 46): prompt_seat_routing: write mode=shadow rows for P-0008 and P-0037 in data/prompt_seat_table.json
- J-6058 (row 54): sleep_as_a_mode phase 4b: shadow night pair reading, record only, behind a switch that defaults off
- J-6059 (row 56): Living World: hermetic test of the carrier matches-box collection path (replaces J-5702)
- J-6060 (row 58): Stop the conversational_redirect shadow log growing: its D-1152 read is done
- J-6061 (row 68): condensed_thought: return to design after the Phase 0 kill, or turn the twin off
- J-6062 (row 69): Object hypotheses: hand-read the existing inferences and decide whether the loop is worth keeping
- J-6063 (row 70): Ambiguity precision filter: read the D-1320 defeater on live deed rows
- J-6064 (row 72): Raised-dose cup: why 43 of 50 gate passes find no eligible pursuit
- J-6065 (row 73): Shelf gap closing read: librarian no-stack on all queries since 11-21
- J-6066 (row 74): Repair prompt_registry job gates (J-3632, J-4020, J-3947, J-2900, J-3605) and P-0021 caller warning
- J-6067 (row 75): Study note RECORD prompt: fix wrong referent and malformed JSON, replay offline
- J-6068 (row 78): Web hand read now: D-0794 and D-0661 defeaters, and why the lookup nudge stopped applying
- J-6069 (row 90): Benchmark: check the Critic gold bank, then run it and the Defeater bank on the Gemma 26B
- J-6070 (row 91): Mineness: add shadow-only self-voice centroid fields (voice_sim, voice_margin, lib_only) to core/mineness.py
- J-6071 (row 92): MoE benchmark: restate the incumbents and remaining runs against the 26B seats (offline, D-1415)
- J-6072 (row 96): DuX1 S4: wire night pair reading to dux1n_door.submit, record-only
- J-6073 (row 97): Judge panel: measure D-0901 exposure (tiebreak overriding one-directional splits) and test the tiebreak on the labelled set
- J-6074 (row 109): Wonder re-ask: second repeat-share read after the J-6042 rotation fix
- J-6075 (row 113): Cat sighting shadow: compare cat rows with Smoke-Root's and the tom's state, then put promotion to Travis
- J-6076 (row 115): Run run_regression.py as a plan-maintain check beside the function size ratchet
- J-6077 (row 118): seed_capture rows: mid and system-prompt hash are null on every row, most parts unclassified
- J-6078 (row 120): Read the D-1217 step c defeater: idle-thought top-10 concentration on a clean 2,000-thought window after the grounder stop
- J-6079 (row 121): After Travis agrees the ask_back trial: swap in the reworded ASK_SYSTEM and flip ask_back
- J-6080 (row 124): Challenge return: measure how often the contradicts scan catches a real challenge from Travis
- J-6081 (row 131): Read part B recall world check once 30 verdicts exist (or show the claim regex never fires)
- J-6082 (row 134): Lab: why the take lane :11445 misses its deadline for record-only takes (unblocks J-5676, informs J-5943)
- J-6083 (row 135): Knowledge K2: split the flat start-low rung by stored signs (D-1499) and re-measure the rung spread
- J-6084 (row 136): provenance_labels phase 3, record-only: assessment events beside items, plus a one-pass fold (D-1493)
- J-6085 (row 139): Travis body: read the first boot with NASCENCE_TRAVIS_BODY=1 (place, fade, sounds and smoke Du perceived)
