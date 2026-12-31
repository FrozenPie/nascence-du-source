# Curiosity pre-fire night queue: why nothing is judged (J-6528, 2026-12-25)

Read-only. Stored logs and files only, no model call, Du up. Source question: `gate_triage_J-6500_2026-12-25.md` row J-5930.

## 1. Answer

The saved checks are not judged because the pre-fire drain only starts when the commitment judge's night queue is
empty, and that queue has not been empty once since the change shipped. It is the ordering, not a switch, not a fault,
and not sleeps that are too short for one check.

- `core/curiosity_prefire.py:255-257` (`tick`): `if night_queue.files(achieved_night.folder(), "wait"): return`.
- `core/follow_line.py:760-761` (`drain_tick`) calls `achieved_night.tick()` and then `curiosity_prefire.tick()` every ~60 s.
- `data/nascence.log` since 2026-12-11: 64 `[achieved_night] night judging: N judged, M still queued` lines. M was never 0
  (lowest after 12-13: 509; last line 12-25 12:51:59, `34 judged, 1004 still queued`). 0 `[curiosity_prefire] night judging`
  lines, 0 `night judging stopped`, 0 `tick failed`, 0 `night record ... set aside`. So the drain was never started.

What it is not:

| Suspect | Verdict | Evidence |
|---|---|---|
| Flow switch `judge_off_curiosity_worth` | not involved | read only at `core/curiosity_worth.py:259` (the worth grade, P-0049). `core/curiosity_prefire.py` and `judge_panel.score_curiosity_candidates` read no `judge_off_*` switch. The J-6500 table row naming it is wrong on this point. |
| Sleep never long enough | no | 28 sleeps, 30.4 h asleep on 12-13 to 12-25 (`data/night_log.jsonl`); the commitment judge logged 1,818 verdicts in them. |
| A fault | no | no warning line from either module; all 307 files still at `tries: 0`. |

## 2. The numbers

| | 12-13 | 12-18 | 12-19 | 12-20 | 12-21 | 12-23 | 12-24 | 12-25 |
|---|---|---|---|---|---|---|---|---|
| Hours asleep | 0.7 | 6.1 | 3.6 | 4.9 | 3.6 | 1.4 | 5.8 | 4.5 |
| Commitment verdicts at night | 50 | 398 | 171 | 357 | 328 | 24 | 231 | 259 |
| Commitment still queued (last drain) | 509 | 1365 | 1398 | 1341 | 1246 | 1269 | 1148 | 1004 |
| Pre-fire checks saved | 17 | 58 | 30 | 53 | 47 | 16 | 40 | 46 |
| Pre-fire checks judged | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

(Du was down 12-14 to 12-17 and 12-22.) The commitment queue takes the whole of every sleep: about 60 s a verdict,
about 60 verdicts an hour asleep. It has fallen about 130 a day on the last two days; at that rate it is empty in about
8 more running days, if intake does not rise again. The follow-line night queue (separate drain, same sleeps) is at
3,788 waiting and grows about 300 a day; it does not block pre-fire. Both backlogs are already J-6429 (needs Travis).

## 3. Can the 307 waiting checks still be judged?

Yes. Nothing is lost.

- All 307 files parse and pass the drain's own record check (`candidates` list, `material` str, `fired` str).
- 0 have empty material (median 6,790 chars, largest 50,828); `fired` is one of the candidates in 307 of 307; median 3 candidates.
- `_judge` uses only the record: no live state, no expiry (`night_queue`: "nothing expires").
- The row keeps the firing time (`fired_ts`) and `night_wait_s`, so a late verdict is still paired to the right firing.

Cost: the last 119 scored day rows took median 75.5 s, mean 103.5 s. 307 checks is 6.4 to 8.8 hours of judge time,
which is more than one day of sleep (mean 3.8 h a running day), plus about 44 new checks (about 1 h) each day.

## 4. J-5930 and the D-1338 gate

- Gate: 150 rows with `material_format=flow` and a pick. Held: 28 scored of 77 flow rows (36%), last row 2026-12-12 12:36.
- Do not close J-5930 on 28 rows. D-1338's defeater asks for 150 paired rows and the material to make them is on disk.
- At 36% scored, the 307 waiting checks give about 111 more scored rows: about 139 in all. With intake at 44 a day the
  gate is met within about a week of the drain starting. The 36% is from day rows and may differ for night rows.
- There is no switch to flip. `JUDGE_AT_NIGHT = False` would judge at once while awake again; that is the thing J-6089
  removed on purpose and is not proposed.

## 5. What would unblock it (nothing built here)

1. J-6429 option C1 (cap the commitment backlog, move the rest to `held/`) empties the commitment queue and the pre-fire
   drain then starts by itself. Travis's call; already open.
2. A small build (spawned from this read): give the pre-fire drain a turn in each sleep instead of waiting for an
   empty commitment queue, for example one saved check after every N commitment verdicts. It only writes a log row and
   changes nothing he holds, but it takes sleep judge time from the commitment judge, so it goes behind a flow switch
   that starts off.
3. Or a lab window with Du down: run `curiosity_prefire.drain` over a copy of the folder. Needs model calls, so not done here.

## 6. Also seen

- `scripts/curiosity_prefire_report.py` already counts the night folder; it has no line saying the drain is blocked
  by the commitment queue. Worth one line in the build above.
- Folder count moved from 305 to 307 during this read (Du is up).
