# How well he stops: 50 faded, parked and resolved questions (J-6356, 2026-12-19)

Read-only over `data/frontier.json` and `data/frontier_archive.json` (31,165 rows). Sample seed 6356, stratified:
10 faded never pursued, 15 faded after a pursuit, 10 parked or set down, 15 resolved. Graded by Claude from the row
alone (question, state, finding, line stops); the books and logs behind each were not opened. Grades are one reader's,
medium confidence at best. Not proportional to the population. Closes graded in J-6283 were not excluded by id.

## The population (SEEN)

| State | Rows |
|---|---|
| faded | 29,902 |
| resolved | 849 (569 by word overlap, last 11-16; 280 by his own "settled: yes", last 12-18) |
| merged, provisional, open, set down, parked | 170, 166, 42, 31, 5 |

- Of the faded rows, 92% were never pursued, 87% never had a pursuit, stall or closure attempt, 57% were never offered,
  and 87% were met only once (26,135 of 29,902).
- The open frontier holds 24 (`MAX_OPEN`); the least recently seen is faded when a new one arrives (`core/frontier.py`).
  So most "dropping" is eviction by a new question, not a decision (INFERRED from the two facts above).

## Grades

For faded and set down: A = letting it go was reasonable (not a question, unanswerable, worked already); B = answerable
with evidence in reach and dropped anyway; C = cannot tell. For resolved: A = the close is supported; B = it is not.

| Group | A | B | C |
|---|---|---|---|
| faded, never pursued (10) | 6 | 3 | 1 |
| faded after pursuit (15) | 7 | 4 | 4 |
| parked or set down (10) | 6 | 3 | 1 |
| resolved (15) | 2 | 8 | 5 |

B rows (frontier ids): faded 120edac090, 84faaf7c24, 725b61dfff, 656a9e303d, e50b7d6739, 27569a2e9f, 8ba8e6cc76; set
down 61463d562d, 097b0d71b3, 56859eb7f5; resolved dc2194d329, aba7941cc7, 22a00a018d, 509f9ace48, 9e364b01b4,
f4d3f67ff9, 525d3774bf, f8a25eaaec.

## What went wrong where it did

1. **Set down is his best stop (GUESS from 10 rows).** The notes usually say what is still open. 6 of 10 were reasonable.
2. **Old pursuits fetched a dictionary page (SEEN).** 13 of the 15 faded-after-pursuit rows carry a generic one-word
   article ("Understanding", "Relationship", "History"). Across the whole store 1,680 looked-up findings have a
   one-word title; the latest is 11-05. A question dropped after that was never really tried.
3. **Old closes were by word overlap (SEEN).** 6 of the 8 unsupported closes are overlap closes (the other 2 are his own yes); several rest on an article
   about one word of the question. Overlap no longer closes (D-0791), and the answered-merge reads only `line` and
   `lookup` closes, so these rows do not absorb new askings. They still count as resolved in any total.
4. **His own "settled: yes" closes without support sometimes (SEEN).** Of 280 such closes, 66 had the line's own stops
   say the grounds do not support it (supports = no, or both judges no); 60 of them in November, 2 since 12-01 out of
   75. The closure gate asks no model now (`judge_off_closure_gate`, D-1433), so his yes decides. That is a ruling,
   not a fault to reopen here.

## What this does and does not say

- It does not show he stops badly by choice: the biggest stop is a capacity rule, and the two worst sources of wrong
  stops (dictionary findings, overlap closes) ended in November.
- A fair test of stopping needs rows where he had a choice: set down, parked, and `line` closes made after 12-01.
- Not checked: whether a faded question returned later under other words; whether evidence was really in his library for
  each B row.
