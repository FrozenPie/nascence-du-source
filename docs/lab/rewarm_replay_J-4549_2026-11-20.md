# Re-warm early estimate: replay of the J-4420 would-warm rule over the historic served log (J-4549)

Date: 2026-11-20. Plan: `docs/staged/memory_review_adoption.md` section 6.1. Read-only replay; nothing applied.
**This informs but does not replace the 7-day live shadow read (J-4457, due about 2026-11-26).**

## Part 1. Stated before looking at any replay number

### What is replayed
The rule in `core/rewarm_shadow.py` (J-4420): when a walled row (cold, or with a chapter id) is served and is
labelled used in the next output, it would be warm for 7 days (`WARM_DAYS = 7.0`), then return to cold unless
used again. A second use inside the window restarts the 7 days from that use.

Data, all reused from the cold-trail ablation J-4414 (F-5303, branch `worktree-agent-af8e8855bdeb29e88`,
`scripts/analyze_J4414_cold_trail_ablation.py::build_units`): `data/recall_served_log.jsonl` joined to
`data/training/voice.jsonl` finals and `memory_fragments` (sqlite `mode=ro`), one unit per served fragment per voice
cycle, with the two F-4273 labels:
- `u4`: fragment and reply share a word 4-gram;
- `ue`: max sentence cosine at or above 0.7038 (the frozen live threshold, `core/rewarm_shadow.py:52`).
Each label is replayed separately; `either` (the live rule's trigger) is reported as a third line.
Founder-recall units are excluded, as in J-4414.

### Cuts
- **Main cut:** walled rows that were at least 7 days old when served. Walled status is read today, not at serving
  time, so a younger row may have been warm when served (J-4414 caveat).
- **Beside it:** the unrestricted cut (every row walled today).

### Measures
1. Per UTC day: would-warm events (a served and used walled unit), cold-to-warm transitions, distinct rows so far.
2. Warm-set size at the end of each day (rows whose window is still open), its peak, and its level in the last
   7 days against the 7 days before.
3. Re-use: for each would-warm event at time t, was the same row served and used again (same label) in
   (t, t + 7 d]? Reported for events with a full 7-day follow-up inside the log (main), and for all events
   (censored, lower bound).
4. Matched not-warmed baseline: walled rows of the same cut served **in the same cycle** but not labelled used
   (so the rule would not warm them); same question, same follow-up window. Difference by cycle-clustered
   bootstrap (2,000 draws, seed 4549), with Wilson intervals on each rate. A second baseline line splits by whether
   the row had been served before (F-5303: repeatedly served rows are used about twice as often).
5. Sanity check against `data/rewarm_shadow.jsonl` voice rows for the overlapping hours: do the replay's would-warm
   fragment ids match the live ones.

### What would argue against promoting the rule (fixed now)
- **Warm set, size:** the main-cut warm set exceeding **2,000 rows** on any day (about 2 percent of the roughly
  100,000 non-cold rows), on any label. The log covers voice cycles only; the live shadow also sees idle thoughts,
  so the same test is also applied to the replay level multiplied by the live idle-to-voice would-warm ratio.
- **Warm set, shape:** after the first 7 days (the fill period), the mean warm set of the last 7 days being more
  than **1.5 times** the mean of the 7 days before it, on either label. That is growth, not a plateau.
- **Re-use, relative:** on **both** labels the warmed-minus-baseline difference in 7-day re-use having a 95 percent
  interval that includes zero or lies below it. Warming would then pick rows no better than its neighbours.
- **Re-use, absolute:** warmed rows re-used inside the window on fewer than **5 percent** of events on both labels.
  That is below the ordinary per-serving use rate (6 to 10 percent, F-4273), so the warm slot would buy nothing.

Supports promotion (as far as a replay can): warm set under 2,000 and flat, and on both labels re-use at least
twice the baseline with an interval clear of zero. Anything between is reported as mixed.

### Known limits, stated in advance
- Rows were never actually warm, so re-use is measured through the trail only. A truly warm row would also be
  eligible for `retrieve()`, so real re-use would be higher and the real warm set would shed fewer rows.
- The served log has voice cycles only (about 460 over 21 days); idle-thought surfacing is not in it.
- The log is about 21 days long, so only about two weeks of events have a complete 7-day follow-up and the warm set
  has at most two windows in which to show a plateau.
- Labels have no ground truth and agree poorly with each other (kappa about 0.26, F-4273).

## Part 2. Results (run 2026-11-20, after Part 1 was committed as e4ee8016)

Script: `scripts/analyze_J4549_rewarm_replay.py`; numbers: `docs/lab/J-4549_data/results.json`.
Units: the 10,561 labelled units J-4414 built (461 voice cycles, 2026-10-30 to 2026-11-20 UTC, 20.4 days), loaded
from that run's cache, not re-embedded. Threshold 0.7038. No row is listed twice in one cycle.

### Sizes
| Cut | Walled units / distinct rows | Label | Would-warm events | Distinct rows warmed | Events per day (last 7) | Warm set peak | Mean last 7 d / 7 d before | Ratio |
|---|---|---|---|---|---|---|---|---|
| Main (row 7 d or older) | 865 / 498 | embedding | 22 | 22 | 1.0 (1.3) | 10 | 6.9 / 5.3 | 1.30 |
| Main | | 4-gram | 28 | 21 | 1.3 (1.9) | 8 | 7.0 / 5.7 | 1.23 |
| Main | | either | 48 | 41 | 2.2 (3.1) | 17 | 13.9 / 10.3 | 1.35 |
| Unrestricted | 2,825 / 1,612 | embedding | 124 | 114 | 5.6 (9.0) | 63 | 41.3 / 23.4 | 1.76 |
| Unrestricted | | 4-gram | 195 | 166 | 8.9 (14.6) | 88 | 61.7 / 43.3 | 1.43 |
| Unrestricted | | either | 286 | 243 | 13.0 (20.3) | 127 | 92.6 / 62.9 | 1.47 |

The warm set is tens of rows, never hundreds in the main cut. It was still rising when the log ended (its peak is
the last day in five of six lines), so a plateau is not shown. The rise follows more walled rows being served and
used in the last week, not rows piling up: the set sheds rows after 7 days as designed (main cut, embedding: 8 on
11-05, 5 on 11-07, 3 on 11-15, 10 on 11-20). The per-day table for both cuts is in `results.json` (`days`).

### Re-use inside the 7-day window, against same-cycle walled rows that were not used
Events with a complete 7-day follow-up (the stated main measure):

| Cut | Label | Warmed, used again | Not-warmed baseline | Difference (95% interval) | Ratio (interval) |
|---|---|---|---|---|---|
| Main | embedding | 0 of 12 (0%; 0 to 24) | 0 of 30 (0%; 0 to 11) | 0.0 (0.0 to 0.0) | none |
| Main | 4-gram | 1 of 15 (6.7%; 1.2 to 29.8) | 0 of 46 (0%; 0 to 7.7) | +6.7 points (0.0 to +21.4) | none |
| Unrestricted | embedding | 3 of 54 (5.6%; 1.9 to 15.1) | 5 of 249 (2.0%; 0.9 to 4.6) | +3.6 (-1.7 to +10.9) | 2.8 (0 to 11.6) |
| Unrestricted | 4-gram | 11 of 89 (12.4%; 7.0 to 20.8) | 21 of 336 (6.3%; 4.1 to 9.4) | +6.1 (-1.3 to +15.4) | 2.0 (0.8 to 4.5) |

All events, follow-up cut short by the end of the log (lower bound on both arms):

| Cut | Label | Warmed, used again | Baseline | Difference (95% interval) | Ratio (interval) |
|---|---|---|---|---|---|
| Main | embedding | 0 of 22 (0%; 0 to 14.9) | 0 of 63 (0%; 0 to 5.8) | 0.0 | none |
| Main | 4-gram | 7 of 28 (25.0%; 12.7 to 43.4) | 1 of 78 (1.3%; 0.2 to 6.9) | +23.7 (+9.4 to +39.4) | 19.5 (4.8 to 32.7) |
| Unrestricted | embedding | 10 of 124 (8.1%; 4.4 to 14.2) | 16 of 576 (2.8%; 1.7 to 4.5) | +5.3 (+0.7 to +10.3) | 2.9 (1.2 to 6.2) |
| Unrestricted | 4-gram | 29 of 195 (14.9%; 10.6 to 20.5) | 38 of 708 (5.4%; 3.9 to 7.3) | +9.5 (+4.0 to +16.9) | 2.8 (1.6 to 4.6) |

Other lines (unrestricted, full follow-up): warmed rows are served again more often (embedding 63% against 40%,
4-gram 51% against 42%), and when served again are used more often (4-gram 11 of 45 against 68 of 631 for all
not-used walled rows). The prior-serving split does not remove the gap (4-gram: never served before 4 of 55 against
23 of 872; served before 7 of 34 against 45 of 638), but every warmed cell is small.

### Against the thresholds stated in Part 1 (main cut)
- **Size (over 2,000 rows): not met.** Peak 10 (embedding), 8 (4-gram), 17 (either). Multiplied by 1.83 for the idle
  path (the live shadow logged 10 idle would-warms beside 12 voice ones): 18, 15, 31. The unrestricted cut peaks at
  127, about 230 scaled.
- **Shape (last 7 days over 1.5 times the 7 before): not met** in the main cut (1.30, 1.23). The unrestricted
  embedding line is 1.76, which would meet it; that cut is the contaminated one.
- **Relative re-use (interval includes zero on both labels): MET.** Embedding 0 of 12 against 0 of 30; the 4-gram
  interval starts at 0.0. The same holds for the unrestricted cut with full follow-up. With 12 and 15 events this
  is a test that could not have passed; it shows absence of evidence, not that warming picks badly.
- **Absolute re-use (under 5 percent on both labels): not met**, by one event (embedding 0%, 4-gram 6.7%).

So by the rule fixed in advance the replay **does not support promotion**: one of four argue-against conditions is
met. The plain reading is narrower. The warm set is small and sheds rows, so size is not the risk. Whether a warmed
row is used again more than its neighbours is unproven on old rows; it points the right way (two to three times
the baseline) only in the larger cuts, which are contaminated or cut short.

### Agreement with the live shadow (`data/rewarm_shadow.jsonl`)
The shadow had 284 rows over 10.8 hours (2026-11-19 23:33 to 2026-11-20 10:20 UTC); 9.3 hours overlap the served
log, not days. In that span 9 of 10 live voice would-warms are in the replay with the same label. The replay has
26 would-warms and 103 walled units over 10 voice cycles; the live shadow scored 48 walled rows in 6 voice passes
(12 used overall on the voice path, of 57). Per cycle the two are close (10.3 against 8.0 walled rows; used share
25% against 21%); the replay sees 4 cycles the shadow did not score. Idle path, live only: 10 used of 621 (1.6%).

### Compared with J-4414 (F-5303)
Consistent. J-4414 found old walled rows used at 0.4 to 0.7 of the warm rate per slot and repeatedly served walled
rows used about twice as often. Here a used walled row is two to three times as likely to be used again within 7
days as an unused one in the same cycle, where there are enough events to tell.

### Not verified
- Walled status at serving time (read today); why 4 of 10 overlap cycles have no live scoring pass.
- Any effect of real warmth: a warm row would re-enter `retrieve()`, which no replay can show.
- A plateau: the log gives two 7-day windows after fill, and volume rose in the second.
- The idle path over history (no served log for it); the 1.83 scaling rests on 22 live would-warms.
- Units come from J-4414's cache; one served-log row written since is not included.

**This informs but does not replace the 7-day live shadow read (J-4457).** That read sees rows walled at serving
time and both paths. It should carry the re-use question, and needs on the order of 100 old-row events before the
relative test can pass or fail in earnest.
