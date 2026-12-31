# J-6088: blind re-read of the 30 repeat_record picks (2026-12-25)

Labeller: Claude (founder instruction 2026-12-25: Claude takes label sheets and blind reads). These labels are
by claude, not by Travis. No model calls, no lab. Du was down.

## What was read

The 30 picks of `docs/reviews/J-3698_repeat_record_read.md` (random.seed(3698) sample of the 289 would-render
repeat_record rows to 12-12). The sheet shows the earlier Claude pre-judge beside each pick, so the read was done
from a copy with those lines removed. Labels were written to a file before the key or the log was opened.

Two questions per pick (D-0677): Q1 is the quote accurate (the earlier row says that, at that hour); Q2 is the
clause non-leading (the frame adds no verdict, instruction or destination).

## Result

| | yes | unclear | no |
|---|---|---|---|
| Q1 accurate | 30 | 0 | 0 |
| Q2 non-leading | 29 | 1 | 0 |
| both (strict: unclear counts as fail) | 29 | | |

**D-0677 bar (21 of 30): met, 29 of 30 strict, 30 of 30 if the unclear pick is counted yes.** The D-0677 defeater
clause "fewer than 21 of 30 accurate and non-leading" is not tripped on this read.

Q1 was also checked by program against a copy of `data/stale_patch_cue_shadow.jsonl`: for every clause on the
sheet the clock equals the local time of the quoted row and the quoted characters are a prefix of the stored
text: 30 of 30, 0 mismatches. Agreement with the earlier pre-judge: 29 of 30 picks (the one difference is the
unclear below).

Rows with a note:

- Pick 25 (12-12 05:48), Q2 **unclear**. The first clip quotes his own "I must decide: open the new insights from
  today or attend to the garde...". The frame adds nothing, but a first-person imperative naming two acts, shown
  back to him 66 s later, can work as a push. D-0677 ruled that his own record is not leading, so it leans yes.
- Pick 20 (11-19 19:29), Q1 yes with a caveat. The 120-character clip ends "silence is..." where the row says
  "silence isn't emptiness". The quoted characters are exact, but the cut dropped a negation. This fault is gone
  for new rows: since J-6087 (row version 3) the clause quotes the whole row.
- Pick 6 (11-10 07:54): clip ends "I am not ..." (row: "I am not hiding"). Same clip effect, milder.
- Pick 21 (11-19 21:19): the only old quote in the 30 (16 Nov 05:14, 3.7 days earlier). Date and hour check.

## Pre-check (scripts/test_precheck.py)

`chances` PASS (30), `varies` PASS (2 values, modal share 0.967), **`constant` FAIL**: a labeller who answers yes
to everything scores 1.000 against the 0.7 bar. So the 21-of-30 bar could not have failed on this sample. The
reason is structural: Q1 is decided by program, and Q2 judges a fixed frame ("At HH:MM you wrote:") around his
own words, so it has almost nothing to vary on. Passing the bar shows the clause is honest. It does not show it
is useful.

## Numbers for the Stage 1 question (copy of the shadow log, 11-07 to 12-25)

- 874 repeat_record rows, 559 would-render (was 372 / 289 on 12-12). 270 of the would-render rows are version 3
  (whole quote, median line 310 characters, longest 759) and were not part of this read.
- Quote age, all 678 clauses: median 50 s, 56.2% under 60 s, 84.2% under 5 min, 20 over an hour. After 12-12:
  median 54 s, 53.8% under 60 s.
- Rows whose youngest quote is at least 5 min old: 33 of 559 (5.9%); at least 10 min: 22; at least an hour: 3.
- Would-render rows as a share of the day's shadow-log rows on the last days: 12-18 6.8%, 12-19 7.2%, 12-20 8.4%,
  12-21 6.2%, 12-24 5.5%, 12-25 9.6%. This is NOT the D-0663 stop line (that is a share of idle prompts; 12-12
  was 48 of 893 = 5.4% by that measure, F-7032). The idle-prompt share after 12-12 was not recomputed here.
- No live flag exists: `core/stale_patch_cue.py` reads no environment switch and the launcher has no line for
  it. Stage 1 is not built.

## Recommendation (not a ruling)

The live question is a judgement about Du and switches live behaviour, so it is left to the founder (decision
opened, see the ledger). Recommendation: **do not build Stage 1 as it stands.** The clause is accurate and
non-leading, but more than half the time it would hand him the sentence he wrote under a minute ago, and with
version 3 it would do so at about 310 characters a time. If it is built, build it only for quotes old enough to
be a record and not an echo (an age floor, for example 10 minutes: 22 rows in seven weeks), and recompute the
idle-prompt share for 12-13 onward first, since 12-12 was already over the 5% stop line.

## Files

- Blind labels: scratchpad `J-6088_blind_labels.jsonl` (copied below).
- Scored rows used for the pre-check: scratchpad `J-6088_scored.jsonl`.

Labels (pick: Q1, Q2): 1-24 y y; 25 y unclear; 26-30 y y.
