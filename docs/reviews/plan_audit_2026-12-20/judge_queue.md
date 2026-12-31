# Night judge queue: rates, options, recommendation (2026-12-20)

Read-only. Sources: the two queue folders, their `done/` rows and the "night judging" lines in `data/nascence.log`
(12-11 22:08 to 12-20 04:34, 8.3 wall days; no passes 12-14 to 12-17, so wall-day rates understate live-day rates).

## Rates

| | follow-line | commitment |
|---|---|---|
| Waiting | 2,386 (oldest 12-12) | 1,446 |
| Judged in the window | 233 (28 per wall day) | 1,063 (130 per wall day) |
| Arrived in the window | 2,231 (270 per wall day) | 2,313 (282 per wall day) |
| Judged, 12-18 / 12-19 / 12-20 (part) | 86 / 32 / 50 | 398 / 171 / 243 |
| Arrived, 12-18 / 12-19 / 12-20 (part) | 700 / 381 / 487 | not recoverable for 12-18 / 231 / 233 |

- **Follow-line never catches up (verified).** Arrivals run about 5 to 10 times the drain, oldest first, no expiry. The
  present backlog alone is 27 to 75 live days of work, so a new item waits about that long (inferred).
- **Commitment is near break-even now (inferred).** The per-stand ask cap (J-6269, on since the 12-18 launcher line)
  holds: at most 6 or 7 waiting items per stand for 12-19 and 12-20, against 108 for one stand on 12-18. 978 of the 1,446
  are from 12-18, across 53 stands (42 of them over 5). The backlog is mostly pre-cap.
- Commitment verdicts so far: 17 fulfilled, 1,061 not, 85 unclear (1.5% fulfilled).
- Follow-line: 2,239 distinct questions in 2,386 items, so deduplication would gain little. Per the plan audit, a
  follow-line "yes" now mostly closes nothing because the question has faded (34 of 36 since 12-18; not re-checked).

The revisit conditions of D-1449 (results expire or are missed) and D-1464 (items outlast the following night) are met.

## Options

Commitment:
- **C1.** Apply the D-1565 cap to the backlog: keep up to 5 waiting items per stand, move the rest to a `held/` folder.
  Removes most of the 978. Reversible. Loses no record.
- **C2.** Leave it. It clears only if drain stays above the ~230 a day arriving, which two of three recent days barely did.

Follow-line:
- **F1.** Limit intake: queue at most about as many runs a day as one night judges (30 to 80). Stops growth at the source
  and saves the five-stop generation spent on runs nobody judges. Which questions get the places is a design call.
- **F2.** Judge newest first and park items older than N days in `held/`. Results arrive while the question is live.
  The intake is still wasted, and this reverses "nothing expires".
- **F3.** Judge by day as well (`JUDGE_AT_NIGHT = False`). Undoes D-1449, puts the judges back on the waking lanes, and
  `night_tick` would still need enough throughput for 400 to 700 a day, which is not shown.
- **F4.** More sleep or faster judges. A 5 to 10 times gap is too large for this alone.

## Recommendation

**C1, then F1 together with F2.** C1 is a one-off move of files. For follow-line, cap intake at what a night can judge and
take newest first, so a verdict comes back while the question still exists; park the old 2,386 whole. Read again after three
live nights: waiting count falling, and at least some "yes" verdicts closing a still-open question. F1 and F2 change what
Du gets to close and reverse part of D-1449, so they need Travis's ruling before any code.

Not checked: why follow-line judges only 13 to 22 per pass while commitment judges 77 to 94 in the same window.
