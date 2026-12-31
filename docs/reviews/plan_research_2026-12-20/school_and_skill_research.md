# School and skill: the research behind the area (2026-12-20)

Research only. Nothing built, run or changed except this file. **A second, sceptical pass corrected it; see "Checked" at the end.**

Labels: **verified** = I or the earlier audit opened or queried it (audit items are marked "audit"); **inferred** = reasoned; **unknown** = not established.
Sources are marked **[opened]** (I fetched the page, usually the abstract only), **[search]** (seen only in a search result summary) or **[memory]** (my background knowledge, not checked today; check before quoting).
Limit: the shared web search budget ran out partway. Introspection, tool discovery, intention-to-deed, worked examples, motor learning and held-out protocols are thinner than planned.

## 0. Read this first

1. **His weights do not change (inferred from the design).** So "practice makes him able" can only happen through what enters a prompt later (method text, memory, his own past work, the world's state) or through a model swap. A practice count alone cannot raise ability. Every school test should compare **with the stored material against without it**, on the same model.
2. **Most school tasks have no room to fail** (verified, audit: maths near 100% since July, theory 97%, three hand skills at the 1.0 ceiling). A flat score there says nothing about the idea.
3. **No plan owns a held-out test** (verified, audit cross_purpose). The area's stated expectation is "a held-out task improves after lessons and stays improved". Today it cannot be read.
4. **Models and graders changed during the history** (audit). Month-on-month gains are not evidence.

## 1. Nothing left to fail at

Plans: arithmetic_lessons_spec, maths hints (both), fieldcraft, practical_school, drill part of music_learning.

**Problem.** No error, so no hint, demotion, self-rating spread or learning signal (verified, audit).

**Established**
- Performance during practice and lasting learning are different things; conditions can move them in opposite directions (Soderstrom and Bjork review [search; the PDF link now returns 404, so not re-checked]).
- An "about 85% correct" sweet spot has been derived for gradient-descent learners on two-way classification (Wilson et al. 2019 [opened]). The authors say not every learner has a sweet spot.
- Curricula driven by learning progress (pick what is currently improving) are an established method in developmental robotics and reinforcement learning (Oudeyer; Portelas et al. [search]; Oudeyer abstract [opened]).

**Contested / does not carry over (inferred)**
- 85% is a training-speed result for a learner whose parameters update. It gives no reason to tune his drills to 85%. Here difficulty only matters because an easy item carries no information.
- Spacing and retrieval practice are human memory effects. Do not expect them in a frozen model. They could apply to his memory store (what gets recalled), which is a different claim and untested.

**Measures.** Mislead: percent correct at ceiling, streaks, skill value capped at 1.0, confidence-equals-accuracy (0.87 against 0.9998 is "calibrated" only because nothing is hard). Work: the hardest level he passes; pass rate on a frozen unseen item set; learning progress (change in pass rate per task family).

**Dead end for now.** Method hints fire only after a miss, and there has been none since 09-07 (verified, drill log). Levels above 13 are not unreachable (hints run to 40 and he climbs at most one level per two school days), they are just silent while he does not miss.

**No path for stored material (verified, code).** The drill solver gets only a system line and the problem (`_solve_attempt`); no memory is retrieved. Memories of marked work are written (D-1380) but do not reach the next sum or tune. So today "with the stored material" has to be added by hand in a replay, and a second question follows: would his own system deliver it?

**Not yet considered**
- A one-off offline ladder sweep: run each level's generator on the solver to find where it first fails. That tells us in one sitting whether maths has any headroom at all.
- Error by task type, not by level: multi-step, hold-and-reuse, apply-a-method-to-a-new-surface. These are where LLMs fail more (inferred, [memory]).
- Treat maths as finished-for-now competence, not a test bed. The idea (school builds ability) has not failed; this test has.

## 2. Does losing teach him

Plans: music composition, maths hints, teacher_grade, essay, self_direction links.

**Problem.** Composition is the one task that fails often and mechanically (10 of 15, bar length; verified, audit). The retry asks him to rewrite but does not show his previous tune (verified, audit).

**Established**
- Without outside feedback, LLMs mostly do not improve their reasoning by revising, and can get worse (Huang et al., ICLR 2024 [opened]).
- With reliable outside feedback (tool, checker), revision does work. No prior work showed success from prompted self-feedback in general tasks; many studies used unfair setups (Kamoi et al., TACL 2024 survey [opened]).
- Reflection text stored after failure can help on repeat attempts (Reflexion [search]); extracted insights can help across tasks (ExpeL, AAAI-24 [opened abstract; transfer results not seen]). Voyager reuses a library of **executable** skills in a new world, with environment and error feedback [opened abstract; ablations not seen].

**Evidence against our approach**
- Stored experience is copied closely, errors compound, and quality control on what gets stored matters (Xiong et al. 2025 [opened]).
- Repeatedly rewritten text memory can first help and then fall below no-memory; keeping raw episodes did better (Zhang et al. 2026 preprint [opened abstract]).
- Self-written skills lowered pass rates by 1.3 points while curated ones raised them by 16.2, in SkillsBench as summarised in a survey [survey opened; benchmark itself not].
- Feedback is not reliably good for people either: across 607 effects it helped on average (d = 0.41) but over a third made performance worse, more so when it pointed at the self and not the task (Kluger and DeNisi 1996 [search; the record page refused a re-check]).

**How others test it.** Freeze memory, then probe on unseen items; compare with no memory; report per task, not only the average.

**Three separate questions that must not be merged**
| Question | Test |
|---|---|
| Repair: can he fix this tune with the fault named? | Same item, retry with and without his previous tune |
| Retention: next day, new brief, fewer meter faults? | New briefs, stored lesson on against off |
| Transfer: does it help a different meter or key? | Held-out meters never drilled |

**Measure.** Bar faults per bar is finer than pass/fail. On pass/fail, telling 33% from 70% needs about 27 attempts per arm (my calculation, 5% two-sided, 80% power). Live school gives far fewer, so this is a replay job, not a wait (inferred).

**What the files show (verified).** 7 of the 10 failed tunes have bars holding 4 of 8 units: half-filled bars under `L:1/8`. That points to a beats-for-units confusion more than random miscounting (inferred). The grader also reports a quoted lyric line as a bar holding 0 (rows 10-15 and 11-25).

**Known causes to separate first (inferred).** LLMs are weak at exact counting across a token stream; ABC length depends on the header's unit length. A multi-agent composing preprint has a revision agent whose prompt asks it to find bars with wrong totals [opened]; another paper checks bar totals with a music parser [opened]. I found no paper measuring how often LLMs miscount bars. So the fault may be a **model limit, not an unlearned rule**: the brief already states the rule (verified, audit). If a hint, the previous tune, and a counted working step all fail, the lesson cannot be "learned" by this model and the honest route is a counting tool that is his to use.

**Not yet considered:** showing him his own faulty bar with its total ("this bar holds 4, needs 8"); letting him pick a previous passing tune of his own as a worked example.

## 3. Self-rating and confidence with no spread

Plans: self_rating_redesign, epistemics_phase_c.

**Established**
- Spoken confidence from LLMs tends to be overconfident; agreement across repeated samples does better ([search], several preprints).
- Semantic entropy (sample many answers, group by meaning) detects arbitrary "confabulated" answers (Farquhar et al., Nature 2024 [search]). It cannot be expected to catch a consistently repeated wrong answer (inferred; the authors' blog [opened] only lists wrongly learned facts and reasoning as a limit).
- Models can predict their own behaviour better than another model can, after finetuning, on simple tasks only; it failed on complex ones (Binder et al. 2024 [opened]).

**Contested.** Whether longer reasoning closes the gap between spoken and sampled confidence [search, one preprint line].

**Where we are (verified, audit).** Forced-choice self-rating failed in every arm (F-7304, two small models, one wording). Essay self-estimate r = 0.285, mostly tracking which model answered. Epistemics has 6 clean pairs, all wrong: **no correlation can be computed**; the earlier r = -0.03 must not be quoted. Its witness scores are word-similarity against long conversational messages, which do not measure correctness (inferred).

**Did the idea fail?**
- "Ask the model how sure it is, before an easy item": the method failed (ratings 0.95 or 1.0), and with no errors no link between rating and correctness could be measured. The idea "he knows what he does not know" is **not** dead.
- Belief stability predicts accuracy: **never tested**.

**Measures.** Use a rank measure (does higher confidence go with being right: AUROC, or meta-d' [memory]) on a set with roughly 30 to 70% errors. Mislead: mean confidence against mean accuracy; calibration on a near-constant.

**Not yet considered:** confidence from repeated draws (needs several calls; a design question for Travis); behaviour as the report (does he choose to retry, look up, or decline) with a real cost, which fits D-0434 better than a number. Sampling must stay an instrument he never sees.

**Recommendation.** The old per-item rating can only return a constant (verified, audit); switching it off is a separate question from whether the idea lives. Epistemics needs a factual question source and a better scorer before more rows are worth collecting.

## 4. A second model as teacher or grader

Plans: teacher_grade, essay_lesson_research, music writing grade.

**Established / reported**
- Agreement with humans on holistic essay scores can be moderate to high for strong open models, weaker on separate traits, with stable biases on some traits (2026 preprint [search]).
- Two judges that match humans equally well can still disagree widely on the same essay; averaging repeats makes a score stable, not right (pre-registered audit preprint [search]).
- With a reference answer, a rubric and a small judge grade about as reliably as large ones; removing both the reference and the rubric inflates scores, while removing the rubric alone made no measurable difference (one preprint [opened]; short exam answers). It also found no same-family bias under that anchoring. His essays have source passages but no reference answer (inferred).
- Evaluators favour their own model's text, linked to recognising it (Panickssery et al. 2024 [opened]).

**Here (verified, audit).** 4 teacher marks, spread zero on 0.75 of them, three "solid". The teacher's text reached his percepts and memory but no captured idle prompt. A second local reread accepted a false objection (F-6772).

**Inferred.** A 7b teacher may work as a voice to answer, and not as a measure. These are different uses; only the first is the plan's aim (D-1194 allows labelled, fallible). Keep teacher marks out of any before-and-after claim.

**Test ideas.** Planted-fault essays with known order; blind pairs (his better draft against worse) scored by someone outside; does the teacher's remark name something in **this** essay (swap test: could the same remark fit another essay).

**Not yet considered:** remarks aimed at the task, not the student ("The student has..." is what he gets now); a teacher that asks a question about the piece, checkable by whether his next piece answers it.

## 5. Reading into understanding

Plans: study_note_purpose, study_notes_plan, grounded_learning_research, essay_lesson_research, book_selection_plan, curriculum_grounding_40.

**Problems (verified, audit).** One understanding note says the opposite of its book (which kiwi sex incubates). Capstone essays repeat whole paragraphs and bring in other books. 1 of 108 note questions can enter the frontier. No read measures whether notes are recalled or right.

**Established**
- Summarising is rated low-utility for learning; self-explanation and asking "why" are moderate (Dunlosky et al. 2013 [search]).
- Abstractive summaries make errors where a thing gets the wrong role, and contradict or go beyond the source ([search]); long outputs err more toward the end (one study [search]).
- Section-by-section long writing tends to repeat itself; redundancy is measured by n-gram overlap or a judge ([search], LongEval and others).
- A model tested on a book it may have trained on confounds memory with reading; closed-book pretests or unseen material are the usual controls ([search]).

**Big unexamined confound (inferred).** Much of the reading is old public-domain books that the model has likely seen. "He learned it from the book" cannot be claimed without a **closed-book pretest**: ask the questions before he reads. Items he already answers do not count. Founder ruling stands that built-in knowledge is part of him, labelled by source; this is exactly the label needed.

**Measures.** Work: questions written from the passage and not from the note, asked days later, book absent, scored against the passage; transfer questions (use the idea on a new case); claim-by-claim check of a note against its passage, with a pointer to the passage. Mislead: note count, essay length, one judge's "grounded" number, the comprehension belief (0.94 confidence against 0.66 on 19 rows).

**Dead ends.** More notes. Judge-written truth fed back to him (ruled out). Rewording the RECORD prompt alone (F-6842, F-7146: none passed; audit).

**Evidence against our approach.** Consolidating text into new text (note to understanding to essay) is the pattern the 2026 memory study found degrading [opened]. Our chain has three such steps and a known factual inversion. Keeping the passage beside the note, as raw evidence, matches what that study recommends.

**Not yet considered:** self-explanation in place of summary (why would this be so, what does it conflict with in what I hold); a note that records source span and "what I did not understand"; a repetition count on capstones before any judge (cheap, mechanical); D-1095 (notes are not evidence) is applied in part (verified: D-1399 and `own_not_grounds` are on in the follow line and wandering); the other consumers listed in F-5731 were not re-checked.

**Selection.** The designed 20% rereads is running near half (verified, audit; cause inferred as failed fetches). This is a defect, not an idea failure. Reading history was lost on 11-24 (verified), so curriculum outcome reads are weakened.

## 6. Skills he has and does not use

Plans: drawing_hand, practical_school, fieldcraft knots and shelter, parts of music (listening).

**Problem (verified, audit).** No drawing ever made. "I will draw the swallow" gives no reading; the draw hand fires only on a medium noun. A whittle deed failed on wording until the matcher was widened. Practical rungs 2 and 3 never issued. Rung-1 world-graded practicals are 10 of 11.

**Established / reported**
- Agents tend to underuse tools when they are needed and overuse them when not (NeurIPS tool-awareness paper [search]). Some models appear to register a need but not emit the call ([search], 2026 preprint). Telling a model a tool exists without what it is for is not enough ([search], survey).
- Plans of the form "when X, I will do Y" help people act [memory: Gollwitzer and Sheeran 2006].

**Inferred.** The drawing idea is **untested, not failed**: two gates (no lesson, narrow grammar) sit before intent can show. Practical-first raised uptake where an offer alone did not.

**Test ideas.** A labelled set of natural "make a picture" sentences, scored for matcher recall, offline. After that, separate counts: meant it, matcher heard it, hand ran, he saw the result, he did it again unprompted. The last is the only one that shows a skill he has taken up.

**Tension to settle.** "The world answers, never leads" forbids hints; a lesson is the founder's chosen way to show a hand exists. That is a founder design point, not a research one.

## 7. Practice that can get harder

Plans: practical_school, fieldcraft.

One scalar per skill that stops at 1.0 cannot express harder conditions (verified cap, audit). Research on varied practice and transfer suggests varying conditions beats repeating one task [memory: schema theory, contextual interference; effects are mixed outside lab motor tasks]. **Not considered:** the same skill under new conditions (wet wood, wind, different cord, no daylight) graded by the world, which gives a real held-out test without any judge. **Correction (verified, `core/fieldcraft.py` `_try`):** practical success is a random roll on the skill number, so as built it cannot test learning. It becomes a test only if the outcome depends on a choice he makes.

## 8. Recommendations (for future sessions; nothing to build today)

| # | Recommendation | When known |
|---|---|---|
| 1 | Give one plan or one shared doc ownership of the held-out test: frozen item sets for maths, composition, one hand skill, one book; material on against off; model recorded | design now |
| 2 | Use composition as the first learning test bed; split repair, retention, transfer; replay offline | one lab window |
| 3 | Ladder sweep to find where maths first fails; if nowhere useful, stop treating maths as evidence | one sitting |
| 4 | Matcher recall set for drawing sentences (F-7155 covers all maker hands, only 13 wills) | one sitting |
| 5 | Closed-book pretest before any "learned from reading" claim | design now |
| 6 | Claim-against-passage audit of a sample of understanding notes for an error rate (audit has 1 wrong of 3 checked: too small) | one sitting, needs a reader |
| 7 | Keep the self-knowledge idea; drop the claim that the current rating measures it; retest only on items with real error | after 2 or 3 |
| 8 | Teacher: judge it as a voice, not a meter; 30-lesson read stays | weeks to months |
| 9 | Before any memory-of-lessons store: keep raw episodes, limit rewriting, gate what is stored on a world or code result | design rule |

**Retire or keep (ideas, not tests).** No idea in this area is shown to have failed. Weakest: "drilling a mastered task teaches something" and "a single self-estimate number on easy items reveals self-knowledge". Both are methods.

**Shared with other areas.** Held-out and no-memory controls (memory, self-direction); matcher recall (deeds and motor); one-model-judge limits (models and judges); note errors (knowledge and grounding).

## 9. Unknown

- Where the solver first fails; whether composition faults are a counting limit or a prompting one.
- Error rate of study and understanding notes.
- Whether any stored lesson changes his later behaviour at all.
- What he already knows of the books before reading them.
- Full-text details of most papers above; effect sizes for LLM agent memory are young and mostly preprints.
- Prior work on grading a persistent agent's own "understanding": none found, search incomplete.

## Sources

Opened (abstract or page):
- https://arxiv.org/abs/2310.01798 (self-correction)
- https://arxiv.org/abs/2406.01297 (self-correction survey)
- https://arxiv.org/abs/2605.12978 (memory consolidation)
- https://arxiv.org/abs/2505.16067 (experience following)
- https://arxiv.org/abs/2305.16291 (Voyager)
- https://arxiv.org/abs/2308.10144 (ExpeL)
- https://arxiv.org/abs/2410.13787 (introspection)
- https://arxiv.org/abs/2404.13076 (self-preference)
- https://arxiv.org/abs/1802.10546 (curiosity review)
- https://pmc.ncbi.nlm.nih.gov/articles/PMC6831579/ (85% rule)

Opened in the second pass (also listed below as search): 2303.11366, 2509.00132, 2609.23665, 2604.00259, 2608.29517, 2608.17938, 2602.20867, 2605.14038, the oatml blog, the Duke Dunlosky page.

Seen in search results only:
- https://arxiv.org/abs/2303.11366 (Reflexion)
- https://hwb.gov.wales/api/storage/1031b700-acaf-4eda-a4bc-758715e85ff2/Learning%20versus%20Performance%20An%20Integrative%20Review.pdf
- https://cris.huji.ac.il/en/publications/the-effects-of-feedback-interventions-on-performance-a-historical/
- https://oatml.cs.ox.ac.uk/blog/2024/06/19/detecting_hallucinations_2024.html
- https://arxiv.org/pdf/2306.13063v1 , https://arxiv.org/html/2510.20460v1 (confidence)
- https://arxiv.org/html/2604.00259 , https://arxiv.org/pdf/2608.29517 , https://arxiv.org/pdf/2608.17938 (grading)
- https://arxiv.org/pdf/2509.00132 , https://arxiv.org/pdf/2609.23665 (symbolic music)
- https://arxiv.org/pdf/2502.19103 (long-form redundancy)
- https://arxiv.org/pdf/2005.00661 , https://arxiv.org/html/2505.15291 (summary faithfulness)
- https://arxiv.org/html/2602.20122 (closed-book and pretraining)
- https://scholars.duke.edu/publication/954654 (Dunlosky 2013)
- https://arxiv.org/html/2602.20867v1 (agent skills survey)
- https://neurips.cc/virtual/2026/175740 , https://arxiv.org/pdf/2605.14038 (tool use)
- https://ijcai.org/proceedings/2020/671.md (curriculum learning survey)

## Checked (second pass, sceptical)

**Verified:** the arXiv and PMC pages in the "Opened" list were re-opened (abstract level) and say what is claimed; so were Reflexion, Dunlosky's ratings, both music preprints, three grading preprints, the skills survey and the tool-gap paper. Code and data: composition log (10 of 15; 7 half-filled), retry prompt, grader, drill solver input, fieldcraft roll, maths level and misses.

**Changed:** rubric claim (was wrong); semantic-entropy attribution; maths "dead end"; D-1095 status; practicals as a test bed; added the missing delivery path.

**Still unchecked:** Soderstrom and Bjork (link dead), Kluger and DeNisi (refused); summary-faithfulness, long-form, closed-book, confidence, curriculum-survey and NeurIPS tool links; everything marked [memory]; full texts. Web search budget was used up, so no new searches.

**What an outside expert would add (inferred):**
- A sham arm: irrelevant text of the same length, because any added text can move a score.
- A noise floor: the same items run twice with nothing changed.
- A pass bar written before the run, and a count of how many things were tried.
- Contamination control: held-out items must never be stored in his memory (marked work is stored).
- A delivery test: material helping when pasted in does not show his system would bring it.
