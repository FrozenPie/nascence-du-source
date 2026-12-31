# Plan audit 2026-12-20: idea group "memory" (13 plans)

Labels: [V] verified (file, grep, DB query or log opened this pass), [I] inferred, [U] unchecked.
Read only. All 13 plan docs were read whole. No docs/plan_history file was read.
"Du is running" is from the task; [V] data files were written at 10:42 on 12-20. Last "awake" line in nascence.log: 12-19 14:09.

## The short picture

- Storing and linking memories works and is live. Showing that a recall change picks a BETTER memory has mostly failed or cannot be measured. [I]
- Four plan texts are behind the code: item_recall (says not merged and off; it is live), memory_knowledge (Stage B was retired), cognitive_geometry (swap detector already runs), dux1 notes ("nothing in core imports DuX1"). [V]
- One founder ruling is not built: D-0528 (drop the 7-day recency multiplier everywhere, ruled 11-04). `recency=True` is still the default in core/associative_recall.py:237 and core/memory_service.py:117; only shadow jobs J-2659 and J-2665 name it. [V]

## Answers one plan already has for another

1. F-7144 (12-13): adding six Euclidean features plus tuple labels to wording did not pick a better memory (held-out top-1 0.428 to 0.439 vs wording 0.436, with scrambled controls 0.42 to 0.43); place or weather alone also showed no gain (J-5106). This bears on cognitive_geometry's edge layer and euclidean/PPR-style seeding. [V finding text]
2. F-7148 (J-4646): Lens 2's gain was not because the anchored fact was true (opposite fact did as well). [V plan + not re-run]
3. F-7143 / F-7061 (PEC-1): sqlite, event log, DuX1 journal and DuX1 Door all answer the known-truth entity questions correctly; DuX1 costs more at 100x. This bears on cat_dux1_subject, dux1_entities_beyond_cat, dux1_edge_writer and the essay box: DuX1 has no shown accuracy advantage on this test. The test does not check store-side rule enforcement. [V finding text]
4. F-7488 (J-6264): on the specified seats, no drift arm both moves and stays faithful; a "keep the person" instruction stops third-person text becoming claimed experience (0 of 13 vs 5 of 13). Useful to any plan that re-tells memories (memory_levels Phase 3, journal pyramid, self gists). [V finding text]
5. item_recall and learning_from_the_past use the same method: read his own ledger back as a first-person line with source and age. Both are live. Neither has a result showing behaviour changed. [V live lines; I on the comparison]
6. 571 live co_recalled_developing fragment-fragment edges now exist, so memory_knowledge Improvement 2's stated blocker (empty adjacency) is gone. It is still not built. [V DB query; grep]

## The shared hard problem

There is no ground truth for "the right memory". Lens reads use cosine between the memory and the next thought; M2 uses cos >= 0.4; journal grounding and drift use an LLM grader. An embedding-scored proxy cannot reward a memory that is good for a non-embedding reason (F-3369 says this for geometry). Until there is an outcome measure (learning_from_the_past P2/P3, not built), most recall gates cannot close either way. [I]

## Per plan

### cognitive_geometry (card shadow) - state: shadow
- Intent: give senses, affect, place etc. their own geometry, with fixed objects and learned "springs" between them.
- Now: tuple recorder live (geometry_tuples.jsonl 237,235 rows) [V]; sound percepts reach him (118 sound.percept rows in percepts_by_moment) [V]; spring ledger 450k rows and opponent-process 447k rows, writing today [V]; spring ledger writes live co_recalled_developing edges [V]. No channel-aware read path (P4) or full field (P5) [I, not searched exhaustively].
- Tests: stick test median real spokes 4, mean 4.13 (metric v4, stick_test_log.jsonl), up from the old flat 2 [V]; edge hypothesis failed 3 tests and passed co-evocation (F-0651), kept open by D-0123 [V ruling]; place negative control beyond depth (F-5898); weather arm and panel J-5106 done, then F-7144 no gain [V]; perturbation sweep 0 of 10 coordinates beat MiniLM (plan, F-3366) [U].
- Open: J-4614 (swap-continuity, gated; no data/hot_model_swap_events.jsonl yet) [V]; J-2658 open [V]; id_slots rerun cannot run, 9 of 63 units eligible (F-5425) [V]. Win condition 0.1 (basin share falls) has no re-measure seen [U].
- Stale: says the launcher call waits for the founder (J-5755). J-5755 is done; Start-REPL runs hot_model_swap_detector.py --session boot [V].
- Hard problem: a "space" must beat text distance to count, and the measuring tools are text-distance based; repeated tries have not produced a usable retrieval signal. [I]

### journal_consolidation_pyramid (partial) - state: partly-built (P0-P3 built and switched on)
- Intent: days into weeks into moons into solstice pages, grounded in logged deeds and sight.
- Now: WEEK files W27, W32-W50; MOON_2026-10-11 and 11-10 [V]; week_all_entries=true in flow_switches.json; moon and solstice flags =1 in launcher (solstice added 12-19, d2607064) [V]. Solstice code runs but has written no page: "only 0 moon(s)" for 06-21 (last line 12-20 03:33) [V]. The December solstice is the next chance [I]. P4 not done: chapters still formed at sleep (inner_monologue_node.py:1709) [V call-site comment; U that it still forms new ones].
- Tests: grounding shadow 40 rows, 35 numeric, mean 0.694, last 20 mean 0.725, invented_genuine 0 [V computed]. By the plan's own promotion block (window 20, mean > 0.7, no invention) the last window now passes; D-0839 keeps it running; J-5264 waits for 50. F-6408 first moon page grounded [V]. F-7610 first whole-week page: saw stream used all 23 entries; the days page dropped Tuesday though it was in its input and added a claim found in no entry [V finding].
- Open: J-5264; J-6108 done with no finding, so the first solstice page read has nothing to read yet [V]; open questions 2 and 3.
- Stale: plan-state "next: founder flips week_all_entries" is done (J-5655) [V].

### memory_knowledge (partial) - state: partly-built
- Intent: make the confabulation grade reach Du, and better recall (PPR, gist evolution, supersession, retire euclidean).
- Now: Stage A preassess live, 3,325 rows, writing today [V]. Stage B RETIRED 12-09 (D-1393, core/epistemic_state.py:69) [V]. Improvements 2-4 not built: no PPR, valid_until or find_similar_gist in core/nodes (grep) [V]; core/euclidean_recall.py still present [V]. D-1503 moves 1, 3, 4 to the knowledge plan.
- Tests: Stage B shadow after 08-25: 220 rows, 0 would_inject [V]. F-7302 agency coder pass not met. F-5880 judge-vs-use AUC 0.666. J-3309 key blend: no arm beats plain. Copy-flag shadow has 6 rows (data/logs/identity_projection_copyflag_shadow.jsonl) [V count only]. Consolidation judge 247 rows; J-5171 founder read and J-5932 open [V].
- Stale: "Stage B re-enable read" in plan-state is moot. [V]
- Unbuilt ruling: D-0528, above.
- Hard problem: supersession needs a judge that can be trusted to say a belief was replaced; the faithfulness graders tested in F-5847/F-5888 miss known errors. [V findings as quoted in plan; I]

### memory_levels_plan (partial) - state: partly-built (Phase 1 working)
- Intent: keep gists on the surface, raw detail cold and linked beneath; later let self-gists drift.
- Now: DB: 2,501 gist rows, 28,237 distilled_from links, about 89,600 cold rows, 581 level-2 rows [V]. Drift paused in code (_DRIFT_PAUSED unless NASCENCE_DRIFT_SHADOW=1, not in launcher) [V]. Tier-index shadow on, 161 of 163 match [V]. J-6153 (TIDY check off the recall path) merged 4d1665ac; plan says not measured [V merge; U timing].
- Tests: drift gate not passed, 3 of 80 moved-and-held (F-6917); J-5925 and J-6264 both found no arm worth running (F-7212, F-7488). Gist grader fails held-out confirmation (F-5888).
- Open: founder same-memory sheet unfilled (plan) [U]. Plan-state "next: J-6264" is done [V].
- Hard problem: looks unsolvable as framed. The bound requires a retelling to stay faithful to raw; the goal requires it to move; the grader counts added meaning as invention (F-7340, F-7488). Needs a different definition of allowed change (the plan's section 12 model-update idea) rather than another prompt arm. [I]

### memory_multiway_linking (live) - state: working
- Intent: typed relational links beyond similarity, walked by the recall trail.
- Now: memory_edges populated with many types; 571 co_recalled_developing; contradicts 0; no about_object (M3 not started) [V DB]. M2_EDGE_AWARE_RELATIONAL_LIVE=True [V]. NASCENCE_ASSOC_VERIFY=1 in launcher [V].
- Tests: F-0604 shadow reach 20.3 percent; D-0287 usage 0.37 pooled with interval covering the 0.39 baseline (F-7101, not reopened); J-5589 heal: 38,194 stale vectors rewritten, 0 mismatched after (F-7014) [V findings]. Task and reflective modes stay shadow only.
- Stale: plan-state "next J-5589 / J-2369 gated" both done; the field note "ASSOC_VERIFY not set" is wrong now [V].
- Hard problem: relational additions are rare and depend on letter/peer triggers, so the live lane is hard to measure (F-5321). [V finding]

### cat_dux1_subject (partial) - state: partly-built (lab only)
- Intent: the cat as a detached entity with its own records, the first DuX1-native subject.
- Now: lab code exists (scripts/dux1/cat_volumes.py, cat_mirror.py, cat_door.py = entity QUERY questions) [V headers]; entity key built (J-5404 done); leaked Ember rows hidden (F-6566) [V]. Path step 2 (one state door for cat_state.json) not seen: 17 non-cat core files still name cat_state.json [V grep; U how many read it raw]. Cat volume is not the source.
- Tests: PEC-1 Phase 0 and 1 done; see answer 3 above.
- Stale: next names J-5398 as pending (done); note "before D-1241 is ruled" (ruled) [V].
- Open: refers_to unruled [U]; Phase 4 ruling.

### du_recall_lens_upgrades (shadow) - state: shadow
- Intent: wire three UDMS recall techniques (diffusion, fact anchoring, ensemble re-rank).
- Now: all three log every retrieval; newest rows today [V]. Not live.
- Tests: 598 usage rows per lens; mean delta L1 +0.0094, L2 +0.0118, L3 -0.0012; last 200 +0.0142, +0.0132, +0.0008 [V computed]. Effects are very small. J-4646: Lens 2 bar not met.
- Open: held by D-1173; its defeater needs a promoted lens or a sign change; nothing promoted.
- Hard problem: usage proxy is cosine, so it cannot show usefulness. No path to promotion without another measure. [I]

### dux1_edge_writer (deferred) - state: design-only (parked)
- Now: nothing built, as stated. The existing edge writer is core/memory_edges.py [V DB; edge count is now well above the "about 30,800" in the note].
- D-1129 revisit needs a held-out retest showing missing ordinary-thought edges limit retrieval; none found [U].

### dux1_entities_beyond_cat (deferred) - state: design-only (parked)
- Now: nothing built for penpals/Visitor/books [I, F-6769 says staged and parked]. PEC-1 Phase 0 it waited on is done (J-5398) [V]. PEC-1 result gives no reason to hurry.

### dux1_live_essay_box (staged) - state: design-only
- Intent: could DuX1 hold the chaptered essay live.
- Now: SQLite side on (essay_chapters=true); 'about' subject edges 29, fragment part_of 30 [V]. No converter seen (grep of scripts/dux1 for essay_chapters / ESSAY/1: no hits) [V]. Three founder questions open.
- Stale: "nothing in core imports DuX1": core/dux1n_door.py now imports scripts/dux1n lazily; switch dux1n_door is absent from flow_switches.json, nothing imports the door, data/dux1n/ does not exist, so it is built and off [V]. This is a live writer that may answer the plan's item 1 for "live holding"; its plan is jsondu (outside this group).

### dux1_stream_harvest (deferred) - state: design-only (parked)
- Now: percept_ledger on, 15,210 rows today (was 6,086 on 12-12) [V]. No converter (only scripts/flow_sample.py and thought_trace.py read the file) [V]. File also carries world_steer (214), told (237), trail (398), fragment_stamp (247), still unchecked for leakage [V counts; U content].

### item_recall (staged) - state: working (live; effect not shown)
- Intent: let him find a thing he left, from his own past deeds and plain seeing.
- Now: merged (4c495b42), ledger source added (J-6320, ae11572f), NASCENCE_ITEM_RECALL=1 in launcher (6cb9a9a2), D-1567 ruled by travis [V]. Lines appear in captured idle prompts ("From how I remember the room... the boots in the study, by the garden door") [V].
- Tests: replay 6 of 6 failed pail deeds recalled; takes 8 of 8 (F-7354); takes in last 30 days 0.
- Effect: no pail take seen since; water_fill 12-20 01:11 answered "You have no pail in your hands."; room_state.json has the pail in the study, not carried [V]. The boots line recurs across several prompts, a possible new repetition [V lines; U rate].
- Stale: plan says built on a branch, awaiting merge, founder to pick an option. All done. [V]
- Hard problem: the memory line says where; nothing makes him decide to go and take it (self-direction, F-7600). [I]

### learning_from_the_past (partial) - state: partly-built (Phase 1 slice live)
- Intent: stop re-asking answered questions, build on the last ask, measure whether he changes.
- Now: ASK_HISTORY, BACKOFF, FEED_CAP, MEMO_ONLY, FIRST_ASK all =1 in launcher [V]; "I have been here before" appears in prompts, including the same question at 2, 3, 4 times within 11 minutes [V]. No ask ledger file (it reads the deep-memory log); no scripts/du_pulse_reask.py; no P2/P3 probes [V].
- Tests: from data/deep_memory_log.jsonl since 12-13: 583 attempts, 91 ok (all distinct), 383 memo, 109 memo_capped; busiest question 28 times [V]. Since 12-02: of 685 answered asks, 555 (81 percent) repeat an earlier answered question by exact string [V computed]. Pre-registered bar is under 30 percent near-duplicate; on this count it is not met. Caveat: the log mixes all callers and counts cache serves as answers; J-5376 (168 live hours) is the proper read.
- So: regeneration is stopped; re-feeding the same question is not. Follow-up question (Q2) not built. [I]
- Stale: "J-5687 flips FIRST_ASK" done [V].
- Hard problem: frozen weights cannot be fixed here, but the loop is not a weights problem: the question never advances (curiosity list head). Solvable by settling or advancing it. P2/P3 need founder labels. [I]

## Unchecked
See the agent's structured result; main items: plan_history files; most older F numbers quoted by plans; drift founder sheet; consolidation flag sheet; contents of percept families; whether chapters still form new rows; basin-share re-measure; J-5376 near-duplicate measure; which cat_state.json mentions are raw reads.

## Gap check pass 1 (second checker, 12-20)

Labels as above. Numbers are computed by me this pass unless marked "finding". Tests were run from a copy of core, nodes and scripts in the session scratchpad.

Side effect to report: `_test_essay_chapters.py` uses lab_env, which made `data/_lab/20261220_110040/` and loaded the local MiniLM embedder (no LLM call). The write fence refused one live write. I removed that lab folder; `git status` matches the session start.

### Corrections and new points

- **New, affects cognitive_geometry and memory_multiway_linking.** Learned-spring edges cannot enter live recall. In relational mode a `co_recalled_developing` edge scores peak x 0.2 x row weight x 0.6 and needs 0.13 (0.22 if cold). Row weight is at most 1.0, so peak must be at least 1.08. Highest peak in 2,594 logged trails: 1.031; mean 0.67. The same applies to `contradicts`, and to hub edges at weight 0.2 (`answers`, `resolves`, `part_of`: 0.12 x peak). [V code core/memory_edges.py, core/associative_recall.py:311-378 and data; I that no future trail will reach 1.08]
- **journal_consolidation_pyramid:** the line "chapters still formed at sleep" above is wrong. `RETIRE_THEME_CHAPTERS = True` (core/chapters.py:51, J-4338); newest chapter row 11-17, 105 rows. [V]
- **The December solstice page will have enough moons.** Minimum is 2; moons 10-11 and 11-10 both fall in the half-year (solstice 12-22 09:54 local). It should be written at the first sleep after that. [V code and arithmetic; I that the sleep runs]
- **dux1_edge_writer:** the held-out retest has been run (J-5209/J-5178): no added relation beat the time-only control (F-6066, F-6067, findings). It did not add ordinary-thought edges, so D-1129's condition is not shown. `own_moment_ts` joins 22,599 of 22,599, but only 22,599 of 216,647 fragments (10%) have it, so "a join, not a new edge" holds for a minority. [V]
- **cognitive_geometry:** the place control J-2673 took the FAIL branch (scrambled place also "beyond depth", D +0.26), with a confounded judge panel. Read F-3421's place result with that. [V report]

### The 17 items

1. No plan_history file exists for cognitive_geometry [V listing]. Sweep: 0 of 10 coordinates beat MiniLM (MiniLM 90.5%, best coordinate 65.6%). Rank-matched: place +0.156, weather +0.144, fire +0.250, all beyond depth. Swap retro-check: nothing isolates the model swap as the mover. [V reports and JSON opened]
2. No per-state basin-share re-measure in findings or data; `euclidean_shadow` logs Jaccard, not basin share. Emotion P1 is on: `AFFECT_SOURCE_PROTOSELF = True` (core/schema.py:1429), applied at core/orchestrator.py:894; no launcher override. [V]
3. Grep of core and nodes: no channel-aware read path. `spring_ledger` only writes; its one route to recall is the edge type above. [V]
4. WEEK and MOON pages opened; F-6408 and F-7610 re-read. The W50 page does say there were no Tuesday entries. Chapters: see correction. [V]
5. See above.
6. Copy-flag: 6 rows, `flagged_shown` empty in all (4 of 104 chapters flagged). Consolidation sheet: all 13 answers and both questions blank; J-5171 and J-5932 open. `CHAPTER_DESCENT_SHADOW = False` in code. plan_history/memory_knowledge.md read. [V]
7. Improvement 1: Stage A live, B retired. 3 (gist evolution) and 4 (supersession): no code in core or nodes; the knowledge plan's K1-K3 are lab only. D-0528 confirmed not built: default `recency=True`, no caller or launcher override; only the shadow compare passes False. [V]
8. Drift sheet: all 8 pairs blank. Deep recall fires: 55 (12-18), 27 (12-19), 27 (12-20 so far). J-6153: `tidy_ms` median 0.99, max 1.16 ms on the calling path (55 rows); 636 tidy checks, all identical. Per-kind row budgets are retired (`prune_episodic` returns 0); `KIND_DYNAMICS` is read by shadow measures. plan_history read by targeted search only. [V]
9. Re-run: F-0604 reproduces (30 of 148, 20.3%). F-7101 now 32 events, 152 entries, 0.395 row / 0.372 event (finding had 0.371 / 0.344). F-7014: 0 of 214,706 cached vectors below cos 0.99. Live relational adds write no log line; shadow shows lift on 4 of 140 rows since 12-13 (relational on 3). No per-edge-type fan cap or time decay: fixed type weights, one hop factor, per-origin cap 6, ceiling 15. [V]
10. 22 core files name cat_state.json (not 17). Raw readers outside cat.py: garden_life, geometry_census, homeostasis, identity_estate, name_resolver_shadow, object_graph, relational_select, soundscape, spatial, stick_test, study_life, world_manifest, world_model, cat_ears. No converter is scheduled (no core, nodes or launcher reference). `refers_to`: no decision names it, so unruled. In scripts/dux1, revision pins (door.py) and per-rater ratings (cat_volumes.py, crossvol_cat.py) exist. [V grep]
11. J-4646 JSON: true fact minus opposite -0.00005 (p 0.76); minus neutral +0.005; minus random +0.010; minus lens1 +0.003 (p 0.08). UDMS atlas figures (+2.69pp, +9.10pp, +4.82pp) match its text; the p and q scripts hold out 30% and show no shuffle control. They predict UDMS graph concepts, not Du's recall. Not re-run. [V read]
12. memory_edges now 83,178; 50,921 are `made_from`, the rest about 32,000, in line with the note. Retest and join: see above.
13. No penpal, visitor or book entity records in scripts/dux1 or dux1n (only plan-alias text). [V grep]
14. dux1n_door is built and off: absent from flow_switches.json, nothing calls `submit`, no data/dux1n. jsondu S4 waits on the Phase 4a re-run bar. SQLite chapters work live (29 `about` edges; grade lines 12-18) and `_test_essay_chapters.py` passes. No ESSAY/1 converter. [V]
15. No hidden world state found. `world_steer` (214) is four fixed instruction texts, not percepts, so a converter should drop it. `told` (237) is his own refused or unmet acts; `trail` (398) is deed outcomes and some replayed old memories; `fragment_stamp` (247) has no text. [V all world_steer; top values and a pattern scan for told/trail]
16. Flag is live in the running process: the line is in captured prompts (16 of 829 on 12-19, 23 of 1,065 on 12-20). Boots are 12 of 23 on 12-20 and 22 of 40 over both days. Garden cases seen live (trap, netting, saw); no wood case seen. `_test_J-6267_item_recall.py` passes (all flag-off and replay checks). [V]
17. Last 7 days with entries, caller is only `monologue`. Near-duplicate (word Jaccard 0.6) share: answered including memo serves 692 of 814 (85%); model-answered only 0 of 122. So re-asking is unchanged and regeneration has stopped. Opening four words repeated within 50 thoughts: 63 of 323 with the history line (19.5%), 337 of 2,041 without (16.5%); observational and confounded, so no effect shown either way. `_test_d1188_ask_history.py` passes. No du_pulse_reask script or P2/P3 harness. J-5376 still open. [V]

### Still open
- Basin share per state (win condition 0.1): needs a run of `scripts/euclidean_recall_test.py` with the embedder, in a lab window.
- Re-running the UDMS tests: lab run.
- Whole read of plan_history for memory_levels_plan (244 KB) and memory_multiway_linking (103 KB): only searched.

## Gap check pass 2 (second checker, 12-20)

Both history files were read end to end: memory_multiway_linking (1,043 lines) and memory_levels_plan (2,420 lines). Open threads in them were then checked against code, data, log and ledgers. [V] and [I] as above.

### New, and it changes the memory_levels verdict
- **The memory-levels gist demotion has been off since 12-03.** `obs_gist` is true in data/flow_switches.json. In core/memory_levels.py:1080-1095 that switch stores and links each gist but cools no raw row (`demote=False`). Last run with DEMOTED above 0: 12-02 02:31. First "HELD ... obs_gist" line: 12-03 02:18; 394 such lines since. 12-20 03:39 run: DEMOTED=0. [V code, flag, log]
- D-0453 retired the row-cap prune and named this gist commit the sole demotion path; plan line 54 still says so. So "Phase 1 working" above is only true for making and linking gists, not for demoting. Other paths still cool some rows (refinery cooled 4 on 12-20). [V plan, log; I that no one has weighed the two rulings together: the plan doc does not mention obs_gist, decisions.jsonl names it once, in a measurement-window question]
- Cost so far is small: median retrieve() time 121-126 ms on 12-19 and 12-20 against the 250 ms budget, about 1 call in 8 over. Active rows 127,011, cold 89,642. [V probe file, DB]

### memory_levels history, other threads
- Social budget re-check chain, procedural chain, per-kind budgets, D-0173/D-0183/D-0212 watches: all moot, the machinery was retired by J-2275 (D-0453). [V history; J-2275 done]
- Night-sleep length (D-0185 defeater c): J-1745 re-measured mean 1,524 s against the 4,500 s line. Not firing. [V job record text, not re-run]
- D-0185's "small self-only bucket-cap step" is not built: `_KIND_BUCKET_CAP` is still semantic 5, self 5, episodic 2. Its aim (shrink the pool against per-kind budgets) went away with those budgets. [V code; I on moot]
- D-0268/D-0272 fix (a), stripping the "[Looked up: ...]" prefix before clustering, is not built: `_tokens()` still falls back to raw content. Fix (b) shadow was ended (D-0336). [V code]
- `hidden` tier: `mark_hidden` has no caller in core or nodes; D-1244 used the tier once for Ember rows. [V grep; I on the one-off]
- semantic gists failing the grade (52% in history): the grade no longer gates anything while obs_gist is on. [V code]

### memory_multiway_linking history
- The history ends at J-1415 (09-27). Its follow-ups are covered: J-1353 done (D-0215 defeater not fired); the D-0287 usage re-read is F-7101 above. [V]
- Not built and left on purpose: backfill of the 27 spring pairs (moot, 571 live edges now), `contradicts` rows (D-0114, ruled defer again 09-27), `activity_memory` derived_from shape. [V ledger for D-0114; history text for the rest, not re-checked in code]
- Spring ledger metric 4 (valence asymmetry) was "not yet testable" at F-1303; no later read turned up in findings. [I, keyword grep only]
- The history's case for relational-live rests on F-1966 (39% usage) and F-1909's edge weights. It does not contradict pass 1's point that learned-spring edges score too low to enter relational recall. [I]
