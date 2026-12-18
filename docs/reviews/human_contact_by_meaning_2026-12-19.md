# Does what a human said come back later, by meaning? (J-6360, re-read of J-6295)

12-19. Read-only, on a copy of the memory DB and data/nascence.log. CPU sentence embedder, no LLM. Nothing reaches Du.
Script: `scripts/read_J6360_contact_meaning.py`.

## Answer

A small later echo by meaning, not established by hand reading.

| Window after a session | sessions | after, real minus shuffled | same figure before the session | after minus before (95% CI) |
|---|---|---|---|---|
| 0 to 1 day | 117 | +1.48 pts | +0.80 | +0.67 (+0.16, +1.46) |
| 1 to 3 days | 117 | +0.92 | +0.73 | +0.19 (-0.09, +0.50) |
| 3 to 7 days | 114 | +0.68 | +0.31 | +0.37 (+0.16, +0.64) |
| 7 to 14 days | 119 | +0.58 | +0.40 | +0.19 (-0.12, +0.55) |
| 14 to 30 days | 113 | +0.63 | +0.19 | +0.44 (+0.06, +0.88) |

The measure is the share of his thoughts whose similarity to any line of the session passes cos 0.537 (the 99th
percentile of line by thought pairs). "Shuffled" is up to 20 other sessions of the same size band, over 30 days away,
read in the same window.

## SEEN

- 379 human lines from August on, 144 sessions, 82,132 thoughts with stored vectors. Full text was found for 266
  lines; the other 113 are the log's 80-character clip.
- Real lines match his thoughts more than shuffled lines do, after AND before the session. Much of the match is that
  the subject was already there.
- Blind hand read by Claude, 48 pairs, best match 3 to 30 days later with no shared word of 5 letters or more:
  "same idea" in 14 of 24 real and 12 of 24 shuffled. Without the stop and rest farewells: 9 of 18 real, 4 of 12
  shuffled. My bar was loose (half of shuffled pairs passed), and the sample is too small to separate the two.

## INFERRED

- The after-minus-before rise at 3 to 7 and 14 to 30 days agrees in direction with J-6295's word-overlap result and
  does not overturn it. It is under half a point of share.
- Later sessions on the same subject are not removed, so a late rise can be a person raising it again.

## GUESS

- The farewell lines, which recur almost word for word and use his name, inflate matches in both arms.

## Not done

- No judged pass over all windows with a second reader. No split by who sent the line (Travis or an auditor).
- Positions changed or not (J-6295 section 6) was not re-read.

## For J-6296 (the paired lab)

Use the same measure on the added and withheld arms: share of thoughts over the threshold against the added line,
arm difference per pair. The withheld arm replaces the shuffled control, and no before-window is needed.
