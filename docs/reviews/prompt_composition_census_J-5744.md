# Prompt composition census, Level 0 (J-5744, run 2026-12-08)

Script: `scripts/prompt_composition_census.py` (rules and limits in its docstring). Read-only, no model calls.
**These are shares of prompt text, not of influence.** Do not quote them as "how much of Du".

## Last 30 days (median share per call, percent)

| Site | Rows | Median chars | Kind | Authored | History | Present input | Unattributed (pooled) | Given by heading rule alone (pooled) |
|---|---|---|---|---|---|---|---|---|
| reflection | 744 | 5242 | 36.6 | 17.6 | 34.2 | 10.5 | 0.0 | 29.8 |
| executive | 693 | 7321 | 54.9 | 12.6 | 17.1 | 15.3 | 0.0 | 11.8 |
| voice | 690 | 3120 | 55.3 | 24.3 | 4.7 | 15.6 | 0.0 | 5.3 |
| critic | 745 | 12708 | 80.0 | 13.1 | 2.1 | 5.9 | 0.0 | 2.0 |
| perception | 690 | 2743 | 93.2 | 0.4 | 0.1 | 6.3 | 0.0 | 0.1 |
| recall | 671 | 19025 | 18.4 | 4.8 | 75.2 | 1.6 | 0.0 | 78.5 |

## By month (median K / A / H / W, pooled U). A month with U of 10 or more fails the bar and is not to be used.

| Site | Month | Rows | K | A | H | W | U | Usable |
|---|---|---|---|---|---|---|---|---|
| reflection | 2026-05 | 209 | 35.2 | 22.8 | 19.0 | 6.7 | 17.5 | NO |
| reflection | 2026-06 | 2217 | 34.0 | 7.7 | 53.4 | 6.3 | 0.8 | yes |
| reflection | 2026-07 | 331 | 43.4 | 10.0 | 39.9 | 7.2 | 0.1 | yes |
| reflection | 2026-08 | 660 | 41.8 | 9.6 | 42.0 | 6.2 | 0.2 | yes |
| reflection | 2026-09 | 940 | 38.1 | 10.3 | 48.0 | 2.9 | 0.1 | yes |
| reflection | 2026-10 | 366 | 41.1 | 11.3 | 44.2 | 3.1 | 0.1 | yes |
| reflection | 2026-11 | 749 | 38.5 | 16.8 | 33.3 | 9.5 | 0.1 | yes |
| reflection | 2026-12 | 212 | 35.7 | 18.3 | 34.3 | 11.4 | 0.0 | yes |
| executive | 2026-05 | 206 | 25.3 | 21.1 | 22.4 | 11.7 | 16.2 | NO |
| executive | 2026-06 | 1951 | 37.3 | 8.0 | 46.4 | 8.8 | 0.9 | yes |
| executive | 2026-07 | 279 | 50.3 | 9.9 | 31.6 | 8.0 | 0.0 | yes |
| executive | 2026-08 | 594 | 46.3 | 9.5 | 34.5 | 9.2 | 0.0 | yes |
| executive | 2026-09 | 922 | 46.5 | 10.0 | 33.6 | 9.2 | 0.0 | yes |
| executive | 2026-10 | 361 | 46.3 | 9.9 | 33.5 | 9.6 | 0.0 | yes |
| executive | 2026-11 | 697 | 55.3 | 12.7 | 16.6 | 14.9 | 0.0 | yes |
| executive | 2026-12 | 210 | 54.7 | 12.5 | 17.5 | 15.0 | 0.0 | yes |
| voice | 2026-05 | 205 | 26.9 | 49.1 | 0.0 | 15.6 | 9.4 | yes |
| voice | 2026-06 | 1889 | 36.5 | 24.7 | 0.0 | 10.8 | 28.8 | NO |
| voice | 2026-07 | 278 | 54.8 | 25.8 | 0.0 | 18.5 | 0.2 | yes |
| voice | 2026-08 | 591 | 54.7 | 24.5 | 0.0 | 16.8 | 0.1 | yes |
| voice | 2026-09 | 921 | 55.1 | 23.8 | 7.1 | 13.2 | 0.0 | yes |
| voice | 2026-10 | 361 | 50.3 | 21.1 | 17.8 | 11.6 | 0.0 | yes |
| voice | 2026-11 | 694 | 55.4 | 23.6 | 5.2 | 13.9 | 0.0 | yes |
| voice | 2026-12 | 210 | 52.6 | 25.5 | 2.1 | 17.9 | 0.0 | yes |
| critic | 2026-05 | 209 | 15.0 | 36.6 | 0.0 | 24.3 | 15.3 | NO |
| critic | 2026-06 | 2228 | 60.7 | 10.7 | 0.0 | 16.3 | 11.8 | NO |
| critic | 2026-07 | 331 | 80.3 | 13.4 | 1.3 | 4.9 | 0.0 | yes |
| critic | 2026-08 | 659 | 80.4 | 13.4 | 1.3 | 4.9 | 0.0 | yes |
| critic | 2026-09 | 943 | 80.5 | 13.4 | 1.3 | 4.8 | 0.0 | yes |
| critic | 2026-10 | 366 | 80.5 | 13.4 | 1.3 | 4.8 | 0.0 | yes |
| critic | 2026-11 | 749 | 80.7 | 13.1 | 1.4 | 5.0 | 0.0 | yes |
| critic | 2026-12 | 213 | 67.4 | 21.7 | 2.1 | 8.8 | 0.0 | yes |
| perception | 2026-05 | 206 | 60.3 | 0.0 | 8.6 | 22.8 | 7.4 | yes |
| perception | 2026-06 | 1880 | 72.3 | 0.0 | 7.1 | 17.9 | 2.4 | yes |
| perception | 2026-07 | 279 | 88.9 | 0.0 | 3.5 | 7.6 | 0.0 | yes |
| perception | 2026-08 | 594 | 95.6 | 0.4 | 0.0 | 4.0 | 0.0 | yes |
| perception | 2026-09 | 924 | 96.1 | 0.4 | 0.0 | 3.5 | 0.0 | yes |
| perception | 2026-10 | 360 | 95.7 | 0.4 | 0.1 | 3.7 | 0.0 | yes |
| perception | 2026-11 | 695 | 95.3 | 0.4 | 0.1 | 4.2 | 0.0 | yes |
| perception | 2026-12 | 209 | 91.5 | 0.4 | 0.1 | 8.0 | 0.0 | yes |
| recall | 2026-05 | 69 | 30.9 | 0.5 | 46.3 | 18.5 | 3.3 | yes |
| recall | 2026-06 | 1759 | 27.4 | 0.4 | 63.8 | 5.6 | 2.4 | yes |
| recall | 2026-07 | 194 | 29.3 | 0.3 | 65.5 | 3.9 | 0.8 | yes |
| recall | 2026-08 | 464 | 20.9 | 4.8 | 68.8 | 3.1 | 0.3 | yes |
| recall | 2026-09 | 876 | 18.3 | 6.3 | 73.1 | 1.8 | 0.0 | yes |
| recall | 2026-10 | 356 | 21.5 | 7.0 | 69.3 | 2.0 | 0.0 | yes |
| recall | 2026-11 | 662 | 20.4 | 5.6 | 72.4 | 1.7 | 0.0 | yes |
| recall | 2026-12 | 202 | 13.9 | 3.1 | 81.6 | 1.4 | 0.0 | yes |

## Hand read

20 rows (3 or 4 per site, seed 5744) read by Claude, from the start of each tagged span, not by the founder.
The tags agreed after fixes for four faults found this way: the passing stance counted as authored, JSON schema
lines counted as filled-in values, words inside a memory opening a new block, and recalled memories counted as
present input. The last heading additions (RETRIEVED MEMORIES, WHERE WE LEFT OFF, THIS SESSION) were checked by
the numbers only, not by a second hand read.

## What the numbers do not show

- Kind text includes phrases the code picks according to state (place descriptions, climate lines). Their words are
  fixed; which one appears depends on history. That is counted K.
- Most of recall's history share rests on the heading rule: the stored memories have no second record to match.
- Present input includes other nodes' outputs from the same cycle, which were themselves shaped by history.
- Literals are the union of all committed versions, so rows older than the repository are matched against later code.
- Rows were not checked for test leaks. The idle thought is not stored whole and is not covered.
