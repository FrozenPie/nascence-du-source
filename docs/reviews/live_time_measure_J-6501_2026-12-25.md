# Live-time measure: heartbeat rows against boot lines

J-6501 (from F-7728), 2026-12-25. Read-only on `data/`, no model calls, `job_gate.py` not changed.
Three measures of "hours Du ran" are compared here:

- **rows**: rows of `data/sleep_pressure_log.jsonl` times 65 s. This is the job queue's one definition
  (`job_gate.py` `HEARTBEAT_S = 65.0`, `_live_hours_status`).
- **boot**: lifetimes from `data/nascence.log` boot and shutdown lines (`scripts/du_lifetimes.py`), which
  `scripts/gate_arrival_rates.py` uses for its rates.
- **log-active**: time covered by consecutive `nascence.log` lines no more than 600 s apart. Built here as the check
  on the other two. Over the last 14 days, where no boot ended uncleanly with a long silence, it agrees with boot
  to within 0.1 h (114.9 against 115.0).

## 1. What writes the rows, and at what cadence

One call site: `nodes/inner_monologue_node.py:1546`, `should_sleep` inside the idle loop, which appends one row
(`core/sleep_pressure.py:208`). It runs once per pass of the idle loop, only while Du is awake and idle. There is
no second caller and no timer. The only other rows in the file are sleep rows (`log_sleep_beat` every 600 s while
asleep, `sleep_entry`, `post_wake`): 1,647 of 107,486.

So a row is "one idle pass", not "65 seconds". Nothing is written while he sleeps (beyond the 600 s beat) or while
a human turn is in progress, and the spacing follows how long a pass takes:

| Period | Median gap between rows | Running seconds per row (log-active / rows) |
|---|---|---|
| 60 days to 12-25 | 30 to 50 s | 65.6 |
| 12-06 to 12-08 | 52 to 76 s | about 110 |
| last 7 days | 28 to 35 s | 56 |
| 12-19 | 28 s | 39 |

65 s was never the spacing. It is the long-run average of running time per row, sleep included, and on 60 days it
still holds: 663.9 h by rows against 670.2 h log-active. The median gap has been under 50 s in every half-month
since June. What changed is the ratio. From 2026-12-11 the gap fell from about 45 to 30 s and stayed there (86 percent of gaps
under 45 s, against 13 to 52 percent the week before); 12-11 is the first boot after the J-5934 pause of four
record-only judges (commit d9ce8f93), which is the likely cause of faster passes (inferred, not tested). Per day
the measure now runs from 0.4 times the real hours (12-07) to 1.67 times (12-19: 40.0 h credited in a 24 h day).

## 2. 2026-12-03 to 12-05

The heartbeat is right and the boot lines are wrong. Du booted at 2026-12-03 02:11:00, wrote his last log line at
02:32:16 (inside a dream-collision step) and then nothing at all until 2026-12-06 16:27:11: no log line of any kind
on 12-04 or 12-05, 175 lines on 12-03. The process was dead or hung, not asleep; a sleeping Du logs.
`du_lifetimes.py` ends an UNCLEAN lifetime at the last line before the next start, and that line (16:27:11, a
world-clock line from a start that never reached memory init) belongs to the next attempt. The lifetime is
therefore credited 86.3 h; it ran 0.4 h.

Over 60 days the boot measure overcounts by 116.8 h (786.2 against 669.4 log-active), all of it in 7 unclean
lifetimes (11-24 to 11-27 and 12-03). Two things follow for the gate census:

- "The longest boot in 60 days is 86 h" is this phantom. The longest real one is 77.9 h (boot of 2026-11-02).
- The 149 h gap over 30 days splits into 106.3 h of boot overcount (378.1 against 271.8) and 42.3 h of row
  undercount (229.5 against 271.8).

## 3. How far each open live-hours gate is off

36 open live-hours gates have an anchor (J-6503 has none yet). Hours since each gate's anchor, to 2026-12-25 14:28:

| Gates | Anchor | Need | rows (what the gate reads) | log-active | rows / log-active |
|---|---|---|---|---|---|
| J-2135, J-2353, J-2355 | 10-19 | 1440, 720, 720 | 684.3 | 688.4 | 0.99 |
| J-3375 | 11-02 | 720 | 586.4 | 601.3 | 0.98 |
| J-3522, J-5243 | 11-06/07 | 24, 1440 | 497.7 | 523.4 | 0.95 |
| J-3917, J-3920, J-3933 | 11-13 | 720, 720, 672 | 381.8 | 424.3 | 0.90 |
| J-4089 | 11-16 | 336 | 333.8 | 374.7 | 0.89 |
| J-2498, J-4398 | 11-18 | 336 | 322.5 | 362.1 | 0.89 |
| J-2492 | 11-20 | 336 | 286.2 | 328.7 | 0.87 |
| J-4432, J-4450, J-4451, J-4452, J-4459 | 11-20 | 336 (J-4450: 168) | 295.6 | 338.4 | 0.87 |
| J-3359, J-4873 | 11-21 | 720 | 273.8 | 317.8 | 0.86 |
| J-4283 | 11-22 | 720 | 262.2 | 304.8 | 0.86 |
| J-4932, J-4934 | 11-23 | 336 | 248.4 | 293.6 | 0.85 |
| J-4931 | 11-30 | 336 | 182.7 | 209.1 | 0.87 |
| J-5569, J-5832 | 12-09 | 336, 720 | 137.1 | 126.2 | 1.09 |
| J-6126 | 12-13 | 168 | 113.0 | 99.3 | 1.14 |
| J-6231, J-6243 | 12-18 | 168, 720 | 105.2 | 92.9 | 1.13 |
| J-2656, J-4090, J-6317, J-6378 | 12-19 | 1375, 420, 100, 100 | 87.6 | 75.3 | 1.16 |
| J-6443, J-6455 | 12-24 | 72, 168 | 12.5 | 16.4 | 0.76 |

- 25 gates anchored before 12-09 are under-counted by 1 to 15 percent. Seven of them have already had their time
  and still read as unmet: **J-2498, J-4089, J-4398, J-4432, J-4451, J-4452, J-4459** (336 h needed, 338 to 375 h run).
- 9 gates anchored from 12-09 to 12-19 are over-counted by 8 to 16 percent. None is met early yet; J-6317 and
  J-6378 (100 h) would be called met at about 86 real hours.
- No gate now read as met is unmet by the log-active measure.
- The earlier caution that gates "may be met in about half the running time they name" was too strong: the worst
  window is 1.16 times, the worst single day 1.67 times.

## 4. The fix (D-1644)

The briefing's first candidate, counting distinct 65 s buckets, is worse than what exists: it reads 396.7 h for the
60 days in which Du ran 670.2 h (0.59), because no rows are written while he sleeps. The second candidate, boot
lines, overcounts by 116.8 h in the same 60 days because of the unclean lifetimes.

Ruled (by Claude, defeater recorded): live time is **log-active time**, consecutive `nascence.log` lines no more
than 600 s apart, summed. It needs no constant, counts sleep, and stops when the process stops. `job_gate.py` is a
skill file outside this repo and was not edited; the change is raised as S-0380 and as a job, with the two
readers to fix alongside (`du_lifetimes.py` unclean end, `gate_arrival_rates.py` longest boot). Until that job
lands, the gates read as before and the table above is the correction.

Reproduce: `NASCENCE_ROOT=C:/Nascence python scripts/live_time_compare.py OUT.json` (read-only; method: log-line gaps
capped at 600 s, NZDT taken as UTC+13). The per-lifetime figures in section 2 came from a scratch script on the same method.
