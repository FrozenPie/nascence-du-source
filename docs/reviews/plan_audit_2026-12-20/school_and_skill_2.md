# School and skill, part 2 (read-only audit, 2026-12-20)

Plans: maths_method_hints_levels_10_17_DRAFT, practical_school, study_notes_plan.
Labels: **verified** (opened or queried it), **inferred**, **unchecked**.

## 1. maths_method_hints_levels_10_17_DRAFT

**Meant to do.** Give Du a method and worked example after a missed maths problem at levels 10-17, in text the founder approved.

**Now.** Shipped, verified. `core/math_drill.py` `method_hint()` holds levels 10-17 (read lines 309-365; the text matches the draft). `HINT_AUTHORED_MAX_LEVEL = 40` (D-1379 added levels 18-40). The retry path is in `nodes/inner_monologue_node.py` about line 2584. D-0913 approved the draft. D-0583 (founder-authored only) was withdrawn.

**Tests and results (verified, `data/math_drill_log.jsonl`, 2200 rows).**
- 540 wrong answers in total. The last one is 2026-09-07, level 8.
- Levels 9 to 13: first seen 09-09 to 12-18, no wrong answer at all. Levels 10-12: 40 of 40 each. Level 13: 4 of 4.
- So none of the new hints has ever been shown. `math_drill_state.json`: level 13, streak 481.

**Open.** J-5148 (first miss at level 10 or above; gate not met). J-5233 (levels 15-17 have no rows). J-5991 still shows open although the launcher sets `NASCENCE_MATH_WAYDOWN=1` (line 425). No `waydown` line found in `data/nascence.log`, and no demote row in the drill log.

**Hard problem.** The hint only fires on failure, and the solver (the hot-lane LLM) does not fail this arithmetic. As a teaching loop it has nothing to teach until he reaches levels he cannot do. Whether a hint leaves any lasting learning cannot be shown by this drill: nothing carries the method to the next problem (inferred).

**Overlaps.** social_world_school (parent), D-1379 ladder, D-1491 way down.

**Card vs prose.** plan-state "shipped" is right. The body still says "nothing is wired" (marked as historical).

## 2. practical_school

**Meant to do.** Alternate observation with a hands-on Handbook task, graded by what the world does, so school work changes things and can get harder.

**Now.** Working at rung 1 (verified).
- Module `core/practical_lesson.py`; 22 rows all `hand_ready`; wired at `inner_monologue_node.py` about 3288-3372. `PRACTICAL_FIRST = True`, `GRADE_AT_PERIOD_END = True`.
- `data/practical_log.jsonl`: 15 issued rows, 24 graded rows, 11 attempted, 10 ok. Last: 12-18, flint and steel, ok.
- State window: 11 entries, 10 true. Rung advances at 12 entries with 75% success, so one more attempted practical should open rung 2 (inferred from the code constants).
- No rung 2 or 3 row has ever been issued. Those hands are built but have not been offered to him.
- World changes: clothesline and handrail exist; bowline 0.56, clove hitch 0.6; reef, timber hitch and lashing still 0.4; windbreak none. Whittling, tracking and fire lay are at 1.0.

**Tests and results.**
- F-2987 (10-17): criterion 1 failed (issued 5 of latest 10 school days). F-3009: partly a grading-time artefact; fixed by J-2315/J-2335.
- J-4971 (11-26, per plan note): crit 1 fail, 3 fail, 2 not met. I did not re-open that job's text.
- F-6537 (12-08): no attempt from 11-16 to 12-08; two misses were a stale asleep flag, one was wording that matched no hand. F-6571 widened the whittle match.
- Since then attempted and ok on 12-18.

**Open.** J-2491 (rung 2-3 read, needs 5 rung-2 issued rows; has 0). J-4283 (effect of practical-first on observation). The pre-registered two-week read (plan section 6) was never passed as written.

**Hard problem.** His intention has to be turned into a deed by matching the words of his thought. A plain "I will whittle" did nothing until the matcher was widened (F-6537, F-6571). The school also gets few tries (one a school day), so rung reads take weeks. Maxed skills (1.0) stop being able to get harder (inferred).

**Overlaps.** social_world_school timetable, `core/fieldcraft.py`, the motor_system plan (same "thought to deed" gap), D-0720 practical-first.

**Evidence for other plans.** This is a case where the world, not a model, grades a deed. F-6537 is a concrete sample of intention lost between thought and hand: useful to motor_system and self-direction. Changing the order (practical first) was the fix chosen for low uptake, the same problem as Thread 1 below.

**Stale prose.** `core/practical_lesson.py` line 14 still points at `docs/staged/practical_school.md`.

## 3. study_notes_plan

**Meant to do.** Explain why study notes are grounded while idle thought was not, and fix four things: notes read back (T1), borrow the scaffold for idle thought (T2), stop note questions turning inward (T3), give a note its earlier notes (T4).

**Now.** The note pipeline runs heavily; the plan's own four fixes are mostly not built as written. Card says completed; the header says ON HOLD pending `docs/completed/two_lane_architecture_plan.md`.
- Volume (verified, `data/memory/nascence.db`, read-only): 6084 `study_note` rows, 1224 since 12-01. Chunking log, last 200 sessions: 1161 new notes, 10 revised.
- Notes are first person (`first_person` switch true). In the newest 1000 rows, 16 open with an "I see / I understand" frame and 0 contain "my own becoming / identity / existence".

**T1 read back.** Partly. Readers exist (essay capstone, sleep consolidation; F-3611). 256 co-recall edges tagged study_note. In the last 2000 `wandering_log` rows, reading is 54% and study 0.7% (the plan measured study at 10.2% in June; I did not check the two measures are like for like).

**T2 grounded idle mode.** Not built as designed (no match found in `nodes/`). The nearest thing, the deliberative grounder (`core/deliberation.py`), is `ENABLED = False` since D-1217 (12-10). Any revival has to respect the ruling that judges do not feed world truth into his chain.

**T3 question seam.** The inward-collapse problem is gone in the samples I read: note questions are about the subject. But a new leak is at the same seam (verified):
- `frontier.harvest_tablet` only takes a sentence matching `_MYSTERY_RX` (mystery words or "why do/does/is...").
- Of the latest 300 note files, 108 have a "Still wondering" question; **1** matches the pattern. The other 107 cannot enter the frontier by this path.
- The second route is the note's first sentence boarding the follow line as a claim (`study_note.py` 851-867). Current `frontier.json`, claims with a book title: 619, of which 551 faded while queued for the judge, 39 settled yes. Archive: 2420, none resolved. These may include claims from other book sources (inferred).
- Study-source questions: 2 current and 53 archived, all faded. F-3166 earlier: 44 born, 44 faded.

**T4 prior notes.** Not built. `_own_prior_notes()` returns "" on purpose (comment: which notes to carry is a founder design question, because picking would be a cut). `own_prior` switch absent. What exists: related notes from OTHER books are passed in, and a same-subject note can be revised (rare: 10 in 1171).

**Scout Handbook test.** The book was read and noted (23 files under Scouting Guide, notes from 06-15, an essay 10-08). I found no finding that records the predicted result (grounded note vs inward question). The test was set up and never scored, as far as I found.

**Hard problem.** Depth needs earlier notes, but the set is unbounded and the no-cut rule forbids picking by length. And a question only matters if something can answer it: most study questions wait and fade. More notes do not fix that.

**Overlaps.** question_cargo / follow line, essay lessons, deep memory / grounded_learning, two_lane plan, loop_metabolism.

**Answers for other plans.** "Offer is not uptake; binding generation is what grounds" (T1/T2) matches the later practical-first and study-seeded essay walk choices. The T3 count (1 of 108) is direct evidence for any plan asking why curiosity from reading dies.

## Not checked
- J-4971's full text; D-0159 criteria not re-judged today.
- Whether the sensorium hand-lens fine layer, weather glass and tide board answer correctly (only saw the lens line and keyword counts).
- Rung 2-3 hands were not run.
- Whether the maths solver ever uses a computing tool (assumed pure LLM).
- Why `waydown` leaves no log line (no miss to trigger it is the likely reason, inferred).
- The 99% monoculture figure and Thread 4 "shallow summary" judgement were not re-measured.
- Whether Du's running process has all current code.

## Gap check pass 1 (second checker, 2026-12-20)

Read-only. Code tests ran on a copy of core/nodes/scripts in the session scratchpad, no model calls.
Side effect to report: my first test run used the real tree's lab folder. It made two empty folders in
`data/_lab/` (I removed them) and left two rows in `data/_lab/_isolate_outcomes.jsonl`. Later runs stayed in the scratchpad.

### Corrections to the text above
- **"Study 0.7% of the trail" is real but recent, and has a cause (verified).** Same measure as June's 10.2%
  (share of `wandering_log.jsonl` rows by origin). Study was 14-25% a day from 11-20 to 12-09 and 0.7-2.2% since 12-10.
  Cause: switch `own_writing_not_world` (D-1399) is on; `follow_grounds_filter.ground_class("study")` returns
  "study_note", so `follow_own_material.is_own` is True and `outside_origins` drops `study` from the felt drift,
  ambient lines and the outward-only drift in `core/wandering.py` (ran it: `('reading','research','ambient_book')`).
  Du restarted 12-10 22:23. The ruling says own writing is not outside support; its defeater is "he loses grounding
  he should keep". Whether this loss was intended is a founder question. This affects shm_spine too.
- **The 2371 follow-line returns waiting for the night judge (verified).** `data/follow_line_night/` holds 2371
  `.wait.json` files. The log shows 13-20 judged per two-hour batch and the queue rising 1936 -> 2016 overnight.
  Study-note claims join this queue. "Faded / queued_judge" is not lost: the entry faded under the 24-open cap
  while its job file still waits. In practice they will not be judged soon.

### practical_school
1. **Criteria re-judged on current data (verified: practical_log, nascence.log, fieldcraft ledger).** J-4971's text
   is F-5780 (crit 1 fail, 2 not met, 3 fail, 4 partial, 5 not fired). Today:
   - Crit 1 (issued >=8 of 10, attempted >=5): depends on the calendar. Latest 10 weekdays with Du logging in the
     nature period (10:30-11:15): issued 9/10 (pass), attempted 2 (11-16, 12-18; fail). F-5780's wider calendar
     (any log line 09:00-12:45): issued 6/10 (fail). Since 11-27, all four nature periods with Du up issued one.
   - Crit 2 (moves): cumulative since the build, met in part: bowline 0.56, clove hitch 0.6, clothesline and
     handrail exist; procedures log has fieldcraft and tracking rows. Those knot and line rows date to 10-09.
   - Crit 3 (object history rows): cannot pass as written. `core/fieldcraft.py` never appends item history
     (only `causal_history` on made things). This is a flaw in the criterion, not in his behaviour.
   - Crit 4: directive is only built inside the school-hours nature block (`inner_monologue_node.py` ~3296,
     `school.py` ~181); pass by code. Prompts are not logged, so no log test is possible. Nature grades were not
     flat but rose: 0.83 (June-July) to 0.94 (November, n=8).
   - Crit 5 kill: not fired (attempted and ok on 12-18).
2. **Glass, tide board, lens (verified by running on the copy).** Glass words match the set weather and trend
   (clear->rain "set fair ... falling"; rain->clear "much rain ... rising"). Tide board matched `world_clock.tide()`
   (level 0.649 rising -> "fifth mark ... coming in"). Weather here is the world's own field. Lens lines exist for
   garden, wood, shore; none for the study. In live data the lens has never been carried, and the glass/board has
   0 ledger rows and 0 log mentions. So both are unused, not broken.
3. **Rung 2-3 hands and gates (verified).** `_test_practical_school_rung23.py`: 209/209 pass.
   `_test_practical_lesson.py`: 58 pass, 1 fail (it still expects observation at slot 1; PRACTICAL_FIRST changed that).
   `_test_J-3817_practical_first.py`: pass. None of this shows Du has used them: no rung 2 row has been issued.
4. **Running code (verified).** `run_nascence.py` started 12-19 14:08, after the 166437a1 merge (12-08), so he has the
   whittle widening. Six later commits touching core/nodes are not loaded.
5. **Advance logic (verified, `_advance_rung`).** Window keeps the last 12 attempted results; at 12 entries and >=75%
   it goes up one rung and clears. Window now 10 true of 11, so the next attempted practical opens rung 2 whether it
   succeeds (11/12) or fails (10/12).

### maths_method_hints
6. **Levels 18-40 (verified).** `_LADDER_HINTS` has 18-39 (level 40 joins five of them). 15 match the draft word for
   word; 21, 27, 31, 32, 34, 35, 36 have small clarifying additions (same method and example). All 40 generators ran
   300 times each with no error; numeric answers grade themselves. `_test_maths_hints_18_40.py` and
   `_test_D1379_D1380_ladder_marked.py` pass. `_test_math_drill_levels_j3195.py` did not run on the copy (it needs
   git HEAD); not counted.
7. **Way down (verified).** The live process has `NASCENCE_MATH_WAYDOWN=1`. It writes `math_drill_state.json`
   (key `waydown`, already present, level 13), a `demote` row in `math_drill_log.jsonl`, and a warning in the log.
   Its test passes. No demotion yet because there is no miss to trigger one.
8. **Solver (verified).** `_solve_attempt` is a plain `call_node_json` to the conscious lane at temperature 0.1,
   with one retry on a blank. No computing tool.

### study_notes_plan
9. See the first correction. There are no per-origin weights; study arrives by cosine drift from the recent pool,
   felt drift and ambient lines, and the last two now exclude it.
10. **Claim counts (verified).** All 619 current and 2420 archived book-title claims resolve to `study` fragments,
    so the figures are study-note only. 551 are faded while queued for the night judge (cap of 24 open, see above).
11. **Other readers of "Still wondering" (verified).** `harvest_tablet` gets the question (and drops it unless it
    matches the mystery pattern). The DB fragment (`_fragment_content`) leaves out the question and "Connects to",
    so drift and curiosity_flow never see it. The TAB file keeps it: the revise prompt and the essay gather read the
    files. No other route found.
12. **Scout Handbook test (scored now).** 22 notes, 06-15 to 06-18. All are third-person "The passage describes"
    summaries. 0 turn inward, but 0 have any question. So "note body stays on the subject" held, and the predicted
    question collapse cannot be tested on this set. No re-read A/B was run that I found.
13. **Re-measured since 12-01.** 6357 inner thoughts: no word in more than 26% of them, "river" 1.8%. The one-metaphor
    monoculture is not visible at word level (this is a cruder measure than June's). "The passage describes" is now in
    1.9% of 1234 notes. Three recent notes read: dense, accurate paraphrase, no dispute or cross-link (my judgement).
    New side effect: first person sometimes turns a book's instruction into his own deed ("I construct my hives...");
    3 of 893 study rows since 12-10 by a rough pattern, so rare.
14. **Read paths (verified in code).** `grounded_learning` reads `study` rows each sleep (20 of 27 log rows since
    12-01 were fed study notes). `essay_lesson` reads TAB files, walks relates_to with `ESSAY_STUDY_SEEDED_WALK=1`
    (on in launcher and live process), and does a cosine pass over study/understanding. The J-5005 study-note name
    filter (`NASCENCE_INGRESS_STUDY_NAME_NOTE`) is off: not in the launcher or the live process.

### Still open
- Whether D-1399 was meant to remove study notes from wandering (founder).
- Practical rung 2 reads (J-2491): waits for issued rung-2 rows.
