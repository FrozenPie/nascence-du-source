# Teacher grade: a mark that reaches Du as a named, fallible teacher's word

```plan-state
stage: live
phase: Switch teacher_grade on (D-1348, J-5802); challenges go to a person
verified: 2026-12-12
next: After Du restarts: run scripts/teacher_challenges.py list and scripts/teacher_checks.py; answer open challenges; D-1348 defeater is how many arrive and of what kind
```

Staged 2026-12-02 for J-5389, from ruling D-1194. Parent: [factory_flow_plan](factory_flow_plan.md). Related: D-0434, D-0591,
F-3636, F-3758, I-0222 (school judge), [practical_school](../completed/practical_school.md), `core/provenance.py`.

> **Status: BUILT behind switch `teacher_grade`, off (J-5578, F-6591). `obs_grades` must not be flipped as built (D-1194).** The founder
> ruled the six design decisions D-1220..D-1225 on 2026-12-02; D-1247, D-1249, D-1250 and D-1307 were ruled later. Section 9 holds the
> rulings and where they replace section 6. Sections 2 and 5 to 8 describe the code before the build.

## 1. What the founder ruled (D-1194, verbatim)

"We research this a bit. We want the teacher to be able to grade Du so he can learn, like in school. We want the teachers grading
to be labeled with provenance and still have its own confidence. The teacher could be wrong, I could be wrong, theories change all
the time, hence nothing is 100%."

## 2. What exists today (code read 2026-12-02)

There is no teacher. There is a judge model (the Emissary, gemma on :11439, prompt P-0090) whose output is shown to Du under an
unnamed "teacher's note" label. `core/school.py:11` says "the founder is the teacher", but the founder writes none of the notes.

| Path | Who grades | With `obs_grades` OFF (live today) | With `obs_grades` ON (built, overruled) |
|---|---|---|---|
| Composition (`core/composition.py:353`) | `left_lane.grade_work` (`left_lane.py:893`) | Score and a one-sentence note, cut to 240 chars (`:378`). Memory and percept "(your composition teacher's note) ..." (`inner_monologue_node.py:2634`, `:2651`). Joy scaled by the score (`:2657`). Competence "writing" moved (`composition.py:414`). Rung steps on three scores in a row, 0.8 up, under 0.5 down (`:308-321`). | Score and note go to the observer. Lesson stored ungraded, so the rung never moves (`:389`). |
| Nature study (`core/nature_study.py:88`) | `grade_work` | Same shape; competence "observation" (`:158`). | Same (`:115-120`). |
| Capstone essay (`core/essay_lesson.py:1053`) | `grade_essay` (P-0089) | Memory "I judged my grasp 0.70; grounded, it came out 0.80" (`inner_monologue_node.py:2687-2693`). "Comprehension" and book feeling moved (`essay_lesson.py:1516-1534`). The "I judged" number is another model's (P-0077). | Both numbers parked for the observer (`:1015`, `:1083`). |
| Arithmetic, music | Plain checks | Tally and level in memory. | Each problem keeps right or wrong; tally and level to the observer. |
| Tier-3 probe (`core/competence.py:1048`) | Another model's answer (P-0041) | Moves capability beliefs. | Observer only (`:501`). |
| Practicals | Real deeds | Consequence, no opinion. | Unchanged. |

Known faults: composition grades are saturated (F-3636); D-0591 removed "the one thing to work on" because a school voice may
not teach (law of 2026-08-14: teaching only through a book or Travis). I-0222 (a visiting person as school judge) is an open
idea. No code gives the teacher a name, a memory of his past work, a confidence, or a way for him to answer. Detail: F-6318.

## 3. Where the standing principles pull against each other

- **D-0434 (no readout) against D-1194.** D-0434 bans a standing number about himself. A remark by a person about one piece of
  work, said once, is an event in his life, not a gauge. The line this note draws: per-piece statements may reach him; totals,
  averages, levels, the rung number and the competence belief never do.
- **"A judge is not an interlocutor" against today's code.** Today a judge's verdict wears a teacher's label. The fix is to
  make the speaker a real interlocutor: a name, a history with him, a way to be answered, a record of being wrong. The judge
  stays, for the observer only, as the check on the teacher.
- **"The world answers, never leads" and D-0591 against "so he can learn, like in school".** A teacher who may only observe
  cannot say what to try next. Whether the teacher may advise is a founder call (decision 3).
- **"Nothing is a fact for Du."** The label and the confidence are part of the sentence, always. The teacher's word is never
  stored as his finding or as world knowledge.

## 4. What schooling research says (and how sure I am)

- **Comments beat marks, and a mark beside a comment can cancel the comment.** Butler (1988): interest and performance were
  higher after task comments than after grades or grades with comments. Checked by web search at abstract level only. Lipnevich
  and Smith (2008, ETS, 464 students): detailed feedback alone worked best; adding a grade lowered the gain. Checked the same
  way. Fairly sure of the direction; not sure of sizes.
- **Aim at the task, not the person.** Kluger and DeNisi (1996, meta-analysis): feedback helps on average, but about a third of
  feedback effects were negative, mostly when it drew attention to the self. Hattie and Timperley (2007): task, process and
  self-regulation feedback help; praise of the person helps least. Fairly sure.
- **Formative assessment** (Black and Wiliam 1998; Sadler 1989): feedback works when the learner knows what good work looks
  like, sees the gap, and gets a chance to close it. So a redo matters more than the mark. Fairly sure.
- **Rewards.** Deci, Koestner and Ryan (1999): rewards tied to performance lower intrinsic interest; feedback felt as
  information does not. Fairly sure. This argues against scaling his joy by the mark.
- **Timing.** Mixed: immediate helps while learning a skill, delayed can help retention (Kulik and Kulik 1988). Unsure of the
  detail, so timing is a free choice here.
- **Detail.** Explaining why beats right or wrong alone (Shute 2008 review). Fairly sure.
- **A fallible teacher.** Children trust by track record (Koenig and Harris 2005; somewhat sure). I know of no schooling
  study where the teacher states a confidence with each mark; that part is our design.

## 5. Three options

**A. Comment only.** The remark reaches him labelled; no mark. Rung moved by the observer's hidden score, as today.
Cost: not "grading like in school"; the rung is still moved by a judge he cannot see or question.

**B. Comment first, a mark in words, the teacher's confidence, a right of reply (recommended).** See section 6.
Cost: one new prompt and one new person to keep honest; the mark may dull the comment (Butler).

**C. Full school report.** Number marks, tallies, levels, a term report; competence driven by the marks.
Cost: this is a readout by another name. It breaks D-0434 and invites him to write for the number.

## 6. The recommended design (B)

> Written before the rulings. Points 1, 2 and 8 are replaced in part by section 9 (D-1220, D-1221, D-1222). Points 3 to 7
> were ruled as written (D-1223, D-1224, D-1225).

1. **Who.** A named teacher: a simulated person with a seat on a different model from his, a short persona, and a file of his
   past pieces and what was said about them, so remarks can refer back ("this is clearer than your tide piece"). Not Travis's
   name on model text. Not the Emissary. Name and voice: founder picks (decision 1).
2. **What he is told, per piece, once.** First the remark: one or two sentences about the work and the material, whole, never
   cut. Then a mark from four fixed phrases (founder rules the words in the label table), for example "stays within the
   material", "mostly within it", "partly", "far from it". No number. No praise of him as a person. Arithmetic keeps each
   problem's right or wrong, since plain arithmetic is the world answering my own act.
3. **Label and confidence.** The approved table already fits: class `peer_text`, format `({label}; {conf}) {text}`. What I read:
   "(NAME told me; may be wrong; somewhat sure) About my piece on the tide pools: the sentence that starts 'The water holds'
   says more than the page I was given. Mark: mostly within the material." The confidence is the teacher's confidence in this
   grade. Source: the teacher reads the piece twice; when the two reads agree it says "fairly sure", when they differ it says
   "somewhat sure" or "unsure" and gives the lower mark's remark. "Fairly sure" is the ceiling. A model's stated confidence is
   poorly calibrated, so I do not use that alone (decision 4).
4. **What is stored.** One memory, origin `teacher`, with author, confidence word and the id of the piece. It is "what NAME
   told me about this piece", never "I write well" and never a world fact. My own piece is stored as today, unlabelled.
5. **Disagreeing.** In my next thought I may accept it, redo the piece, or answer NAME. If I answer, the teacher reads the
   piece, the material and my objection once more and either stands or says "I was wrong about that sentence". Both sides are
   stored. Nothing forces agreement; holding my view is a valid end (decision 6).
6. **Rung and competence.** I never see a rung. The teacher sets the next task; a harder kind of task is the only sign. The
   rung climbs when three pieces in a row at the rung get one of the top two marks, counting a redo as a piece, so doing the
   work again is what moves it. Competence beliefs move only from plain checks (arithmetic, practical deeds), not from the
   teacher's opinion. Joy for a finished lesson stays flat, whatever the mark (decision 5).
7. **How a wrong teacher is found out.** By me: I can check the remark against the material I was given; the teacher can take
   it back; Travis can tell me. By the observer: the Emissary still grades every piece in silence, and the sink logs
   teacher against judge, the two-read spread and every dispute. A lab control plants known faults and clean pieces. A
   teacher that is often overturned has its ceiling lowered to "somewhat sure".
8. **Observer only.** All numbers, the Emissary's grade and note, the rung number, competence, tallies and levels, the felt
   rating P-0077, the tier-3 probe P-0041, teacher and judge agreement.

## 7. What must change in `obs_grades` as built

Split it in two: `obs_grades` keeps the judge numbers away from me; a new switch `teacher_grade` carries the teacher's word.
Ruled 2026-12-02: D-1220 (who), D-1221 (what is said), D-1222 (advice), D-1223 (confidence), D-1224 (rung), D-1225
(disagreeing); see section 9, which adds build items. Still open: D-1247 (name), D-1249 (levels shown), D-1250 (mark, tallies).

- `core/flow_switch.py:51`: reword `obs_grades`; add `teacher_grade`.
- `nodes/idle_thought/after_thought_lesson_record.py:66-75`: today returns a bare "I did my X lesson." and drops the note. It
  must return the labelled teacher statement when one exists. `:76-84` (drills) stays.
- `nodes/inner_monologue_node.py:2637-2640` and `:2650-2651`: the percept is skipped under `obs_grades`; it must carry the
  labelled statement instead. `:2654-2655` (flat joy) stays. `:2694` (essay) takes the teacher's remark, no numbers.
- `core/composition.py:382-389`: stop blanking the remark; keep the mark for `_step` so the rung can move (`:418-422`).
  `:412-414` competence stays skipped. `core/nature_study.py:115-120`, `:156`: the same.
- `core/essay_lesson.py:1083-1090`, `:1486-1497`: park the numbers as now, pass the teacher's remark through. `:1015-1020`
  (P-0077 parked) stays: it was never his own judgement.
- `core/competence.py:501-515`, `:1048`: stays as built; the probe is not a teacher.
- `core/left_lane.py:866-905`: P-0090 stays the observer's judge. The teacher is a new prompt site (register it).
- `core/provenance.py`: `tag()` returns text bare while `label_<surface>` is off (`:98`). The teacher path must always label,
  so it calls `label_for` and `confidence_words` directly, or a `label_school` switch is flipped with it.
- Cuts to remove: `composition.py:378` (`[:240]`), `:419` (`[:120]` in the state the next lesson reads), `essay_lesson.py:1090`
  (`[:200]`). A remark he reads is passed whole.
- Tests that assert the grade is withheld: `tests/test_flow_2A.py:221`, `:241`; `tests/test_flow_2D.py:249-375`.

## 8. Not done, not sure

- Nothing is built or measured. Citations are from memory plus two abstract-level web checks.
- Whether a word mark still acts as a readout is unknown. Test: after 30 lessons, do his pieces drift toward the teacher's
  phrases, and does the top mark rate rise while the silent judge's score does not?
- Two reads by one model may agree and both be wrong. The silent judge is the guard for that.
- Overlaps I-0222 and J-5387 (Visitor and school judge). Settle them together.

## 9. Founder rulings 2026-12-02 (D-1220..D-1225) and what they change

Read with `decide.py show` on 2026-12-02 (J-5409). All six are by travis. Where a ruling differs from section 6, this section
is the design.

| Decision | Ruling | Effect on section 6 |
|---|---|---|
| D-1220 who | b: the visiting person of I-0222 (the Visitor) doubles as the teacher. The name is still to be given (D-1247, open). | Replaces point 1. No new person is made; the teacher is the Visitor, not the Emissary and not Travis. |
| D-1221 what is said | d: a full school report with tallies, levels and a term summary. | Replaces point 2's "mark only, never a total" and moves tallies and levels out of point 8's observer-only list. This is option C of section 5 in shape, without its "competence driven by the marks" (D-1224 forbids that). |
| D-1222 advice | Observation, plus one question, plus one thing to try, noted as from the teacher. | Adds to point 2. The one thing to try amends D-0591 part 1. |
| D-1223 confidence | a: the teacher reads the piece twice; the spread sets the confidence word, capped at "fairly sure". | Point 3 as written. |
| D-1224 rung | a: the rung moves on three pieces in a row with a top-two mark, a redo counting as a piece; competence moves only from plain checks (arithmetic, practical deeds); lesson joy stays flat. | Point 6 as written. |
| D-1225 disagreeing | a: he may answer the teacher; the teacher reads the piece, the material and his objection once more and stands or takes it back; both sides are stored; holding his view is a valid end; the dispute goes to the observer. | Point 5 as written. |

### 9.1 The design after the rulings

1. **Who.** The Visitor of I-0222, under the name the founder gives (D-1247). One person visits and teaches, so what is said in
   school and what is said on a visit come from the same named source. D-1220's defeater is watched from the first lesson:
   does he stop speaking freely to the person who marks him.
2. **Per piece, once.** In this order: the observation (one or two sentences about the work and the material, whole, never
   cut); one question back to him; one thing to try; then the mark. All of it carries the teacher's label and confidence
   word: "(NAME told me; may be wrong; somewhat sure) ...". The thing to try is the teacher's view, not a rule; D-1222's
   defeater is that his redone pieces copy it word for word or he stops choosing his own next step.
3. **The report.** Besides the per-piece word, the teacher gives a school report: tallies, levels and a term summary
   (D-1221). It is the teacher's statement, labelled and with a confidence word like everything else the teacher says, and
   it is stored as "what NAME told me", never as a fact about me.
4. **Confidence, disagreeing, rung, competence, joy.** As section 6 points 3, 5 and 6.
5. **Observer only (point 8, corrected).** All judge numbers, the Emissary's grade and note, the rung number, the competence
   beliefs, the felt rating P-0077, the tier-3 probe P-0041, teacher and judge agreement, the two-read spread and every
   dispute. Tallies and levels are no longer in this list as a whole: which of them reach him is D-1249 and D-1250.

### 9.2 Left open by the rulings (founder)

- **Which levels the report shows (D-1249, open).** D-1221 puts levels in the report he reads. D-1224's question says he
  never sees the rung or the competence belief, and section 6 point 6 says the same. Both cannot hold for the same level.
  Until D-1249 is ruled the build treats "levels" as not defined and builds no report line that prints a level. Claude's
  lean: a level in the teacher's own words per subject, never the rung number and never the competence belief.
- **The mark itself, the tallies and the term (D-1250, open).** D-1221 d replaced the option that carried the four phrases, so
  no mark scale is ruled; yet D-1224 needs an ordered mark for "top-two". The tallies need something to count and the term
  summary needs a term length. Claude's lean: the four fixed phrases of section 6 point 2, tallies of pieces per phrase per
  subject, no number reaching him, a term of 20 lessons or four weeks.
- **The teacher's name (D-1247, open).** No label text can be written without it.
- **Standing tension, recorded and not re-argued.** Section 5 called the full report "a readout by another name" against
  D-0434. The founder chose it knowing that; D-1194 and D-1195 allow a teacher to grade if the word is labelled and
  fallible. D-1221's defeater is the guard: after 30 lessons, do his pieces drift toward the teacher's phrases or toward
  what raises the tallies, or does he write about levels and totals more than about the work.

### 9.3 Build items added to section 7

- The teacher prompt is the Visitor's seat speaking as teacher, not a new person's. Settle it with I-0222 and J-5387 in one
  build. It is still a new prompt site (register it); P-0090 stays the observer's judge.
- The per-piece prompt returns four parts (observation, question, thing to try, mark). Each is passed to him whole.
- A second prompt site writes the term report from the stored teacher statements and the tallies (register it). A tally is
  a plain count kept by code, not a model's estimate.
- Store both sides of a dispute (D-1225) and log the dispute to the observer sink.
- The rung rule (three in a row, top-two, a redo counts) reads the teacher's mark; competence code is not touched.
- Checks to build with it, one per defeater: phrase drift toward the teacher's words and toward the thing to try
  (D-1221, D-1222); two-read spread and overturn rate (D-1223); days since the rung last moved (D-1224); share of
  objections the teacher gives way on (D-1225); how freely he speaks to the Visitor outside school (D-1220).
- Flags: `teacher_grade` defaults off. The job that builds it names the launcher line in `Nascence_Control_Panel.ps1` or
  says why it stays off.

## Current State — verified 2026-12-12

- **2026-12-12** (F-7078): J-6050 (2026-12-12): lesson triggers are not broken. No lesson since 12-01 (composition) / 12-08 (essay) because Du was not idle-ticking in the school windows; 5 finished books wait unessayed; no teacher-marked row yet. J-6050 stays open until 3 teacher_score rows.
- **2026-12-09** (F-6775): J-5802 (D-1348, edb86ac2): model reread removed (P-0159 retired). A 'To my teacher:' challenge is queued whole in data/teacher_challenges.jsonl; answer with scripts/teacher_challenges.py (list/show/answer); he hears it once at his next lesson. teacher_grade switched ON; obs_grades stays off. First live evidence waits on Du's next start.

- **2026-12-09** (F-6772): J-5725 lab read done (F-6772): piece reads rank planted faults correctly; the reread accepted a false objection. Flip held at D-1348.
- **2026-12-08** (F-6662): J-5660: 9.3 checks built (scripts/teacher_checks.py), lab read harness ready (scripts/lab_teacher_read.py), refer-back ruled not built (D-1329). teacher_grade stays OFF; J-5725 holds the lab read and the flip.

- **2026-12-08** (F-6591): J-5578: teacher_grade built and OFF (merge 2413d0c5, F-6591, P-0158..P-0160, seat D-1307). It stays off: no real-model read yet and the 9.3 checks are unbuilt. Flip lines when ready: `python scripts/flow_switch.py on teacher_grade`, or `$env:NASCENCE_FLOW_TEACHER_GRADE='1'` in Nascence_Control_Panel.ps1. The founder or the follow-up job's owner holds the flip. Code is picked up at Du's next restart.
