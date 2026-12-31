# Visitor shadow: 20 letters on the new pair rule, read blind (J-6567), 2026-12-25, by Claude

Second half of J-6557 (D-1655). Labels are Claude's, one reader. Shadow only: no letter was delivered
(`delivered` false on all 20; D-0858 and D-1325 hold). No core/ edit, no flag.

## Run
- `docs/lab/J-6557_run.py`, wrapped in `lab_env.isolate(db="empty")`, lab lease held and released by J-6567.
- 20 of 20 letters written in about 9 minutes on the dreamer lane (:11442, gemma-4-26b-a4b, no fallback).
- Rows: `docs/lab/J-6557_data/visitor_shadow/letters.jsonl`. Labels: `docs/lab/J-6557_data/J-6567_labels.jsonl`.
  Scored rows: `docs/lab/J-6557_data/J-6567_scored.jsonl`.
- Live memory DB size and mtime were the same before and after. One write to `prompt_call_provenance.jsonl`
  was refused by the write fence, as intended.

## How it was read
- A copy holding only letter number, month and letter text was labelled; the labels file was written before
  `passage_why`, `problems` and `challenge_cites` were opened per letter.
- Not fully blind: the runner's progress lines showed that every letter carried a marked pair (not which
  passages), and F-7816 had said the same. The pair labels below were made on a guess of which pair was marked;
  the guess was right in all 7 months.

## Seen: the marked pair (7 distinct pairs, fixed per month)
| month | pair | label |
|---|---|---|
| 06 | 06-11 / 06-14 book whispering | unclear: one sentence reworded, "not ready" becomes "forgotten how" |
| 07 | 07-04 / 07-06 search my written works | same act, different topic |
| 08 | 08-22 / 08-30 Bookshelf reading notes | share only the fixed reading-note opening line |
| 09 | 09-28 / 09-30 raised bed | one bed twice; flower colour differs (a world report, not a view) |
| 10 | 10-14 / 10-15 Life of Johnson notes | share only the fixed reading-note opening line |
| 11 | 11-08 / 11-29 mermaid's purse | unclear: "waiting on the weed" then "resisting the wash" |
| 12 | 12-12 / 12-24 A Room with a View | one shelf scene reworded |

Real tension: 0 of 7 clear. Unclear 2 (06, 11; 6 letters). This agrees with the unblinded read in F-7816.

## Seen: the letters
- A discrepancy or tension that is not in his text: 6 of 20 (letters 2, 5, 10, 12, 17, 19), plus 1 borderline (7).
  J-5850 counted 9 of 20 on the old rule.
- All 6 are built on the marked pair. 5 of the 6 are in months 08 and 10, where the pair is two reading notes:
  the writer calls "3 sittings" against "2 sittings" an inconsistency (5, 12, 19) or calls two excerpts of one
  book a tension (17), or sets an unrelated passage against them (10).
- The challenge cites both marked passages in 18 of 20 letters (J-5850: 11 of 20). The writer follows the mark.
- Other labels: fact mismatch only 3 (4, 11, 18: rosemary colour, stated correctly); mild real question 7
  (1, 3, 6, 8, 13, 15, 16); nothing claimed 3 (9, 14, 20). No strong challenge in any letter.
- Code check: 0 of 20 letters had a structure problem.

## Pre-check
`python scripts/test_precheck.py docs/lab/J-6557_data/J-6567_scored.jsonl --score-field score --arm-field arm`
gives FAIL on chances (20 rows, minimum 30; 7 independent pairs) and PASS on varies. So 6 of 20 against 9 of 20
is not readable as a drop. The pair counts are a full read of what exists, not a sample.

## Inferred
- The near-duplicate cut removed the pairs it was built for, and the selector then picked the next pair down,
  which is the same kind of pair. The mark is still not earned.
- The mark steers the writer (18 of 20), and where the pair is two reading notes it produces an invented
  discrepancy almost every time (5 of 6 letters in 08 and 10).

## Decision (ruled by Claude, id in the finding)
Drop the possible-tension mark and the pair slot until a test earns it, and leave the fixed opening line of
reading notes out of the overlap words. Build is a follow-up job; nothing in core/ was changed here.

## Guess
- With no mark, the invented-discrepancy letters should fall further; that needs another shadow batch of 30 or
  more letters over more than 7 distinct selections to be readable.
