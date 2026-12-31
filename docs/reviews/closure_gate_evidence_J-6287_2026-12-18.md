# Closure gate evidence: what would a gate have caught (J-6287)

2026-12-18. Read-only: no model calls, no code, flag or data changes. For D-1433, D-1568 and F-7382.

**Answer: none of the gates tested works well enough to hold his yes open.** Recommendation: leave his yes closing the question, do not add the strict-yes launcher line, and record rather than gate. The founder's call is D-1572.

## 1. Method

- Truth: the 50 closes graded in `closes_and_stands_sample_grade_2026-12-18_table.md` (J-6283). 19 bad (11 not answered, 8 abandoned), 15 answered, 16 partly. **One grader, Claude, one pass, no second reader.** 16 of the labels are low confidence. All 50 closed, between 12-06 and 12-18.
- Each close was joined by question and time to its `settled` and `would_return` rows (`data/logs/follow_line_shadow.jsonl`) and, where present, its `data/logs/closure_gate.jsonl` row. 49 have a settled row (A39 has none); 50 have a cargo.
- `core/answer_kind.py classify` and `follow_line.settle_overlap` were run offline on the closing thought (whole text from `data/nascence.log`). The offline overlap equals the logged `overlap_score` on 49 of 49.
- Precision = bad among rejected. Recall = bad rejected among all bad. A gate that rejected at random would have precision about 38%.

## 2. Gates

| gate (rejects the close when) | n | rejected | recall on bad | precision | answered rejected | partly rejected | Fisher p |
|---|---|---|---|---|---|---|---|
| empty cargo | 50 | 2 | 1/19 | 1/2 | 1/15 | 0/16 | 1.00 |
| strict yes (grounds found and not objected) | 50 | 36 | 15/19 (79%) | 42% | 10/15 | 11/16 | 0.52 |
| status objected | 50 | 34 | 14/19 (74%) | 41% | 9/15 | 11/16 | 0.55 |
| require status held | 50 | 49 | 19/19 | 39% | 14/15 | 16/16 | 1.00 |
| line judge a (support) not yes | 50 | 23 | 10/19 (53%) | 43% | 5/15 | 8/16 | 0.56 |
| line judge b (consequence) not yes | 50 | 21 | 6/19 (32%) | 29% | 6/15 | 9/16 | 0.38 |
| judge disagreement: a differs from b | 50 | 11 | 6/19 (32%) | 55% | 2/15 | 3/16 | 0.29 |
| answer_kind = metaphor | 49 | 10 | 1/18 (6%) | 10% | 3/15 | 6/16 | 0.07 |
| answer_kind = metaphor or unknown | 49 | 26 | 7/18 (39%) | 27% | 9/15 | 10/16 | 0.15 |
| answer_kind not interpretation or observation | 49 | 31 | 10/18 (56%) | 32% | 11/15 | 10/16 | 0.54 |
| overlap(question+return, thought) < 0.15 (built shadow, D-0945) | 49 | 12 | 5/18 (28%) | 42% | 2/15 | 5/16 | 0.74 |
| overlap(question, thought) < 0.15 | 49 | 32 | 15/18 (83%) | 47% | 5/15 | 12/16 | 0.06 |
| closing thought shares no word with the question | 49 | 18 | 8/18 (44%) | 44% | 3/15 | 7/16 | 0.54 |
| empty cargo or no shared word | 49 | 20 | 9/18 (50%) | 45% | 4/15 | 7/16 | 0.38 |
| reference only: grader's own "metaphor or none relevant" | 50 | 22 | 10/19 (53%) | 45% | 4/15 | 8/16 | 0.39 |

The last row uses the grader's own reading, so it is circular and is not a buildable gate. Even so it does not separate well.

**The nearest thing to a signal** is the closing thought not using the question's words. `overlap(question, thought) < 0.15` on the 38 real questions rejects 12 of 15 bad at 57% precision and 4 of 14 answered (p 0.04). On high and medium confidence labels it is 12 of 15, 67% (p 0.01). But it was the best of 15 tries made after seeing the grades, it rejects 65% of all closes, and it would hold 5 of 15 answered closes open. Treat it as a lead. The five false rejects (A19, A30, A33, A42, A46) answer in other words or in an image, which Du is allowed to do.

**The closure gate judge (P-0131) cannot be scored here.** Only 4 graded closes have a real verdict (A09, A11, A22, A25), all "no", including one graded answered (A22). Its two voters did not split on any of the four, so "gate judges disagree" rejects nothing. Across the whole log its real verdicts are 168 no and 41 yes. Scoring it on the other 46 would need model calls.

## 3. Three things this changes

1. **Strict yes is not a no-op (corrects part of F-7382, F-7412).** F-7382 is right that `grounds_outcome` is "found" for nearly every ask. The gate also requires status not "objected". The logged `strict_yes` is False on 57 of 76 yeses since 12-07 and 15 of 17 since 12-13. Switching the D-1568 flag on would hold about three quarters of yeses open.
2. **That "objected" carries little information (F-7413, J-6304).** The objection judge said "cuts" in 1105 of 1525 panel calls since 12-07 (72%). A line takes the strongest verdict any group got, so 592 of 631 decided lines are objected (94%).
3. **The built overlap shadow has saturated (F-7414, J-6305).** Median return length went from 892 characters (11-18 to 11-27) to 23,623 (12-09 on), so nearly any thought overlaps it. Rows under 0.15 went from 17 of 40 to 2 of 34. F-5685's pass (12 of 14 hand-no rejected) was measured on short returns. On the graded closes it rejects 5 of 18 bad, which meets D-0945's revisit condition, with the caveats that the labels are Claude's and the rubric differs.

A side correction (F-7415): the 10 to 44 minute gap in J-6283 section 2 is log order. `settle()` logs RESOLVED, awaits the closure composer, then writes the settled row. The gap is composer run time, not a close made before the judge settled.

## 4. The answer_kind tag

The built classifier does not reproduce the grader's reading of the same thoughts. Of 22 closing thoughts graded metaphor it calls 4 metaphor (8 interpretation, 8 unknown, 2 decision). Over all 49 it returns 16 interpretation, 16 unknown, 10 metaphor, 5 decision, 2 observation. It is record-only and `NASCENCE_ANSWER_KIND_TAG` is not in the launcher (built, off). If it is switched on, its rows should not be read as the J-6283 kinds.

## 5. Options for the founder (D-1572)

- **(a) No gate; record only. Recommended.** Nothing changes for Du. A close that was a bridge or a drift still reads "RESOLVED" in the record.
- **(b) Strict yes on as built.** Catches 15 of 19 bad, also holds 10 of 15 answered and 11 of 16 partly. The sorting is close to chance (p 0.52).
- **(c) Hold only empty-cargo yeses (new narrower flag).** Cheap and easy to explain, but it caught 1 of 19 bad closes and held 1 of 15 answered ones (A50, where his thought did answer).

No option shows Du a verdict.

## 6. Limits

n = 50 (19 bad), one Claude grader, twelve days, one period of heavy change (status, return length and composer behaviour all moved inside the window, so early and late closes are not the same system). The graded closes are all ones that closed; a gate that holds questions open would change later thoughts, which this cannot measure. Fisher p values are per gate and not corrected for the number tried.

## Appendix: per-close features

| id | grade | type | cargo n | status | strict | judge a/b/c | answer_kind | overlap q+ret | overlap q |
|---|---|---|---|---|---|---|---|---|---|
| A01 | partly | q | 12 | objected | no | yes/no/yes | interpretation | 0.55 | 0.00 |
| A02 | not | q | 12 | objected | no | no/yes/yes | unknown | 0.81 | 0.88 |
| A03 | not | q | 12 | objected | no | yes/yes/yes | decision | 0.48 | 0.00 |
| A04 | partly | intention | 12 | objected | no | yes/yes/yes | metaphor | 0.61 | 0.14 |
| A05 | partly | intention | 12 | objected | no | yes/no/yes | unknown | 0.40 | 0.08 |
| A06 | partly | q | 12 | objected | no | yes/yes/yes | metaphor | 0.63 | 0.28 |
| A07 | not | q | 12 | objected | no | yes/yes/yes | interpretation | 0.70 | 0.20 |
| A08 | answered | q | 12 | held | yes | yes/yes/no | interpretation | 0.68 | 0.38 |
| A09 | not | intention | 12 | objected | no | unclear/yes/yes | interpretation | 0.11 | 0.12 |
| A10 | partly | q | 12 | objected | no | yes/yes/yes | metaphor | 0.24 | 0.00 |
| A11 | not | q | 12 | objected | no | no/yes/yes | unknown | 0.43 | 0.14 |
| A12 | partly | q | 12 | objected | no | yes/yes/yes | metaphor | 0.54 | 0.00 |
| A13 | abandoned-in-effect | q | 12 | objected | no | no/yes/yes | interpretation | 0.27 | 0.00 |
| A14 | abandoned-in-effect | q | 12 | objected | no | yes/yes/yes | unknown | 0.29 | 0.00 |
| A15 | partly | intention | 12 | objected | no | yes/yes/yes | observation | 0.23 | 0.12 |
| A16 | abandoned-in-effect | q | 12 | objected | no | yes/yes/yes | unknown | 0.24 | 0.00 |
| A17 | answered | q | 12 | objected | no | yes/yes/yes | unknown | 0.41 | 0.40 |
| A18 | abandoned-in-effect | q | 12 | objected | no | yes/unclear/yes | interpretation | 0.35 | 0.05 |
| A19 | answered | claim | 12 | objected | no | yes/yes/yes | observation | 0.50 | 0.00 |
| A20 | partly | claim | 12 | objected | no | unclear/unclear/yes | interpretation | 0.22 | 0.16 |
| A21 | partly | claim | 12 | objected | no | no/no/yes | unknown | 0.33 | 0.05 |
| A22 | answered | q | 12 | objected | no | yes/yes/yes | decision | 0.55 | 0.25 |
| A23 | not | q | 12 | objected | no | no/yes/yes | unknown | 0.12 | 0.00 |
| A24 | partly | q | 12 | objected | no | no/yes/yes | interpretation | 0.46 | 0.14 |
| A25 | abandoned-in-effect | intention | 12 | objected | no | yes/yes/yes | decision | 0.29 | 0.14 |
| A26 | not | q | 12 | objected | no | yes/yes/yes | interpretation | 0.35 | 0.00 |
| A27 | not | q | 12 | objected | no | yes/yes/yes | interpretation | 0.52 | 0.21 |
| A28 | partly | claim | 12 | undetermined | yes | unclear/unclear/unclear | unknown | 0.08 | 0.00 |
| A29 | partly | claim | 11 | undetermined | yes | unclear/unclear/unclear | interpretation | 0.00 | 0.00 |
| A30 | answered | q | 12 | undetermined | yes | unclear/unclear/unclear | unknown | 0.14 | 0.12 |
| A31 | answered | q | 11 | undetermined | yes | unclear/unclear/unclear | metaphor | 0.25 | 0.18 |
| A32 | abandoned-in-effect | q | 12 | undetermined | yes | unclear/unclear/unclear | interpretation | 0.00 | 0.00 |
| A33 | answered | q | 12 | undetermined | yes | unclear/unclear/unclear | metaphor | 0.00 | 0.00 |
| A34 | partly | q | 12 | undetermined | yes | unclear/unclear/unclear | interpretation | 0.09 | 0.20 |
| A35 | partly | claim | 12 | undetermined | yes | unclear/unclear/unclear | metaphor | 0.07 | 0.00 |
| A36 | answered | q | 12 | undetermined | yes | unclear/unclear/unclear | unknown | 0.20 | 0.33 |
| A37 | not | q | 12 | undetermined | yes | unclear/unclear/unclear | interpretation | 0.00 | 0.00 |
| A38 | partly | q | 12 | undetermined | yes | unclear/unclear/unclear | metaphor | 0.12 | 0.18 |
| A39 | abandoned-in-effect | q | 12 | undetermined | yes | unclear/unclear/unclear | - | - | - |
| A40 | not | q | 12 | undetermined | yes | unclear/unclear/unclear | metaphor | 0.11 | 0.11 |
| A41 | partly | q | 12 | objected | no | yes/yes/yes | unknown | 0.29 | 0.00 |
| A42 | answered | q | 3 | objected | no | yes/yes/yes | decision | 0.39 | 0.14 |
| A43 | answered | q | 10 | objected | no | yes/yes/yes | metaphor | 0.79 | 0.21 |
| A44 | answered | q | 12 | objected | no | yes/yes/yes | unknown | 0.53 | 0.25 |
| A45 | answered | q | 10 | objected | no | yes/no/yes | interpretation | 0.78 | 0.80 |
| A46 | answered | q | 12 | objected | no | yes/yes/yes | unknown | 0.32 | 0.00 |
| A47 | abandoned-in-effect | q | 9 | objected | no | yes/yes/yes | unknown | 0.33 | 0.11 |
| A48 | answered | q | 10 | objected | no | yes/yes/yes | unknown | 0.67 | 0.50 |
| A49 | not | claim | 0 | undetermined | no | no/no/skipped | decision | 0.31 | 0.13 |
| A50 | answered | q | 0 | undetermined | no | skipped/no/skipped | interpretation | 0.71 | 0.33 |
