# Result record, step 1: what the reader found (J-6490, 2026-12-25)

Plan: `docs/staged/result_record.md` sections 3, 6, 7. Decision: D-1634.
Script: `scripts/result_record_read.py` (read-only, no model call). Test: `scripts/_test_J-6490_result_record_read.py`.
Output: `docs/lab/J-6490_data/result_rows.jsonl` (1,666 rows, 3.46 MB) and `result_rows_summary.json`.
Window: the 14 days to 2026-12-24 19:41:17 UTC, the same as J-6476. Everything is capped at the window end.

## 1. Pass and fail (design section 7)

| Check | Result |
|---|---|
| Reproduces J-6476 from its own rows | **Pass.** 131 world acts, 68 refused, 49 next tries of the same hand within a day, 47 refused again |
| Second run identical | **Pass.** Same sha256 for both files on two runs (rows `6f4a7da8...bdf36`) |
| Deed rows with no answer_class | **Pass.** 0 of 1,477 |
| Refusals that find no row | **Pass, with one caveat.** Every one of the 68 gets a row with an answer. 3 of 68 (4.4%) have no deed record |

The caveat is D-1634's defeater, so it is stated in full. By J-6476's own rule (the deed record must carry the same hand
name) 8 of 68 refusals (11.8%) find no deed record, which is over the 10% line. 5 of those 8 do have a deed record: it
is filed under the hand name `act.answer`, not `fire`. The reader finds them through the dispatch trace, by the same
answer text within 8 seconds. With that join 3 remain (douse_fire 2, fire_lay 1). So the defeater is not tripped, but
only because of a join the design did not name. D-1634 stands.

## 2. How clean the joins are

- Grade to deed record: 113 graded acts joined, median gap 0.02 s, largest 0.07 s, none over 2 s. J-6476's 300 s
  window was far wider than needed. No deed record is claimed by two graded rows.
- The hand name on a deed record is not the hand family. 1,082 of 1,477 deed rows come from the percept writer and are
  named `look.answer`, `move.answer`, `move.standpoint` or `act.answer`. The trace and the grade log name the family
  (`look`, `move`, `fire`). The reader adds a `family` field: 167 rows join to the trace by hand name, 74 by the same
  answer text, 66 by the family prefix and nearest time (the loosest of the three), and 1,170 have no trace row at all.
  An `act.answer` row with no trace row keeps the family `act`, which is no hand: 33 of the 40 `act.answer` rows in the window.
- 27 fired acts in the window left no deed record: beachcomb 11, move 5, gather 4, fire 2, whittling 2, douse_fire 2,
  fire_lay 1. 3 refusal answers exist only in the refusal-kind shadow log, cut there to 100 characters.
- The grade and the answer text disagree on 10 of 129 graded acts that have an answer: graded ok, but today's
  `is_refusal` reads the answer as a refusal (dry barrel 3, dry lamp 2, carrier note 2, door already open, grate empty,
  soil already wet). Not checked: whether these were graded before the wording census (J-6316, J-6347) went in.
- `refusal_kind` gives no kind to most refusals. Of 68 graded refusals: unknown 49 (72%), precond 10, already 9,
  skill 0. The unknown ones are a few plain sentences: dry barrel 15, waterlogged bed 10, note with nothing the
  carrier brings 8, no dry logs 3, nothing to saw 3, dry lamp 3. Design question 5 said to fix the table only if the
  unknown share is large. It is large.

## 3. The three F-7709 counts

1. **Same answer text across retries: 44 of 47.** In 41 of those 44 the deed words had changed. (With deed records on
   both sides, as J-6476 counted: 43 of 46; J-6476 had 40 of 43 because it missed the `act.answer` rows.)
2. **Hand differs from what the clause names: cannot be counted from the logs.** The sentence dispatched and the reader
   that chose the hand are on 0 of 1,477 deed rows and 0 of 68 refusals; the trace keeps a clause only for a hand that
   declined. A word test (the deed words name another hand and not this one) finds 6, and only 1 of the 17 refusals
   that J-6480 labelled wrong-hand by reading. The word test is useless for this.
3. **refused_precond repeating: 4 of 47** (already then already 4, unknown then unknown 39). This count means little
   until the kind table is fixed, since 39 of the 47 repeats have no kind.

## 4. The other fields

- **could_be_no.** 30 hands fired in the window; 9 have never refused in their whole history (ask, beachcomb,
  climb_tree, harvest, keep, keepsake, move, whittling, wrist). 278 of 1,504 fired rows are from those hands. 1,114 of
  1,390 ok answers come from a hand that has refused at least once; most of those are `look`, which has refused but
  rarely, so "has ever refused" is a weak test. A rate would say more than a yes or no.
- **held.** 372 of 1,504 fired rows have something joined: intention from the same trace row 152, own words by nearest
  meaning 146, own question by nearest meaning 80, stand by a judge 58, reply 6. Only 2 fired rows carry an item known
  by construction (the reply). Nothing certain is on disk for the rest.
- **after.** Next thought found for 1,499 of 1,504 fired rows, next row of the same hand for 1,481. After a refusal the
  next act was a different hand 55 times of 68, the same hand 13. Per hand (refusals, next act another hand, next try
  changed the deed words, next try got the same answer): water 16, 11, 14, 14; dig 10, 8, 10, 9; note 8, 8, 8, 7;
  fire 7, 4, 7, 4; woodwork 6, 5, 5, 2; net 5, 3, 4, 3. This is the count section 7 asks the row to be able to state.
- **Acts with no answer.** 157 rows from the trace: held for place 66, held busy 72, no hand 19. They carry the
  thought whole but no clause, and the deed object is cut to 60 characters in the trace.
- **Acts that are not hands.** 1 tune and 4 reply candidates that were not dispatched in the window. Too few to judge.

## 5. Are steps 2 and 3 still needed

**Step 2: yes, but smaller than designed.** `answer_class`, `decision`, `hand_world`, `could_be_no` and `after` come
out of the view cleanly and need no live field. Four things cannot be recovered and need to be written at the time:
`clause`, `hand_by`, the hand family (so `act.answer` and `look.answer` rows say which hand they were), and the `held`
items known by construction (the resolved intention, the walk, the question shown).

**Step 3: not needed for counting.** The view already makes the held, busy and no-hand rows from the trace. It is
needed only for the clause on those rows, which step 2's clause field would carry if dispatch also notes them. The 27
fired acts with no deed record are a separate small gap: hands graded outside the dispatcher note no deed.

Both steps still wait for Travis to confirm the row. Nothing live was changed here.

## Not checked

The 66 family-prefix trace joins were not read by eye. The reply and tune rows were not checked against their stores
beyond the test fixture. `could_be_no` reads a hand that can refuse but has not yet as "cannot" (design question 3).
