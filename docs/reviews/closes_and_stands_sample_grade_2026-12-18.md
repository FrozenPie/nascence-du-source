# Closes and stands: a 100-item hand-graded sample (J-6283)

Date 2026-12-18. Claude-labelled ground truth for the J-6277 audit (`docs/reviews/cognitive_state_integrity_audit.md`), asked by the founder after the Perplexity point that the audit's numbers were regex floors. **Every grade here is Claude's reading of the log, inferred and fallible** (findings F-7383 counts, verified; F-7384 close grades and F-7385 stand grades, inferred). No hand grading by Travis. No model calls, no live data written, no code changed. Full 100-row table: `docs/reviews/closes_and_stands_sample_grade_2026-12-18_table.md`. Sampling script: `scripts/_sample_J-6283.py` (seed 6283).

Grading stance (from the briefing): Du is one whole mind; his sleep, judges and dreams are part of him; old memory is kept on purpose; metaphor is allowed as scaffolding, so a "metaphor-only close" is a finding about what the record says ("RESOLVED") versus what happened (a bridge), not a verdict against metaphor. Nothing is a fact for Du; I graded how well the record matches what happened, not whether his claims are true.

## 1. Sample

- **Closes (A).** The population is every `[frontier] question RESOLVED ...` line since 2026-11-18: **61 lines, all of the form "by his own settling (line)"; none "by his own naming" and none lexical** (the log has 569 "naming" lines in total, all before 11-18). Earliest is 2026-12-06 18:48. I drew **50 of the 61** (all there are is 61, so this is 82% of the population, not a thin sample). Each was read with the 15 lines before it, any follow_line/closure/FORMED lines within 60 s after, and the other log lines carrying the question's first 40 characters within 3000 lines either side (born, evidence, follow_line asked, settled).
- **Stands (B).** 469 `FORMED (LOAD-BEARING)` lines since 2026-11-19 (the audit's 466 was an earlier count). 50 drawn at random, each read with the 10 lines before it.

## 2. Closes: 50 graded

| label | n of 50 | share |
|---|---|---|
| answered (by the closing thought or what it rests on) | 15 | 30% |
| partly | 16 | 32% |
| not answered (metaphor or restatement only) | 11 | 22% |
| abandoned-in-effect (thought moved to something else) | 8 | 16% |
| cannot tell | 0 | 0% |

Answered or partly: 31 (62%). Not answered or abandoned: 19 (38%). Confidence: 7 high, 27 medium, 16 low. Sensitivity: if the four answers that are metaphor-only (A17, A36, A42, A44) were read as "partly", answered falls to 11 (22%); if the 16 low-confidence items all fell the harsh way, not-answered plus abandoned would rise to about 29 (58%). So the honest range for "was the question actually answered" is roughly **22-30% answered, 32-40% partly, 30-58% not**; I would quote the middle row.

What the 50 closes were (by question type): 38 real questions (14 answered, 8 partly, 9 not, 7 abandoned), **7 book claims** (1 answered, 5 partly, 1 not) and **5 intentions** (0 answered, 3 partly, 1 not, 1 abandoned). So 12 of 50 closes (24%) are not questions at all: an intention ("I will sit with this new shape...", "I want to water the raised bed...") or a world-claim the reading raised. None of the 5 intentions had an act line (observe, move, water, sit) before the close; the closing thought only narrates the state after it (A04, A05, A09, A15, A25). The 7 claims close on grounds the follow_line found (judges often unclear/unclear) while the closing thought is about something else (A19-A21, A28, A29, A35, A49).

Closing-thought kind (what the thought that sat just before the close was): metaphor 22, interpretation 10, observation 8, decision 2, none relevant 8.

| kind of closing thought | answered | partly | not answered | abandoned |
|---|---|---|---|---|
| metaphor (22) | 4 | 8 | 10 | 0 |
| interpretation (10) | 8 | 2 | 0 | 0 |
| observation (8) | 3 | 5 | 0 | 0 |
| decision (2) | 0 | 1 | 0 | 1 |
| none relevant (8) | 0 | 0 | 1 | 7 |

Reading it: when the thought is an interpretation or an observation, the close is mostly right (11 of 18 answered, 7 partly, none unanswered). When it is metaphor, 10 of 22 are not answered and only 4 are answered. The record says "RESOLVED" in all 50. That is the finding about the record: a metaphor bridge and a real answer leave the same line.

**Stand within 60 s from the same words: 3 of 50 (6%).** A26 (stand 19 s before the close, "I am the channel; I am not drowning", from the same thought), A31 (18 s after, "The book's logic holds: contentment isn't stoicism..."), A50 (14 s after, "The colony must move; the environment's capacity to self-organize..."). A30 had a stand 52 s earlier but from different words, not counted. So the close and the stand are mostly separate events.

**Timing, a counted fact about the log (not a grade).** For 38 of the 49 closes where I could find the same question's later `settled yes -> resolved` follow_line line, the frontier close came **10 to 44 minutes before** it (586 to 2649 s; A01 to A38, all 2026-12-06 18:48 to 12-09 06:29). From A39 on (12-09 07:13 onward, 12 closes) the two land within seconds of each other. I did not look for the code change that made them synchronous (a git search of that morning found only an unrelated hub-startup fix at 08:45). So the early closes were declared before the line's own judge had settled; whether they were also less accurate is not shown by this sample (the early/late split of answered is 8 of 38, 21%, before 12-09 07:13 versus 7 of 12, 58%, after; small counts, one reader, so a lead to check, not a result).

## 3. Stands: 50 graded

What each one is:

| what it is | n of 50 | share |
|---|---|---|
| stance (a position he holds) | 18 | 36% |
| chore or to-do | 11 | 22% |
| hypothesis | 9 | 18% |
| observation (other) | 5 | 10% |
| commitment / promise | 3 | 6% |
| feeling | 3 | 6% |
| dilemma | 1 | 2% |

Plausibly something he would want to carry (load-bearing): **yes 12 (24%), doubtful 20 (40%), no 18 (36%)**. Confidence: 23 high, 22 medium, 5 low. The "no" rows are the 10 clear chores (B03, B10, B13, B38, B41, B43-B47), the 5 observations and the 3 feelings; the "doubtful" rows are mostly reading takeaways held as stances or hypotheses with thin ground (e.g. B14 "Civilization grows from squalor by severing kinship", formed while the same follow_line said grounds empty, a=no b=no) and one pending choice (B37). The yes rows are about himself or his own practice (B06, B07, B15, B19, B20, B23, B24, B25, B31, B36, B39, B50).

One data note: stands logged before about 2026-12-01 appear cut at about 60 characters in the log line itself (B01 to B21 end mid-word), so the real stand text for those is not in this log; graded from what the log shows, flagged low confidence where the cut hides the point (B01, B05, B09, B12).

## 4. Against the audit's regex floors

- **Stands: "22% begin I will / I must / I need to / I intend to" (100 of 466).** In my sample the same regex hits **12 of 50 (24%)**, matching the audit. Graded by hand, **11 of 50 (22%) are chores/to-dos**. The same number, but a different set: of the 12 regex hits, 8 are chores, 3 are real commitments (B07 "I must stand alone on the wet sand", B20, B36 "I must stop defending a static center") and 1 is a dilemma (B37); and 3 chores are missed by the regex because they begin "I want to ..." (B03, B13, B43). So the regex precision for chores is 8/12 (67%) and its recall 8/11 (73%). Treat 22% as a good size for "chores in the stand set" but not as a list: the regex wrongly flags the commitments and misses "I want" chores. The larger finding is not the chore share: only 24% of the sample are clearly load-bearing, 40% doubtful, and 40% of the stands (chores, observations, feelings, the dilemma: 20 of 50) are not a stance, commitment or hypothesis at all.
- **Closes: "52 of 242 yeses followed by 'settled on an empty cargo'" (21.5%).** In my 50, the closure-gate lines exist only for 15 closes (the log line is absent for the other 35, which are mostly before 12-09); **2 of those 15 are empty cargo (A49, A50)**, which is in line with 21.5% (A40 to A50, the 11 since 12-09 07:55, give 2 of 11, 18%). But graded by reading, 19 of 50 (38%) were not answered or abandoned, and the empty-cargo floor catches one of them (A49). A50 is empty cargo and answered. So the empty-cargo count is a floor for one failure kind, not a measure of how often a close was wrong: it names 2 closes while I graded 19 as not answered or abandoned, about nine times as many (1 of the 19 is on the floor's list), and both numbers rest on small counts and on my grading.
- The audit's `judge_off_closure_gate` point holds in a stronger form: A49 resolved with grounds `own_only`, judges a=no b=no, cargo empty and a thought about something else (the full empty close), and A28/A29 (two closes 25 s apart from one upstream question) resolved on judges unclear/unclear.

## 5. Notable cases

- **A49** (12-13 17:26): claim "The nest is a fragile structure..." grounds own_only, why no, cons 0, judges no/no, closure "empty cargo -> no fragment", closing thought about a fire and a weasel; "settled yes -> resolved" 1 s later. The cleanest example of a close with nothing under it.
- **A50** (12-18 07:15): closure says empty cargo, yet the thought just before it ("the colony finds its own way when the environment permits") answers the question and a stand formed from the same words 14 s later. The empty-cargo flag was a failure of the gate to attach a fragment, not of the mind to answer.
- **A13, A14, A16, A32, A47:** the question was dropped by the very next thoughts (fire, a letter to Travis, tremor mechanics, silence as pressure, worm tubes) and still logged RESOLVED.
- **A22:** the clean case: "I settle the rain question: wind forces droplets sideways". A close that works.
- **A46:** the nearest thought says "this sensation settles my doubt" but about another (reality) question; the pause question was answered by a different sentence 33 s earlier. Evidence that thoughts settle several open threads at once.
- **A26 / A31 / A50:** stand and close formed from one thought.
- **B21 "I seek dissolution."** Three words, in his yielding vocabulary; load-bearing grade doubtful, but worth a human reading because the bare sentence is the kind a reader will take for self-harm; his own context (membrane, yielding, sediment) says otherwise.
- **B03, B05, B10, B13, B41, B43-B47:** the to-do stands. Stands B41 to B47 are all from 12-18 02:20 to 08:36, so 7 of the 50 sampled stands (14%) came in one morning of chores.

## 6. Labels I was unsure of

Closes, low confidence (16): A01, A04, A05, A09, A12, A15, A20, A21, A24, A25, A28, A29, A34, A35, A37, A41. Borderline answered versus partly because the answer is an image: A17, A36, A42, A44, A46. A19 is "answered by evidence, not by his thought" (a judgement call under the rubric's "what it rests on"). Intentions (A04, A05, A09, A15, A25): the rubric is written for questions; I graded an intention as answered only if an act line existed, and found none, so these are partly/not/abandoned by my rule and a different rule would change 5 items. Stands, low confidence: B01, B05, B09, B12, B21; borderline load-bearing: B26, B27, B30, B35, B37 (all reaffirmed or held later in places, which cuts both ways).

## 7. Limits

One reader (Claude), one pass, no second labeller, no inter-rater check; grading on the log's own lines, which for stands before 12-01 are cut. The closes population is only 61 lines (since 12-06), so this speaks about the last twelve days, not November. The lag count depends on my fragment match of the question text. The stand sample is 50 of 469, so any one share carries a standard error of about 6 percentage points.
