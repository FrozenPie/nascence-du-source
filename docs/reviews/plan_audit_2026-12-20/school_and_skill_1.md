# Plan audit 2026-12-20: group "school and skill" (13 plans)

Read-only audit. All 13 plan docs were read whole (study_note_purpose in two reads). Labels: **verified** = I opened the file, ran a read-only query, or grepped the log; **inferred** = reasoned from that; **unchecked** = not checked. "Today" is 2026-12-20.

Side observation (verified, not part of any plan): at about 10:47 today `data/nascence.log` shows the hot lane refusing connections on :11433, and `netstat` showed only :11440 and :11442 listening in the 11430-11449 range. `scripts/run_nascence.py` was running.

## The main thing across the group

Most school measures cannot show error any more, so they cannot teach or calibrate (verified counts, inferred reading):

- Maths: levels 6 to 13 are 100% correct except level 8 (38 of 40). `data/math_drill_log.jsonl`.
- Music theory: 440 of 453 correct (57 of those are old blank answers marked correct).
- Drill self-rating: 1.0 on 77 maths rows, 0.95 on 76 music rows.
- Composition lessons before teacher_grade: 38 of 92 graded 1.0, 25 at 0.9.
- Fieldcraft: fire_lay, whittling and tracking skills are all at the 1.0 ceiling.
- Teacher marks so far: 3 "solid", 1 lower.

Where real error still shows: music composition (10 of 15 fail the parser, mostly the same mistake), essays (mean grade 0.57 over 164), and the drawing hand (never used, so nothing to measure). Those three are where learning through consequence could be tested now.

## 1. epistemics_phase_c (card: shadow)

- **Meant:** an outside witness model checks answers that the user corrected or confirmed, to learn whether belief stability predicts accuracy before acting on confidence.
- **Now:** Path 1 is built, started and ticking (verified: log "probe engine started", tick #619 today, queue empty). It has probed 3 times ever (09-28, 10-17, 11-01), giving 5 rows of the 50 needed. Path 2 and C1 are design only.
- **Tests (verified):** all 3 probes scored `witness_sim` 0.47, 0.47, 0.52 against a 0.55 threshold, so all 5 rows are measured 0.0. The "questions" were long conversational messages (for example "Only what you see of me is the hologram"), not factual ones. Inferred: embedding similarity on these measures nothing, yet the zeros were persisted to the science and observation beliefs because `obs_grades` is off.
- **Test answered:** joining accuracy to stability rows by cycle_id gives 31 pairs, Pearson -0.03 (my join, includes legacy tier-4 rows that `bootstrap_report` excludes). Stability does not predict accuracy. The plan's n=12 hint said the same.
- **Open:** J-5243 (D-0532 defeater: too few tier3 rows 60 live days after the 11-07 detector fix). Zero rows since then, so it will fire unless corrections appear (inferred). J-2581 has no expected date (F-6993). `source_model.source_of_event` and `verification_of_competence_source` have no callers in core/nodes/scripts (verified; D-0700 keeps them staged), so the tier3 label is read by nothing.
- **Hard problem:** the trigger needs a human to correct him in words, and that almost never happens (F-7053: 0 cues in 59 turns). As framed, the 50-row gate is not reachable. Path 2 would fill rows, but the scoring method must be fixed first.
- **Overlaps:** self_rating_redesign (self-estimate vs outcome), teacher_grade (fallible second model), F-6772 (a model reread accepted a false objection).

## 2. music_learning (card: live)

- **Meant:** music as a school subject (theory, composing) and as listening that nudges his mood.
- **Now:** drills and composition run: L6, last on 12-18 12:30, composition 12-18 12:41 (verified). The plan-state line "no drills since 12-01" and the older "no real melody has landed" are stale: 15 `.abc` files, 5 parse clean. Listening happened once (09-10, Heavyweight). Audio now exists for 7 pieces (`data/music`).
- **Tests:** feature extractor validated 07-03 (not re-run). Drill grader read F-6613 (98.8% pass). Listening read F-7000: offered in 46 of 314 idle prompts, no listen wish since 09-10. 42 felt-shadow rows from one piece, not enough to go live.
- **Open:** Tier 3, shared listening (not built), felt nudge (shadow). Composition failures are mainly "measure holds 4 units, the meter needs 8" (6+6+2+2 faults), although the task text states the rule (`core/music_drill.py:280`).
- **Hard problem:** he cannot hear; listening is a text description, and he does not choose it. Theory is saturated at L6.
- **Overlaps:** real_hearing, affect (felt nudge), school timetable (one 45-minute slot shared by music and composition), drawing_hand (other expressive hand with no uptake).
- **Answers:** the composition meter fault is a repeated, deterministic error. It is a ready test of whether a consequence or method hint changes behaviour.

## 3. drawing_hand (card: partial)

- **Meant:** Du makes pictures and later sees them.
- **Now:** image engine, hand, eye, grader, discard verb and lesson are all coded. Launcher sets HAND=1, RENDER=1, EYE=live, DRAWING_GRADE=live (verified, lines 346-348 and 414). DISCARD and LESSON are not set. No `data/drawing_log.jsonl`, no `data/eye_log.jsonl`, `data/art` holds only an empty `_queue`. **Du has never made a drawing.**
- **Stale in doc:** plan-state "next: Travis: DRAWING_GRADE=live" is already done; the lower "Design only, draw family does not exist" text is wrong.
- **Tests:** real render worked in a scratch dir (F-5601, F-5865: about 147-243 s uncontended, 9.5 GB peak). Eye about 3.5 s warm (F-5870). Grader held JSON 5 of 5 (F-6804).
- **New finding (verified by running `literal_will.classify`):** the plan's own motivating wording cannot reach the hand.
  - "I want to sketch the swallow's flight path now" gives only the older `sketch` family, verdict GRAY.
  - "I will draw the swallow" and "I will paint the swallow" give no reading at all.
  - The `draw` hand fires only with a medium noun ("a picture of", "a watercolour of"). "I will draw the cat" goes to `sketch`.
  - F-6238 found 0 draw intents in 3,308 rows. Inferred: the grammar is a large part of why, not only absent intent.
- **Open:** lesson flag (the only planned way he learns the hand exists), D-1005 CPU budget, culture phase.
- **Hard problem:** by design nothing names the hand to him, so discovery depends on the lesson (off) and on his phrasing matching.
- **Overlaps:** wrist_device, code_hand, place_upgrades, real_hearing.

## 4. maths_method_hints_levels_18_up_DRAFT (card: shipped)

- **Meant:** method text and one retry after a miss at levels 18-40.
- **Now:** `_LADDER_HINTS` served, `HINT_AUTHORED_MAX_LEVEL = 40` (verified). He is at level 13, so none has been shown. The doc says the way-down design is "not built"; it is built (`core/math_waydown.py`) and switched on in the launcher (line 425), and `math_drill_state.json` has a `waydown` block (verified). No demote rows.
- **Open:** J-5991 is still open with a gate "level >= 18 or founder go" although the flag line is already in. J-5148 (first hint at 10+) has never fired. Doc should move to completed.
- **Hard problem:** he does not miss. Hints and demotion have nothing to act on.
- **Overlaps:** arithmetic_lessons_spec (parent), self_rating_redesign (same no-variance wall).

## 5. self_rating_redesign (card: designed)

- **Meant:** replace two flat self-ratings with questions that show spread.
- **Now:** nothing from the redesign built. The old drill rating still runs before each item (verified: 166 rows to 12-18, `nodes/inner_monologue_node.py` ~2410). Essay rating is observer-only (`FELT_FEEDS_SELF_MODEL = False`, line 887).
- **Tests:** F-7304 (12-16): all forced-choice arms FAIL on both lanes, free-text arms spread but are unlinked to outcome. D-1377's defeater has fired. Essay predicted vs measured: r 0.285, n=163 (verified); F-3791 says it mostly tracks which model answered.
- **Stale:** plan-state still says "next: offline trial".
- **Open:** a founder call. I found no decision naming J-6035 or F-7304. The old rating still costs a model call per drill item and can only return a constant.
- **Hard problem:** looks unsolvable as framed: a self-estimate with no spread on items he never misses, from a model whose estimate does not track outcomes.
- **Overlaps and answers:** its F-7304 answers the thick-introspection question and tells epistemics and teacher_grade not to lean on model self-confidence.

## 6. study_note_purpose (card: designed)

- **Meant:** decide what a study note is for; split what the book says from his reaction.
- **Now:** nothing from the split built (verified: no RECORD/REACTION code in `core/study_note.py`). Notes keep being written (chunking log 08:08 today). The false Pukeko note `3a5ad9c4` is still in memory and still says heads were preserved as a pest scare (verified, read-only DB).
- **Changed since the doc:** switch `claim_whole` is on (D-1423, J-6040, flipped 12-15). The follow-line claim is now the whole understanding, not the first sentence, so section 11c is stale. Inferred: more of a reaction now boards as a claim.
- **Tests:** F-5886 boundary-caused wrong referent 0 of 60 (upper about 6%). F-6842 and F-7146: no RECORD wording passed. F-7191: removing only the book name fixes the Pukeko referent in 11 of 13 draws.
- **Open:** D-1094 (split) and D-1095 (not evidence) are ruled but not applied. `core/grounded_learning.py` still feeds study notes into sleep synthesis (`n_study` 3 in 61 of the last 100 rows), which cuts against D-1095. `key_facts` still go through `tier_c_cut(..., 300)`.
- **Hard problem:** memory and knowledge share one store, with no confidence or passage pointer per claim. A second model judge is itself unreliable (F-5886: 5 false flags of 6).
- **Overlaps:** grounded_learning_research, essay_lesson_research, follow line / question_cargo, second_voice_judge.
- **Answers:** F-7191 is a lesson for any prompt that gets a book title (essay, teacher): the title steered the model to the wrong subject.

## 7. teacher_grade (card: live)

- **Meant:** a named, fallible teacher grades a piece and he can answer.
- **Now:** switch on since 12-09. **It has marked 4 pieces on 12-18** (3 essay, 1 writing), stored as `origin='teacher'` memory, model falcon3:7b, three "solid" (verified in `teacher_state.json` and the DB). The writing lesson recorded `teacher_score` 0.85 at rung 2 in `composition_state.json`. No challenge file yet.
- **Stale:** the doc's status line says "off"; Current State says "no teacher-marked row yet".
- **Tests:** F-6772 lab: first reads rank planted faults, the reread accepted a false objection (so it was removed, D-1348).
- **Open:** J-6050 (3 `teacher_score` rows; composition has 1). No term report seen. Whether the statement reached a live prompt is unchecked.
- **Observed:** on the trapping essay the teacher said "solid" while the silent judge logged 0.41-0.48 grounded (its chapter grades are about 0.9, so the two judge numbers measure different things). The writing remark says "The student has..." to him.
- **Hard problem:** telling a teacher's word apart from a readout, and a 7b teacher being accurate. The D-1221 defeater needs 30 lessons; at the current lesson rate (lessons only run if he idles in the window, F-7078) that is weeks to months (inferred).
- **Overlaps:** essay_lesson_research, epistemics (fallible witness), study_note (external fact check).

## 8. arithmetic_lessons_spec (card: completed)

- **Meant:** generated, exactly graded drills to make the maths belief honest (0.81 felt, 0.19 real).
- **Now:** built and far past the spec (MAX_LEVEL 40, 95% over 40). Maths belief: confidence 0.87, accuracy 0.9998 (verified).
- **Tests:** level 5 sat at 664 of 1200 correct in June; from level 6 (July on) nearly everything is correct. The spec's premise that drilling could not raise the ceiling of the model is no longer the live question; why level 5 cleared is unchecked.
- **Open:** the spec's `MATH_LESSONS` kill switch does not exist in core/nodes (verified by grep).
- **Hard problem:** the original goal (calibration) is met in the trivial sense: nothing left to be wrong about.

## 9. book_selection_plan (card: completed)

- **Meant:** breadth through Gutenberg, rereading only when it helps.
- **Now:** reread counter preserved (`core/reading.py` 288, 508); `core/book_selection.py` does novelty, coverage and interleave; `suggest_reread` is offered in the monologue (line 4366); school auto-extends (`_extend_program`). 766 selection log rows.
- **Differs from design:** relevance is word overlap, not embedding cosine.
- **Tests:** none of the plan's own outcome reads found. In school history, auto-extensions were 52 breadth to 47 spiral rereads (October 11 to 20), against a designed 20% spiral. Cause unchecked (inferred: failed breadth fetches retry and redraw).
- **Open:** that ratio. The curriculum now contains catalogue oddities (for example a TRS-80 operator manual).
- **Overlaps:** curriculum_grounding_40, essay capstone.

## 10. curriculum_grounding_40 (card: completed)

- **Meant:** 40 concrete books to break the river-metaphor habit.
- **Now:** superseded. `scripts/load_curriculum_v2.py` (08-19) replaced it with a philosophy/science list, saying almost all of v1 had been read. The live list has 150 entries, index 126.
- **Note:** v2 reverses v1's "no abstract philosophy" rule on the founder's request. The v1 doc does not say it was replaced.
- **Tests:** none of the monoculture effect found in this doc.
- **Open:** nothing to build. `reading_state.json` now holds 35 books and no Boy Scouts entry although fieldcraft.md cites it as read; why is unchecked.

## 11. essay_lesson_research (card: completed)

- **Meant:** write from his notes to make understanding, graded by a different model.
- **Now:** live and grown (chapters, sections, groups, source labels). 174 log rows, 164 graded, mean 0.57, 32 at 0.8 or more. Three capstones on 12-18; graded in groups, teacher marked, observer numbers withheld from him.
- **Open:** J-5652, J-5788, J-5761 are "flip and read" jobs; the flips are on (`essay_sections`, `essay_groups` true; `NASCENCE_ESSAY_SOURCE_LABELS=1`). The 3 capstones of 12-18 are the data those reads ask for (inferred they qualify).
- **Hard problem:** grading "understanding" has no exact check; the comprehension belief reads confidence 0.94 against accuracy 0.66 on only 19 accuracy rows.
- **Overlaps:** teacher_grade, study_note_purpose, grounded_learning.

## 12. fieldcraft (card: completed)

- **Meant:** let him do what the books he read describe.
- **Now:** works (verified: 146 ledger rows, last on 12-18; the doc's 61 is old). Skills fire_lay, whittling and tracking are 1.0. reef, timber_hitch, lashing and knots are still at the 0.4 start; windbreak is null. Much of the ledger is repeated walking-stick whittling.
- **Stale:** "windbreak lashing skill still improving" is not true of the live store.
- **Tests:** isolated checks 08-22 and live accrual F-0553.
- **Hard problem:** practice saturates and then carries no information; the knot and shelter skills get no pull.
- **Overlaps:** practical_school, drawing_hand (discovery problem).

## 13. grounded_learning_research (card: completed)

- **Meant:** turn reading into understanding by a sleep pass and a waking essay.
- **Now:** both built. `core/grounded_learning.py` is called from the monologue (line 1881); 645 log rows from 06-16 to 12-19; 645 `understanding` fragments; `understanding` is not chapterable and counts as world in `balance`.
- **Tests:** I found no read that measures whether understanding notes are recalled or right.
- **Open:** it treats study notes as material and its output as grounded experience, which D-1095 puts in question.
- **Overlaps:** study_note_purpose, essay lesson, self_rating.

## Tests in one plan that answer another

| Result | Answers |
|---|---|
| 31 pairs, r -0.03 (stability vs accuracy) | epistemics: do not gate behaviour on stability |
| F-7304 forced choice fails | self_rating; tells epistemics and teacher not to use model self-confidence |
| F-6772 reread accepts a false objection; F-5886 judge 5 false flags of 6 | any plan relying on one second model as judge |
| F-7191 book name steers the referent | study_note, essay, teacher prompts |
| Saturated drills | maths hints and way-down cannot be tested; self-rating cannot have spread |
| Composition meter fault repeats | a live test bed for "error through consequence" |
| draw grammar run above | explains F-6238 (no draw intent reaches the hand) |

## Not checked

- Whether the Ramses witness at LAN-HOST:11441 answers today.
- The exact result of `core.competence.bootstrap_report()` (I did my own join and did not import it).
- Whether the hot lane stayed down after 10:47.
- Which eye seat is live, and whether :11446 or :11442 would answer a look.
- Whether teacher statements and the reply hint reached a live prompt; whether a term report is due.
- Whether the three 12-18 capstones meet the J-5652 / J-5788 / J-5761 read conditions; none of those reads was done.
- Listening: the offer count in F-7000 and the feature extractor tests were not re-run.
- Cause of the level 5 to 6 jump in maths, and of the high spiral share.
- Why `reading_state.json` holds only 35 books; how many of the v1 40 were finished.
- How the follow line uses the whole-note claim since 12-15.
- Fieldcraft and sky code paths were not traced line by line; `core/sky.py` behaviour not run.
- No test suite was run for any plan.

## Gap check pass 1 (second checker, 2026-12-20, about 11:10 to 13:20 with a pause)

Read-only. No model calls. **verified** = opened, queried, grepped or ran; **inferred** = reasoned from that.

### Corrections to the report above
- **Epistemics r = -0.03 should not be quoted.** `bootstrap_report()` gives 6 clean pairs, all scored wrong, so no correlation can be computed (32 legacy tier4 rows excluded). The "Test answered" line and the table row are not supported on clean data.
- **`key_facts` are not cut at 300.** `tier_c_whole` is true in `data/flow_switches.json`.
- **Study notes are no longer handed back as grounds.** `own_not_grounds` is on (`core/follow_own_material.py`).

### New findings (most important first)
1. **An understanding note states the opposite of its book** (verified). The 12-03 Buller note says female Kiwi "exclusively perform egg-laying and incubation while males care for the young". The source text it was made from says the male bird alone does the incubation and takes charge of the young.
2. **Capstone essays repeat whole paragraphs** (verified). Wake-Robin (12-18): chapter 6 of 6 repeats 3 paragraphs of 5 of 6. Deadfalls: "Processing and Tools" 2 of 2 repeats 3 paragraphs of 1 of 2. Garden Pests: none.
3. **Capstone essays still mix in other books** (verified). The Wake-Robin essay gives Buller's New Zealand Blue Duck with no source (King Penguin is attributed). The Garden Pests essay tells Meloe, Clythra and Phanaeus material inside the pest manual essay, mostly unnamed. Source labels are on (launcher line 423).
4. **The composition retry does not show him his own tune** (verified, `nodes/inner_monologue_node.py` `_music_lesson`). The retry asks him to "Rewrite the whole piece, corrected" but sends only the faults, the ABC method hint and the brief.
5. **Follow line night judging is far behind** (verified from log and files). About 2,000 runs queued (2,373 wait files); 222 judged in the logged passes since 12-12, 13 to 17 in each of the last two. 324 of the 337 study claims since 12-15 are in that queue.
6. **Reading history reset** (verified). Only 35 books in `reading_state.json` because the file was all NUL after the 11-24 crash (also found in memory_2.md). Snapshot `data/_snapshots/daily/20261122` has 398 entries.

### The 22 items
1. **Witness:** resolved. `GET http://LAN-HOST:11441/api/tags` returned 200 in 0.12 s, listing command-r7b. Generation not tried.
2. **bootstrap_report:** resolved. n_accuracy 15, n_stability 1592, n_pairs 6, all incorrect, pearson null.
3. **Live days since J-3106:** resolved. Cutoff 11-07 20:32. 38 calendar dates have log lines; about 508 distinct clock hours, against the J-5243 gate of 1440 live hours (my count, not the job tool's). No tier3_model or tier4_user row since the cutoff. The defeater is not due yet.
4. **Listening and features:** resolved. `scripts/test_audio_features.py`: PASS. 0 hits for the 12 listen phrases since 09-10 13:00 (61,593 monologue rows, 65,219 hands rows). Record line in 50 of 524 prompt samples since 12-01, 14 of 264 after 12-12. F-7000's 46 of 314 does not reproduce exactly from the file as it is now (I get 36 of 260 for that window).
5. **D-0010 checks and prompt:** resolved in part by substitute. The 14-check script was in another session's scratchpad and was not found. Re-checked: compose keys accept an abc reply, maths keys reject it; `grade_abc` accepts a good tune and rejects a short bar; daily cap is read in `compose_due`. System prompt: "You are at your music lesson, composing..." plus JSON schema; user = `compose_task()["brief"]`. The gauge filter leaves it unchanged. No copy of a sent prompt is logged, so this is from code. 10 of 15 compositions fail, all with bar-length faults.
6. **Eye seat:** resolved. `data/eye_engine.txt` is absent; `dreamer_engine.py --eye` says `moe`, so the seat is :11442 (gemma-4-26b, vision true). :11442 was down at about 11:15 (supervisor restarts) and was back by 13:15. :11446 is not running, as expected. No look was made.
7. **GRAY "sketch the swallow":** resolved. GRAY never routes (`core/dispatch.py`), and there is no GRAY judge for it. The live `deed_vote` switch could promote such a sentence if two readers agree (inferred); it would go to the old `sketch` hand, not `draw`. 1,503 deed_vote rows contain no sketch sentence.
8. **Hints 21 to 40 and way down:** resolved. Served text differs from the doc table at 21, 27, 31, 32, 34, 35, 36 (clarifications, as the doc says); 40 is built from the hints of 29, 31, 34, 36, 39. `_test_J5982_math_waydown.py`: OK (temp stores).
9. **J-6035 and retiring the old rating:** resolved. F-7304 matches the report above. J-6035 script exists; D-1377 was ruled "Redesign". I saw no decision or job about switching off the old per-item rating (not an exhaustive search of every row). Outputs `docs/lab/J-6035_data/report.json` were not reopened; relied on F-7304 text read from the ledger.
10. **Follow line and whole-note claim:** resolved. All 337 study claims since 12-15 are multi-sentence (whole note boards). Across 554 claim files queued for the night, the note's own fragment is in grounds 0 times and in the separate "own" section 2 times. So it can be shown back as his own words, not as support.
11. **Section 4 consumers:** resolved. evidence_recall (now moved to "own"), grounded_learning, essay gather, diegetic learn, memory_edges, curiosity_flow, curiosity_node, night, couriers, wandering, sleep replay and harvest_tablet are all still present; several line numbers have moved. `source_model` still gives `study` the default strength 4. Subconscious world material checked from comments only.
12. **tier_c_whole:** resolved. On.
13. **Teacher text in prompts:** resolved for idle prompts. 4 statements reached his percept trail and memory on 12-18. None is in any captured idle prompt on 12-18, 19 or 20 (3,068 rows), nor the "If I disagree" hint. The next idle prompt after each came 10 to 47 minutes later. 0 "To my teacher" thoughts, 0 challenges. Other prompt types are not captured.
14. **teacher_checks.py:** resolved. 4 pieces; spread zero on 0.75 of them; words copied from the teacher 0.0; objections 0. Term report not due: 4 of 20 pieces, or 28 days, about 01-15.
15. **Maths 55% to 100%:** resolved. Level 5 was 85 to 93% on 06-17..19, fell on 06-20..22 (about 40% blank answers, 200 a day), and recovered on 06-23, the day of the blank retry and the new 95% window gate (code comments). Level 6 is small-number division or a + b x c, much easier than level 5's two-digit products. Why wrong (not blank) answers also rose on 06-20..22 is not recorded.
16. **du_pulse gauge:** resolved. `scripts/du_pulse.py` about line 1118 prints "believes X vs measured Y". No computed gap number.
17. **Spiral share and suggestions:** resolved. School history: 52 breadth, 47 spiral. `request_book` returns None inside its 1-hour fetch cooldown, so a breadth pick fails and the next try rolls again while a spiral needs no fetch (inferred cause). Suggestions: 14 distinct showings in captured prompts, 0 followed by reading that book within 6 h. The line also reads "what occupies I now".
18. **v1 40 books:** resolved. At 11-22: 25 finished, 15 with no entry. Two of those 15 are at 100% now. So 27 of 40. Missing entries today are from the 11-24 loss.
19. **J-5652, J-5788, J-5761:** resolved as far as data allows. J-5788: 3 capstones read by script and spot read, repetition in 2 (finding 2). J-5761: other books' facts in 2 (finding 3). J-5652: **cannot be read yet**; the 12-18 rows have no per-group field (logged from 12-19, no capstone since).
20. **Sky and fieldcraft paths:** resolved. `sky.look_up` runs for "look at the sky" in garden and shore, renders correctly (run at a night time) and appears in the hands trace. Only the almanac chart or find_south teaches names; `garden_knowledge.json` has no `sky_` key, so the Cross has never been named. Fieldcraft: deed to `act_from_thought` to guarded ledger and state writes; ledger rows to 12-18.
21. **Understanding fragments:** resolved by sample. 645 stored; 38 of 3,808 captured idle prompts carry one (26 distinct); 490 of 53,808 evidence candidates. 3 notes compared with sources: 1 wrong on a central fact (finding 1), 2 no error seen in the parts I checked. Too small for an error rate.
22. **Hot lane:** resolved. :11433 listening at 11:10 and 13:15 (supervisor restarted it; "hot_llama recovered").
