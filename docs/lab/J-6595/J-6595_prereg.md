# J-6595 pre-registration (written 2026-12-26, before any model call)

Second pass of the capture fidelity check (J-6442, F-7845). Same 43 real rows and 20 shuffled rows. Offline, Du down.

- Bar: balanced accuracy at least 0.70 AND at most 2 false rejects of 29, on the J-6442 labels (reader 1), at rep 0.
- Arm a_prev: the J-6442 ask plus my previous reply, only on the rows whose capture read it. Other rows keep the
  J-6442 verdict. Replies are recovered from the memory database (read-only).
- Arm b_narrow: three separate asks (same party; does he state the point; is it reversed). A row is flagged when any
  one fires. No previous reply. It does not ask about over-generalisation, so those faults are not expected to be caught.
- One change at a time: a_prev and b_narrow are not combined.
- Exploratory only, cannot pass the bar: b_narrow OR a J-6442 wide verdict of swapped, added or opposite (chosen after
  seeing that J-6442's false rejects are all "broader").
- Second reader: claude (J-6595) labelled a shuffled sheet of the 43 rows without labels before this file was written.
  Not fully blind (the J-6442 review names several rows) and the same model family as reader 1, so it is weak
  independence. 40 of 43 agree, kappa 0.84. Reported: reader 1, reader 2, and the agreed rows.
- The narrow asks were written knowing the failing rows. No example from the rows is in them, but this is a
  development set, not a held-out one. A pass would need new captures before any wiring.
- No live wiring.

## Result (run 2026-12-26 23:19 to 2026-12-27 00:19; 492 calls, no errors; pre-check passed)

Neither arm passes. Primary (gemma, rep 0, reader 1): a_prev caught 6/14 with 4/29 false rejects, balanced accuracy
0.645. b_narrow caught 6/14 with 4/29, 0.645. J-6442 baseline: 6/14, 6/29, 0.611.

- a_prev removed two false rejects (61cd1fd1, fdfab90c) in all three repeats, and changed no verdict on the other
  seven reply rows in gemma except one of three repeats on 30e997dd (a bad row, now flagged once). Gemma rep 1 reads
  0.716 with 2 false rejects and rep 2 0.698 with 3: near the bar, but the pre-registered read is rep 0.
- b_narrow on gemma missed the target row ee6760f2 (the reverse ask said not reversed), which the wide ask catches.
  On falcon the narrow asks flag 13/14 bad and 21/29 ok, mostly the "same party" ask: not usable.
- Speaker swap: gemma's narrow asks flag one of the two (cffa09e0), not a5941101.
- Against reader 2 and the agreed rows the order of the arms is similar and no rep-0 arm reaches 0.70.

Only the first build of the reply file was wrong (it took later turns for some rows); those calls were dropped before
any scoring and rerun.
