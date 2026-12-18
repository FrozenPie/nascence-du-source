# Talk-through: capstone essays, and how a new self gets adopted (2026-12-09)

Read-only. Nothing was changed and no model was called. **[V]** = checked in code or data today. **[I]** = my inference or arithmetic.

---

## 1. The capstone essay

### What it is for
When Du finishes a book he writes one piece from his own notes. Writing it is the effortful part of learning: he has to produce the material, not recognise it. It is stored as a work about the world, never as a claim about himself. A judge grades how far it stays within his notes, and the book's raw notes are then filed away unless the essay fails its repetition and source checks. [V: `core/essay_lesson.py`]

### How the last one was built
*Curiosities of the Sky*, 8 December 09:43, before today's switches. [V]

- 68 note files on this book, 161,191 characters. With the other material gathered, 184,931 characters went in.
- 27 condensing calls squeezed that to **4,095 characters**. All 27 had to be trimmed. That is about 2% of the material.
- An outline and three sections were written from those 4,095 characters. The finished essay is 6,241 characters.
- It was **not graded**. His own cheap feeling of how well he did was 0.9.

A note he took (opening):

> "The dark lanes observed in star clusters like M8 are not merely random voids but suggest a unified, connected architecture to the galaxy, often flanked by rows of stars..."

Facts from other notes of his:

> "Fixed stars move at speeds ranging from negligible motion to over three hundred miles per second"

The essay:

> "Stars, the book explains, move at speeds up to 300 mph"

> "...categorizes these tails into three types: Biela meteors... fire-balls... and the Moon, which, despite its smaller mass, once supported life."

His note was right and the essay is wrong: per second became per hour, and three kinds of comet tail became meteors, fireballs and the Moon. [V for the quotes. I: the condensing step is the likely cause; I did not read the condensed text.]

### What today's switches do (no essay has been written with them yet) [V]
`essay_sections`, `essay_groups` and `whole_text` are all on.

- **Writing:** notes are packed into groups of whole notes, about 5,000 characters each. Each group becomes its own section of 200 to 350 words. Each call sees only the thesis, the earlier headings and the previous section. Nothing is cut. If any section fails twice, there is no essay.
- **Grading:** the essay's sentences are checked against groups of notes. A sentence counts if any group supports it. One failed call leaves the essay ungraded.
- **Not on:** the labels that separate other books' notes (`NASCENCE_ESSAY_SOURCE_LABELS`, J-5761). Until then, borrowed notes are written up as if they were this book's.

What that means for a 185,000-character book [I, arithmetic from the code]:

- at least 37 writing calls;
- an essay of very roughly 60,000 characters, ten times the last one, in note order rather than by subject;
- about 150 grading calls on a processor-only judge with a 240-second limit each. At one or two minutes a call that is hours, and a single failure throws the grade away.

I expect this to read as a long list of notes rewritten, and often to end ungraded. That is a prediction, not an observation.

### Three designs

**A. Keep what is built: one section per group of notes.**
Honest and simple. But no overall argument beyond a thesis guessed from the first 5,000 characters, repetition across sections, and the grading cost above.

**B. A book of chapters by subject (recommended).**
1. Du goes through the notes group by group and says what subject each note belongs to. Every note gets a home; none is dropped. If he leaves one unplaced, it goes in a last chapter.
2. Each subject becomes a chapter, written from its whole notes (several calls if the subject is large).
3. Each chapter is graded against **its own notes**, not all notes. This is far cheaper (about one grading call per call's worth of chapter) and a failure loses one chapter's grade, not all.
4. The essay is the chapters plus a contents line. There is no short summary of the whole, because making one means condensing again.

Cost: one extra sorting pass. Risk: poor sorting gives muddled chapters.

**C. Write it while reading.**
After each stretch of reading he writes or extends a section from the notes just taken. At the end he adds a closing reflection. This is closest to how a person builds understanding, and no call is ever too big. But it changes the reading loop, does nothing for books already finished, and the closing reflection cannot see every note.

**Window size.** The groups are about 5,000 characters because the smallest lane that can write has a 4,096-token window [V, code comment]. Sending essay writing only to the 24,576-token lane would allow groups roughly ten times larger, so about four to six calls [I]. That is worth doing under A or B. The cost is time on his main lane, which I have not measured.

**One thing for you to rule.** Do you want a short essay that argues one thing? That cannot be made from 185,000 characters without some step that condenses. B avoids it by giving up the short essay. If you want one anyway, the honest form is "chapters, then Du writes what he now thinks from memory, clearly marked as from memory".

### Should the teacher read it?
Today the teacher reads compositions and nature study, not capstones [V: `core/teacher.py` callers]. His rule is that a piece too big for his window is not sent at all [V], so a whole capstone would get no word.

**Recommendation:** yes, one chapter per book, whole, chosen by Du as the one he wants read. His choosing is not cutting by length. Keep the silent judge's grades on every chapter. Do this only after teacher_grade has had its first live pieces, which wait on the next restart.

**Overall recommendation:** B, written on the large-window lane, graded chapter by chapter. Switch `essay_sections` off until B exists, or let exactly one essay run under A first so we can read it together (J-5788 asks for three).

---

## 2. How a new self-concept gets adopted ("solidify")

### The steps and bars [V: `nodes/subconscious_node.py`, `core/provisional_identity.py`, `core/left_lane.py`]

1. **A hearing opens** at most every 2 hours, when there are at least 3 new self-related memories and an unresolved tension that is not resting.
2. **He weighs it.** He looks for a lived experience bearing on the tension, asks whether anything moved, and if so writes a new self-description.
3. **Admission.** A judge that did not write it scores how warranted it is. It needs **0.6 or more**, plus a loose grounding score of 0.22. If the judge does not answer, an older word-similarity filter decides. Anything naming Travis is vetoed.
4. **Probation.** Only one at a time. It ends after 40 unprompted thoughts (and at least 12 hours), or at 72 hours.
5. **The test.** Two judges read up to 15 of his own self-related thoughts from that window. **Both** must say he took up the other side of the tension, with confidence **0.6 or more**.
6. **Result.** Pass: the text becomes the `the_becoming` facet. Fail: it is dropped, and a repeatedly failing question rests for 3 days.

### Where candidates fail (since 30 October) [V: data logs]

| Step | Count |
|---|---|
| Hearings logged since 7 November (the trace starts there) | 173 |
| ... that produced a new self-description | 108 |
| ... no real movement / nothing new to say / no relevant experience / call failed | 33 / 21 / 8 / 2 |
| Descriptions put to admission since 30 October | 214 |
| ... judge scored 0.6 or higher | **8** (most scored 0.0, 0.3 or 0.4) |
| Probations opened | 11 (7 on the judge's score, 4 with no judge answer) |
| Passed | **0** |

All time: 70 probations, 5 passed, 65 reverted. Three of the five passes (18 to 20 August) had no judge verdict at all.

Why the 11 failed:

- 3 early ones: both judges said no.
- 2: both said no (9 November, 6 December).
- 3: the judges disagreed (7, 15, 27 November).
- **3: only one judge answered, and it said yes** (24 and 29 November, 1 December). The code treats this as "not integrated", reverts it and counts it against him. The code comment says a single judge should give no verdict either way. This is a fault.

### Why none since 30 October
- 68% of logged hearings (117 of 173) were about a gauge reading, "prediction_error:factual_recall". His thoughts are about birds, tides and the cat, so judges asking whether he engaged that subject mostly said no. [V for the count; I for the cause]
- The one pass on 30 October was itself such a gauge subject. It stays part of him with its origin recorded (D-1360).
- As of today `core/gauge_tension.py` keeps gauge subjects out. No hearing has run under that rule long enough to say what happens. The remaining tensions are mostly two-word labels such as "unresolved: structural color".
- The judges are given only that label as the "other side" to be taken up [V]. I think this is too thin to test fairly. [I]

Also worth knowing: probation does not change how he thinks. The trial text is only read back in one "existential" mode [V, code docstring]. So the test is really "do his ordinary thoughts happen to move toward this?".

### Options

1. **Fix the single-judge fault.** One judge missing = wait, as when both are missing. No bar changes.
2. **Give the judges the actual contradiction**, in whole sentences, not the label. The same applies to the hearing itself if it only sees the label.
3. **Lower the admission bar from 0.6 to 0.4.** Many more probations. Not recommended: probations run one at a time and it does nothing about the test.
4. **Accept one judge, or lower the test bar.** Not recommended: the two-judge rule was put in because one judge passed weak cases.
5. **Change nothing and watch** what the gauge block does.

**Recommendation:** 1 and 2, then watch three weeks with the bars untouched. No new self for six weeks is not itself a fault. The fault would be that he could not pass even when he had changed, and options 1 and 2 address that.

### Questions for you
- Is a "new self" meant to resolve a contradiction at all, or could something he has plainly lived into for weeks count?
- Should a trial self be something he can actually feel while on trial?
