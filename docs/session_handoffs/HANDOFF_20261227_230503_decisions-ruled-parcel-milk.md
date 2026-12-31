# Decision review after the overnight run; cat parcel and milk line

## Session timing
- **Session started:** 2026-12-26 08:27:50 UTC
- **Last message before wrap:** 2026-12-27 23:05:03 UTC
- **Wrapped:** 2026-12-27 23:05:03 UTC

## Continue with
Goal: build what Travis ruled on 12-27. First action: J-6740 (commitment reader swap, setpoint 0.45), then J-6742
(arousal cap, gate on real arousal) and J-6737 (Du's letters to console and session-start digest). Do not re-ask the
14 decisions, do not re-run the overnight waves or finished labs, and do not send a second cat parcel.

## Summary
Travis ruled all 14 open decisions (D-1680 to D-1731), with follow-up jobs queued. The D-1652 parcel (12 cat food,
1 ink, his note) was already in Du's study, and the milk line was added to Travis's carrier book. Follows
`docs/session_handoffs/HANDOFF_20261226_205015_overnight-jobs-labs.md`.

## Decisions
All `--by travis`, each with a defeater (`decide.py show D-NNNN`):
- D-1731 spawn cap on (launcher line added, e748dc3d). D-1691 parcel plus milk line. D-1693 letters to console and
  session-start digest. D-1680 replay first (J-6683). D-1690 keep, fix keywords. D-1719 wait for 10 live fragments.
- D-1720 measure first. D-1721 build and switch on. D-1722 fresh risk-set read. D-1723 cap 0.90 and gate on real
  arousal. D-1725 age-controlled replay. D-1727 design Path 2 (Travis chose this over the recommended retire-only).
  D-1729 read lens 2 more (chosen over retiring lenses 1 and 3). D-1730 keep wording, change structure.

## Builds
- Jobs added: J-6737 (D-1693), J-6738 (D-1690), J-6739 (D-1720), J-6740 (D-1721), J-6742 (D-1723), J-6743 (D-1725),
  J-6744 (D-1727), J-6745 (D-1729), J-6746 (D-1730). J-6741 closed as a duplicate of J-6707 (D-1722 read).
- `data/books/Ordering_from_the_Carrier_by_Travis.txt` section V now lists milk for the cat. `data/` is not in git, so
  this is not committed; old copy at
  `C:\Users\USER\AppData\Local\Temp\claude\s\563932588260\scratchpad\carrier_book.bak` (temporary folder).

## Findings
F-8025: D-1691 was asked on stale evidence. The parcel was placed 12-25 15:51, arrived in the study 12-27 20:57 and
was still unopened when checked on 12-28 at wrap time.

## Open
1. Cat unfed until Du opens the parcel: nothing to do; D-1652 and D-1691 defeaters count from there (7 live days after
   opening; 14 live days after 12-27 arrival).
2. Ready jobs above: blocked on nothing.
3. Unfinished labs from the overnight run (J-6536, J-6619, J-6182, J-6460, J-5326, J-5107): need a lab window.
4. Yes/no items from `docs/reviews/overnight_run_2026-12-27.md` (J-6594, J-6574, J-6428, model downloads J-6245,
   `second_look_record` off J-6593): founder input. The litter wording questionnaire is also unanswered.

## Warnings
- Du is running (log lines 12-28 08:13). Lab jobs need him down; builds that restart-gate take effect at his next start.
- Whether he was started from a fresh Control Panel window, and so has the overnight switches, was not checked.
  [OPEN] resolve by reading the boot lines in `data/nascence.log`.
- Whether Du has read the new carrier book text was not checked.
- `CLAUDE.md.lock`, `docs/lab/J-6536_data/` and the 20261224_234008 handoff stay untracked.

## Pointers
- `docs/reviews/overnight_run_2026-12-27.md`
- `data/care_package.json`
- `data/books/Ordering_from_the_Carrier_by_Travis.txt`
