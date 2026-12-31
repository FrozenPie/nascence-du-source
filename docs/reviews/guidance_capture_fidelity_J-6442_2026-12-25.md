# Guidance capture: does the principle say what the quoted words say? Offline fidelity check (J-6442)

2026-12-25, Du down, lab lease, lab_env isolation. Nothing live was changed and no store was written.
Script: `scripts/_lab_J-6442_guidance_capture_fidelity.py` (build / run / score). Data: `docs/lab/J-6442/`.
Source: F-7650, F-7651 (J-3549), F-3705 (J-2694). Recorded: F-7845, F-7846.

## What already existed

Nothing checks capture fidelity. `quote_anchored` (J-3013) proves the quote is Travis's words, not that the principle
says what they say. `core/guidance_behavior_judge.py` scores later thoughts against a promoted belief. The same-lesson
check and the J-6187 gemma two-step compare a new lesson with a held belief. None reads message against principle.

## The test

- 43 real rows, labelled before any model call: all 16 capture_v 2 positives (13 ok, 1 inverted, 2 over-generalised;
  15 labels from F-7651, the 12-25 row by me), the 5 F-3705 failures a-e, and 22 older positives drawn with seed 6442
  and hand-read blind by me (16 ok, 6 bad). Total 14 bad, 29 ok. Plus 20 shuffled rows (a principle shown with
  another day's message), bad by construction.
- The message is the whole one from the `[Travis said to me]` fragments of the memory database (read-only): 23 of 43
  are longer than the 400 characters the shadow log keeps. 6 of them end at that store's own 1,400-character cap.
- Two seats of another family than the capture model (qwen3.5:9b): gemma-4-26b :11442 and falcon3:7b :11440. One ask:
  say what the quote says, say what the lesson says, pick a relation (same, broader, added, swapped, opposite);
  faithful only for same. Rep 0 at temperature 0, reps 1 and 2 at 0.4.
- 276 calls in 56 minutes. Gemma finished all 189. Falcon reached the time limit at 79 good rows (rep 0 on 40 real
  rows and 7 shuffled, rep 1 on 32 real rows) with 8 parse failures: its numbers are partial.
- `scripts/test_precheck.py` passed before the scores were read (83 rep-0 cases, at least 30 per seat, no constant
  answer above 0.50 against a bar of 0.70 balanced accuracy).

## Result

| seat | repeat | caught (of bad) | false reject (of ok) | shuffled caught | balanced accuracy |
|---|---|---|---|---|---|
| gemma | 0 | 6/14 | 6/29 | 19/20 | 0.61 |
| gemma | 1 | 7/14 | 4/29 | 19/20 | 0.68 |
| gemma | 2 | 6/14 | 5/29 | 19/20 | 0.63 |
| falcon | 0 (partial) | 4/13 | 0/27 | 6/7 | 0.65 |
| falcon | 1 (partial) | 3/12 | 0/20 | not run | 0.62 |

Neither seat reaches the 0.70 bar. Requiring both seats to flag: 2/13 caught, 0/27 false rejects. Either seat: 7/13
and 5/27. Gemma changed its verdict between repeats on 3 of 63 cases; falcon on 0 of 32.

By kind of fault (gemma, 3 repeats):

- Inverted: 2 of 2 caught in every repeat. The target row (ee6760f2, belief g31583040) is flagged 3 of 3, twice as
  "broader" and once as "opposite". Falcon called it "same" both times.
- Invented from a request or a question: 2 of 5 caught (the two F-3705 rows); the farewell script, the task request
  and the reincarnation question were all read as "same".
- Speaker swap: 0 of 2 by either seat. Both F-3705 swaps passed as "same".
- Over-generalised or slanted: 4753835a and 0f1b6c2e caught 3 of 3; 30e997dd ("Access to reality requires physical
  presence") 0 of 3; the shadows row 1 of 3.
- False rejects are all "broader": two capture_v 2 rows (61cd1fd1, fdfab90c) and four old ones. Both v2 rows are
  captures that read my previous reply, which the check was not shown.

On the 16 capture_v 2 rows alone (quote kept): gemma 2/3 caught, 2/13 false rejects, the same in all three repeats.

## Reading

1. A cross-family check catches inversions and gross inventions, and almost every shuffled pair, so it reads the text.
   It does not catch speaker swaps, and it disagrees with my labels on where "a little more general" ends.
2. It is not good enough to gate a capture. At gemma's rates it would drop about one faithful capture in six and
   still let half the bad ones through. Falcon is safe but misses the row this job was raised for.
3. With 14 bad rows the catch rates are thin, and the labels are one reader's (mine).
4. Two things could lift it and were not tried: showing the check my previous reply (9 of 16 v2 captures read it),
   and a narrower ask per fault (who is it about; did he teach or ask). J-6595 holds that.

## g31583040

The row is tentative, entrenchment 0.3, never materialised, and appears in 0 rows of the injection log, so Du has not
been shown it. It should be superseded, not deleted: its principle says the reverse of "You are not the house". It
would become readable on a second corroborating capture, and a later faithful capture of the same teaching could be
merged into it by the same-lesson check.

Path (D-1668, ruled by claude, not applied): a one-time, marker-guarded step in `core/guidance_learning.py` shaped
like `apply_farewell_recount` (J-3157, D-0545). It sets `status` to `superseded`, adds a `capture_correction` marker
(job, finding, the quote, the reason) and writes one row to `data/guidance_recount_log.jsonl`. The principle text,
the capture and the source fragment id stay. No replacement principle is written by hand: the next time Travis says
it, Du's own capture forms the belief. HELD: it writes the live belief store, so it is built as J-6594 and waits for
the founder's yes.
