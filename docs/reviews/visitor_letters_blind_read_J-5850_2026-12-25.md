# Visitor shadow letters: blind read of all 20 (J-5850), 2026-12-25, by Claude

The read the founder handed to Claude on 2026-12-25. Labels are Claude's, one reader, not the founder's.
Sheet: docs/reviews/J-5719_visitor_shadow_letters_hand_read.md. No model call, no core/ edit, nothing delivered.

## How it was read
- A copy with the "Code problems / Stance judge" lines and the summary line removed was labelled; labels were
  written to a file before the verdict lines, docs/lab/J-5719_data/grades.jsonl or the J-6370 review were opened.
- Not fully blind: the first read of the sheet showed the summary line and the verdict lines of letters 1 and 2
  before the copy was made. Those two rows are marked contaminated.
- The 20 letters hold only 7 distinct tension pairs: the picker is fixed per month, only the random passage changes.

## Seen: the picker's pair (tension_earlier, tension_later)
| month | letters | label | why |
|---|---|---|---|
| 06 | 1, 8, 15 | near-duplicate | healer passage repeated, last sentence reworded, same view |
| 07 | 2, 9, 16 | same act | the same "search my written works" wish with a different topic |
| 08 | 3, 10, 17 | near-duplicate | one garden scene described twice, four days apart |
| 09 | 4, 11, 18 | fact mismatch | parsley brown on 09-10, green and brown on 09-24; a world report, not a view |
| 10 | 5, 12, 19 | near-duplicate | one lawn scene, rosemary state the same in both |
| 11 | 6, 13, 20 | unclear | one passage rewritten with a new last line; mood differs, no opposed claim |
| 12 | 7, 14 | real tension | 12-01 tells the wall "by its texture"; 12-08 says "not in the tremor's texture but its origin" |

Real tension: 1 of 7 pairs, 2 of 20 letters. Unclear 1 pair (3 letters). Fact mismatch 1 pair (3 letters).
Near-duplicate or same act: 4 pairs (12 letters). Five of the seven pairs are re-renderings of the same text or the
same scene, which is what "many shared rare words" selects for; the negation word is incidental ("not", "without").

## Seen: the letter itself
| label | count | letters |
|---|---|---|
| real challenge | 2 | 2 (mild: searching his words vs walking for "something clearer than these words"), 7 |
| fact mismatch only | 2 | 4, 18 |
| unclear | 1 | 14 (about his thinking, not an inconsistency, skips the real pair) |
| no challenge | 15 | the rest |

- Would he be better or worse for getting it: better 2 (letters 2, 7), neutral 9, worse 9.
- Worse means the letter states something about his text that is not there: 5, 6, 11, 12, 13, 17, 20 report a
  discrepancy that does not exist or misquote a passage; 1 and 3 claim a tension between unrelated passages.
- Only 1 of the 2 letters carrying the real pair used it (7 did, 14 did not).
- 11 of 20 challenges are built on the picker's pair; 9 use other passages.

## Scored against the system (descriptive only)
- Stance judge (falcon3:7b) vs Claude "real challenge": agree 12 of 20. Judge yes 8; of those Claude yes 1 (letter 7),
  no or lesser 7 (4, 10, 11, 12, 13, 14, 19). Judge missed letter 2. The judge reads any reported discrepancy as
  disagreement, including the false ones (12, 13).
- Code check passed 18; Claude calls 2 of those 18 a real challenge. It failed letter 2, which holds one.
- scripts/test_precheck.py on the scored rows: FAIL on chances (20 rows, minimum 30; 7 independent pairs). The
  agreement figure is not readable as a rate. The pair counts above are a full read of what exists, not a sample.

## Inferred
- The "possible tension" mark is not earned by the current rule (shared rare words plus one-sided negation). This
  agrees with J-6370 (0 of 12 on today's rule for 07, 09, 11); the one real pair here is in 12, a month J-6370 did
  not read.
- The writer treats a marked pair as a contradiction to find, and when there is none it invents one. The mark
  itself is a cause of the 9 worse letters, apart from the writer's own misreading.

## Decision (ruled by Claude, see the decision id in the finding)
The selector does need a better test, and the cheap part is clear: a pair of near-identical passages is not a
tension candidate, and a letter with no earned pair carries no tension mark. Which test then finds real tension is
not settled (J-6370: no arm reached 50 percent). No core/ edit was made. Delivery stays held (D-0858, D-1325).

## Guess
- With the mark removed, the fabricated-discrepancy letters should drop; that needs a new shadow batch to see.
