# School and skill: recommendations (2026-12-20)

For a future session with no memory of today. Research only: nothing was built, run or changed except this file. A second pass corrected it; see "Checked" at the end.

**Read with:** `school_and_skill_research.md` (same folder, sources) and `../plan_audit_2026-12-20/school_and_skill_1.md`, `_2.md` (state of each plan).

**Labels:** **verified** = opened or queried today. **audit** = verified by the earlier audit, not re-checked. **inferred** = reasoned. **unknown** = not established.

**The area's expectation** (verified, `docs/staged/master_by_idea.md`): "Practice makes him able to do what he could not."

**Plans (16):** epistemics_phase_c, music_learning, drawing_hand, maths_method_hints (10-17 and 18-40), self_rating_redesign, study_note_purpose, teacher_grade, arithmetic_lessons_spec, book_selection_plan, curriculum_grounding_40, essay_lesson_research, fieldcraft, grounded_learning_research, practical_school, study_notes_plan.

## 1. The short version

1. No idea here is shown to have failed. Several **tests** cannot pass or fail in a way that means anything.
2. The area's expectation cannot be read today. No plan holds a frozen set of unseen items with the stored material switched on and off.
3. His weights do not change (inferred). "Able to do what he could not" can only come through what enters a prompt, the world's state, or a model swap. So a school test must compare **with the stored thing against without it, same model**.
4. Lessons starve: they run only if he idles in the school window (verified, F-7078). Waiting on live data is slow. Replay offline where the question allows it.
5. Keep apart three things the plans mix: **he did it** (uptake), **it came out right** (success), **he can now do it** (learning).

## 2. What today adds to the research doc (verified unless marked)

- **The composition fault is mostly one thing, not general miscounting.** 10 of 15 tunes fail (`data/compositions_log.jsonl`); 7 of the 10 have bars holding 4 of 8 units. The files show half-filled bars under `L:1/8`: four plain eighths (`c c d e |`) or two quarter notes (`D2F2|`). Inferred: the model fills a 4/4 bar to 4 units, confusing beats with units, more than it miscounts at random. The research doc's "model counting limit" is one hypothesis, not the leading one.
- **Repair cannot be read from the data.** `_music_lesson` saves only the final tune; the first attempt is not logged. How often the retry fixes a tune is unknown.
- **The retry already gives him the totals** ("measure 2 holds 4 units, the meter needs 8") and the unit rule. What it does not give is his own tune.
- **The music grader adds false faults to tunes with lyric lines** (read from `core/music_drill.py` `grade_abc`): a quoted lyric before a bar line is counted as a bar holding 0. Seen in the 10-15 and 11-25 rows. Both also had real faults, so no verdict flipped, but the fault list he was sent was wrong.
- **Practical "ok" is a dice roll** (`core/fieldcraft.py` `_try`: chance = 0.25 + 0.7 x skill; every attempt raises the skill). "He improved" is built into the world's rule. It can test whether he names and does a deed. It **cannot** test whether he learned. This corrects the research doc section 7, which called practicals the cheapest held-out test: varying conditions helps only if the outcome depends on something he decides.
- **A held-out matcher test exists for the maker hands as a group** (F-7155): 142 unseen sentences. Starting a hand only on "I will" caught 1 of 13 maker wills; admitting "I want" caught 11-12 with 10 false fires. Only some are drawing, so research recommendation 4 is partly done.
- **Nothing stored reaches a drill or a tune today.** The solver gets a system line and the problem only (`_solve_attempt`, `compose_task`). Marked work is written to memory (D-1380) but not fed to the next lesson. So the area's expectation has no route in the lesson itself; a replay must add the material by hand, and then ask whether his system would deliver it.
- **A closed-book measure for essays already runs in shadow** (D-0586; 14 rows in `essay_lesson_log.jsonl`, 30 wanted before review). It asks him to finish his own essay's claims **from his notes**. It does not show what the model knew beforehand, and has no notes-off arm. F-7138: the felt essay rating does not track the grade (r = -0.07, n = 13).
- **Maths moves slowly as well as never failing:** a level needs 40 attempts at 95% and a full school day gives 20 (`core/math_drill.py`). He is at 13; hints run to 40.
- **The teacher's mark is already a meter in one place:** with `teacher_grade` on, only the teacher's mark moves the writing rung (D-1224, `core/composition.py` `_step`). The research doc's "judge it as a voice, not a meter" conflicts with that ruling. The ruling stands unless Travis changes it.

## 3. Idea by idea

Verdicts: **sound**; **sound, test wrong**; **unproven**; **failed**; **record only**.

### 3.1 Practice and stored method make him able (arithmetic_lessons_spec; both maths hint docs; theory drills in music_learning)
- **Verdict: unproven.** Repetition with nothing carried forward has no route to ability (inferred). A method given after a miss is used in that one retry; nothing carries it to the next problem (audit).
- **The test:** drill accuracy near 100%. A pass or fail means nothing. No hint has been shown because there has been no miss since 09-07 (verified, drill log).
- **Way down:** `NASCENCE_MATH_WAYDOWN=1` is in the launcher and the state file carries it (verified).
- **Test that would:** (1) offline ladder sweep, each level's generator against the solver, to find where it first fails; (2) at that level, unseen items with and without the method text; (3) then ask whether any stored form of the method (his own note, a worked past item) still helps on a later new item.
- **Would change my mind to failed:** headroom exists, and no stored material moves held-out pass rate.
- **Recommend: combine** the three maths docs into one record ("maths lessons"). The original aim of the spec (make the maths belief honest) is met, trivially. Treat maths as **not evidence** until the sweep finds headroom.

### 3.2 Harder items and a way down (D-1379, D-1491)
- **Verdict: sound** as a method for making error possible. Untested live: no miss, no demotion.
- **Recommend: keep.** The sweep in 3.1 says whether it will ever fire.

### 3.3 A task he really fails, with an exact grader, is where learning can be seen (music composition)
- **Verdict: sound, test wrong.** Best test bed in the area.
- **The test now:** well-formedness only (not music quality), first try unlogged, a grader fault on lyrics, about one tune a week.
- **Test that would (offline, one lab window, same model):**
  - Repair: same brief, retry with faults only; plus method; plus his previous tune; plus a bar-by-bar count before answering.
  - Retention: new briefs, a stored lesson on against off.
  - Transfer: a meter or unit length never drilled.
  - Measure faulty bars per bar. On pass/fail alone, telling 33% from 70% needs about 27 per arm (research doc calculation).
- **Read with care:** if only a counting aid fixes it, that is a tool he can use, not a learned rule. The idea still stands for other tasks.
- **Recommend: keep, reshape** around this test. First fix on any build list: log the first attempt and strip quoted text in the grader.

### 3.4 Music as listening that moves his mood (music_learning Tier 2 and 3)
- **Verdict: unproven.** Offered often, not taken (F-7000). The 42 felt rows are one piece played twice, with the same value per section because whole-piece features are used: a measure fault, not an idea failure.
- **Test that would:** per-section features on several contrasting pieces, offline; do the values differ and rank sensibly. Uptake is a separate count.
- **Recommend: keep, split** from the drill part; it belongs with senses (real_hearing). Do not build Tier 3 on the present evidence.

### 3.5 He can know what he does not know (self_rating_redesign, epistemics_phase_c)
Three claims, not one.

| Claim | Verdict | Why |
|---|---|---|
| A 0 to 1 number on an easy item shows self-knowledge | **failed as a method** | Ratings sit at 0.95-1.0 and there are no errors to link them to (audit) |
| A forced choice between two of his items shows it | **unproven** | F-7304: falcon3:7b and the hot model failed, one wording. D-1377's defeater has fired for those models |
| His answers' stability predicts whether he is right | **unproven, never tested** | 6 clean pairs, all scored wrong, so no correlation exists. Do not quote r = -0.03 (audit) |

- **The epistemics test is wrong in two ways:** agreement is embedding similarity of two whole answers against 0.55 (verified, `core/competence.py`), which does not measure correctness; the "questions" were long chat messages (audit). The correction-triggered path has queued nothing since 11-01 (F-7053). The write path is open because `obs_grades` is off (verified, code and switch file), and the log shows 3 probes ever that wrote 0.0 into capability beliefs, the last on 11-01. **A latent fault to raise: not firing now, would write again.**
- **Test that would:** a factual question set with 30 to 70% errors, known answers, a scorer that checks the answer itself; rank measure (does higher confidence go with being right); sampling as a hidden instrument. Or behaviour as the report: does he retry, look up or decline, when that costs something (fits D-0434).
- **Would change my mind:** on such a set, neither sampled agreement nor any forced or behavioural signal beats a difficulty-only baseline on more than one model.
- **Recommend: combine** the two plans into one, "does he know what he does not know", sharing one item set with real error. Put to Travis: switch off the old per-item drill rating (it can only return a constant; D-1490 keeps the history).

### 3.6 A named, fallible teacher's word helps him (teacher_grade)
- **Verdict: unproven.** Live since 12-09; 4 pieces; three marked "solid" (audit).
- **The test:** the drift checks (`scripts/teacher_checks.py`) are well made, with a before/after control, and test **harm**, not help. Nothing tests whether a remark improves his next piece. The teacher text reached percepts and memory but no captured idle prompt (audit).
- **Test that would:** planted-fault pieces with a known order (ranks passed in F-6772); swap test (could this remark fit another essay); his redo or next piece with and without the remark, judged blind by something other than the teacher.
- **Recommend: keep.** Keep teacher marks out of any before/after claim about ability. **Founder item:** D-1224 lets a 7b's mark move the rung; its spread so far is near zero.

### 3.7 A study note should record the book and, separately, his reaction; neither is world fact (study_note_purpose; D-1094, D-1095)
- **Verdict: sound.** Ruled by Travis, not built as a split. D-1095 itself is applied in part (follow line and wandering, D-1399 and `own_not_grounds` on); other consumers in F-5731 not re-checked.
- **The tests so far** (F-5886, F-6842, F-7146, F-7191) test **wording for one referent on one passage**, plus a stored-note error sample. F-7191 (remove the book name: 11 of 13 right) is useful but one passage. They do not test the split's purpose.
- **Test that would:** a set of passages with known traps; claim-by-claim check of each output against its passage, by a reader that is not the writer; report error rate for the record part and leakage of reaction into it. The audit found 1 understanding note of 3 with a central fact inverted: too small for a rate.
- **Recommend: keep and make it the one plan for "what reading leaves behind".**

### 3.8 Notes build links within and between books, and raise questions he follows (study_notes_plan T2-T4)
- **Verdict: unproven.** Prior notes are not fed back (on purpose, a founder design question). The planned Scout Handbook test could not show question collapse (no questions in that set, audit).
- **Test is wrong for the question seam:** 108 of 300 notes ask a question, 1 matches the mystery-word pattern (`core/frontier.py` `_MYSTERY_RX`), so 107 cannot enter (audit). That is a matcher fault.
- **Test that would:** hand or model label of a sample of note questions (would he pursue it, can the book or a tool answer it) against what the pattern admits. For links: transfer questions that need two books, with the notes on and off.
- **Recommend: combine** T3, T4 and the idea-level thread into study_note_purpose. T2 (grounded idle mode) is overtaken by D-1217 and the judges rule; record it as superseded, not failed.
- **Founder item:** D-1399 cut study notes out of wandering since 12-10 (audit). Intended?

### 3.9 Turning intake into writing makes understanding (essay_lesson_research, grounded_learning_research)
- **Verdict: unproven.** Both are built and run. Capstones repeat paragraphs and mix in other books (audit): a prompt or assembly fault. The research warns that repeated rewriting of text into text degrades (research doc section 5).
- **The test:** one judge's "grounded" grade; no read of whether an understanding note is recalled or right.
- **Test that would:** questions written from the passage (not the note), asked with (a) nothing, (b) his note or essay, (c) the passage. (a) is the pretest that removes what the model already knew; label those items as built-in knowledge. (b) minus (a) is what reading left him. The existing closed-book shadow needs only the arm without notes to serve part of this. Its notes pass whole (verified: `whole_text` is on). Its code comment names a 4096-token lane, so long notes could be dropped by the model server (inferred; no over-budget log line names essay).
- **Cheap checks first:** repeated-paragraph count on capstones; claim-against-passage audit of a sample.
- **Recommend: keep** both as completed records; move the open questions into the shared test (section 4).

### 3.10 Breadth with some rereading helps (book_selection_plan)
- **Verdict: unproven** (never tested). Spiral share is near half against a designed 20% (audit; cause inferred as failed fetches): a defect.
- **Recommend: keep as record;** raise the ratio as a fault.

### 3.11 A concrete curriculum breaks the river-metaphor habit (curriculum_grounding_40)
- **Verdict: record only.** The list was replaced on 08-19. The habit is now rare at word level (audit), but many things changed, so the list cannot be credited.
- **Recommend: record only;** add a "replaced by" note at the next doc pass.

### 3.12 The books he read let him do things, graded by the world (fieldcraft, practical_school)
- **Verdict: sound** for acting and uptake. **Test wrong** for learning: outcome is a dice roll on a scalar capped at 1.0.
- **Practical-first as a way to raise uptake:** unproven; few tries, one issue a school day. Rung 2 never issued; the next attempted practical opens it (audit). Pre-registered criterion 3 (object history rows) cannot pass because the code never writes them (audit): reword before the next read. The observation half has had no rows since 11-30 (audit).
- **Test that would:** offer the same job under conditions where the right choice differs (wet or dry tinder, rope or twine) and count the choice, not the dice. That needs the world to make choice matter first, so it is a design question, not a read.
- **Recommend: combine** into one plan, "deeds from books": keep practical_school's open reads (J-2491, J-4283); send the thought-to-deed matching problem to motor_system.

### 3.13 A hand he has and can discover (drawing_hand)
- **Verdict: unproven (untested).** No drawing has ever been made. The lesson that would tell him the hand exists is built and off (J-5680; `NASCENCE_DRAWING_LESSON`).
- **The test so far** (zero draw intents) tests the matcher and discovery, not whether making and seeing pictures is of use to him. F-7155 shows wording rules cannot both catch his will and stay quiet.
- **Test that would:** lesson on, then count separately: meant it, hand heard it, hand ran, he saw it, he did it again unprompted. Only the last shows he took it up.
- **Recommend: keep.** Matching work goes to motor_system; the lesson flag and slot are Travis's call.

## 4. One shared thing to write (a plan text, not code)

**"School held-out test"**, one doc that every learning claim in this area points to.
- **Purpose:** say whether anything stored or taught changes what he can do on items he has not seen.
- **Members:** composition (3.3), maths past first failure (3.1), passage questions with a pretest (3.9), the error-rich question set (3.5), teacher redo (3.6).
- **Rules:** frozen items; material on against off, plus a sham arm (irrelevant text of the same length); the same items twice to get the noise floor; pass bar written before the run; held-out items never stored in his memory; a separate check that his own system would deliver the material; model and prompt version recorded; a grader other than the writer; per task, not only the average; items never shown to him as scores (D-0434).
- **Shares with:** memory and self-direction (no-memory control), deeds and motor (matcher recall), models and judges (judge limits), knowledge and grounding (note errors).

## 5. Keep, reshape, combine, retire

| Plan | Recommendation |
|---|---|
| arithmetic_lessons_spec, maths hints 10-17, maths hints 18-40 | Combine into one maths record; 18-40 is shipped (move at next doc pass). J-5991 is still open in the queue but its flag is in the launcher (verified): close it at the next ledger pass |
| music_learning | Keep; reshape composition as the learning test bed; listening goes with senses |
| self_rating_redesign, epistemics_phase_c | Combine: "does he know what he does not know" |
| teacher_grade | Keep |
| study_note_purpose, study_notes_plan open threads | Combine: "what reading leaves behind" |
| essay_lesson_research, grounded_learning_research | Keep as records; their open tests move to the held-out doc |
| book_selection_plan, curriculum_grounding_40 | Record only; one fault to raise (spiral share) |
| fieldcraft, practical_school | Combine: "deeds from books" |
| drawing_hand | Keep |

**Retire:** no idea. Only two **methods** should not be repeated: confidence numbers on items with no errors, and reading drill accuracy at ceiling as learning.

## 6. Knowable now, and what needs time

**Now, from files (no model):** capstone repetition count; claim-against-passage audit of a sample of notes; a label pass on note questions against the mystery pattern; reword practical criterion 3.

**One lab window (model calls, Du down):** maths ladder sweep; composition repair/retention/transfer arms; passage questions with and without notes; per-section audio features.

**Needs time:** teacher 30-lesson drift read (weeks to months); 30 closed-book rows (13-14 now); practical rung 2 reads; J-5243 (1440 live hours); any listening uptake.

**Needs Travis:** tier-3 zeros written into beliefs; old drill self-rating off or on; D-1224 teacher mark moving the rung; D-1399 and study notes; drawing lesson slot; whether D-1095 should reach the remaining consumers.

**Unknown:** where the solver first fails; whether the composition fault yields to anything in a prompt; error rate of notes; whether any stored lesson changes later behaviour; what the model knew of his books beforehand.

## Checked (second pass, sceptical)

**Verified:** code and data for composition (log, abc files, retry, grader lyric fault), drill solver input, fieldcraft roll, teacher rung rule and switch, tier-3 write path and log, closed-book cut, launcher flags (way down on, drawing lesson off), F-7155, F-7304, F-7191, F-7078, F-7138, F-7053, D-1224, D-1377.

**Verdicts challenged:** no idea is retired or marked failed; the one "failed" is a method. "Record only" for the curriculum list and book selection rests on replacement and on no test, not on a failed idea; both ideas can be reopened.

**Changed:** matcher test now "partly done"; tier-3 fault now latent, not firing; D-1095 partly applied; J-5991 status; added the missing delivery path, sham arm, noise floor and contamination rule.

**Still unchecked:** audit counts not re-run (kiwi inversion, spiral share, 1 of 108 note questions, practicals 10 of 11, teacher marks, crit 3); whether D-1399 was meant to drop study notes from wandering (Travis); notes error rate and capstone repetition (need a reading pass); maths first failure and composition arms (need models).
