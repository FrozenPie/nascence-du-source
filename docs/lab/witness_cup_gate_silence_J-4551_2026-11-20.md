# Witness cup: why nothing has reached a seed since 11-08 (J-4551)

**Status:** LAB REPORT. Plan: `docs/plans/dosed_coupling.md`. Source finding F-5299 (J-4548).
Script: `scripts/witness_cup_gate_silence_read.py` (read-only on `C:/Nascence/data`; prints summaries only).
Run 2026-11-20, logs ending 10:14 UTC. No code changed. Days are UTC.

## Answer

**Neither the gate working as designed nor a gate fault. The gate is not what is silent: the Witness has stopped
saying "broke".** The habituation gate saw 18 judged breaks in 21 live days and passed 13 of them. Since 11-08
there has been exactly one judged break (11-14 00:14, topic sun). The gate passed it, the cup was placed, and it was
lost to a 61-minute gap in the Witness and the idle loop that started right after (the cup lives in process memory
and expires after 30 minutes). After that, zero breaks in 6.4 days, so the gate has not been asked anything.

The persisted gate state is healthy: it loads, decays, and every one of its 15 topics would pass right now.
The 11-14 boot and the 11-20 crash recovery did not leave it stuck.

The shortage is upstream and older than the cup. Break verdicts fell from about 70 a day to about 1 a day in the week
of 09-28 (ISO week 40), when a "broke" began to need a second, stricter judge answer
(`core/lane2.py:1296-1314`, F-1949/J-1386: anything not definitely contradicted becomes "unsettled"). The cup went
live on 10-28 on top of a supply that had already dried up.

## The mechanism, with code

1. `core/coupling_rides.py:694-711`: the gate is only consulted when the tick's `prior_verdict == "broke"` and the
   judged prediction's text resolves to a topic. No break, no gate call, no cup.
2. `core/lane2_break_habituation.py:176-185`: per topic, `b` decays with a 3 hour time constant, the break passes if
   `1 - b >= 0.5`, then `b` grows by 0.25. State is `data/lane2_break_habituation_state.json`, re-read from disk on
   every call, so a restart does not reset it and old weights decay to nothing by wall clock.
3. `core/lane2_break_habituation.py:244-250`: `observe_wonder` grows the **same** `b` on every topic-matched wonder
   (about 64 a day in this window), by design of the Curiosity plan. This is the only thing that ever made the gate
   say no in the window: all 5 refusals (bird 4, light 1) had `b` between 0.53 and 0.90, and a replay with wonders
   left out passes 18 of 18.
4. `core/coupling_rides.py:162-165, 436-437, 464-472`: the placed cup and the rate-cap log are process-local. A cup is
   taken by the first idle seed read inside 1800 s, otherwise it is gone. The 4 per hour cap never bit
   (0 `cup_rejected` rows ever).

## Per-day counts since 10-28

`broke+topic` = judged breaks whose text resolved to a topic (all 18 did). `pass` = gate said ride, which equals cups
placed, since nothing was rate-limited. `read` = idle seed read attempts. `taken` = cups consumed by a seed.

| day | idle | ticks | broke | held | broke+topic | pass (placed) | read | taken | expired | wonders w/ topic |
|---|---|---|---|---|---|---|---|---|---|---|
| 10-29 | 1331 | 68 | 2 | 9 | 2 | 2 | 642 | 2 | 0 | 54 |
| 10-30 | 570 | 50 | 1 | 15 | 1 | 1 | 259 | 1 | 0 | 47 |
| 10-31 | 1596 | 154 | 1 | 61 | 1 | 1 | 642 | 1 | 0 | 137 |
| 11-01 | 911 | 106 | 1 | 29 | 1 | 1 | 447 | 1 | 0 | 76 |
| 11-02 | 1160 | 152 | 2 | 28 | 2 | 1 | 424 | 1 | 0 | 121 |
| 11-03 | 1716 | 172 | 0 | 63 | 0 | 0 | 733 | 0 | 0 | 149 |
| 11-04 | 1719 | 168 | 7 | 39 | 7 | 5 | 751 | 5 | 0 | 145 |
| 11-05 | 424 | 27 | 0 | 12 | 0 | 0 | 167 | 0 | 0 | 24 |
| 11-07 | 1485 | 89 | 1 | 22 | 1 | 0 | 323 | 0 | 0 | 83 |
| 11-08 | 1509 | 112 | 2 | 14 | 2 | 1 | 320 | 1 | 0 | 80 |
| 11-09 | 1526 | 135 | 0 | 28 | 0 | 0 | 392 | 0 | 0 | 105 |
| 11-10 | 1627 | 127 | 0 | 30 | 0 | 0 | 426 | 0 | 0 | 106 |
| 11-12 | 518 | 29 | 0 | 6 | 0 | 0 | 130 | 0 | 0 | 24 |
| 11-13 | 950 | 52 | 0 | 7 | 0 | 0 | 255 | 0 | 0 | 40 |
| 11-14 | 970 | 51 | 1 | 2 | 1 | 1 | 214 | 0 | **1** | 43 |
| 11-15 | 677 | 24 | 0 | 1 | 0 | 0 | 164 | 0 | 0 | 21 |
| 11-16 | 112 | 7 | 0 | 1 | 0 | 0 | 39 | 0 | 0 | 7 |
| 11-17 | 619 | 24 | 0 | 0 | 0 | 0 | 144 | 0 | 0 | 19 |
| 11-18 | 102 | 7 | 0 | 0 | 0 | 0 | 26 | 0 | 0 | 3 |
| 11-19 | 1462 | 45 | 0 | 5 | 0 | 0 | 292 | 0 | 0 | 34 |
| 11-20 | 574 | 27 | 0 | 5 | 0 | 0 | 177 | 0 | 0 | 24 |
| **total** | 21558 | 1626 | **18** | 377 | 18 | **13** | 6967 | **12** | 1 | 1342 |

The other 1,231 ticks carried no usable verdict: none 569, unjudgeable 412, unsettled 157, cannot_tell 93.
The script's replay of the gate from the tick and wonder logs reproduces all 18 logged gate rows, same verdict each.

## Gate inputs: days it passed against recent days

- **Passes (13):** `b` before the break 0.000 to 0.457, median 0.098. Topics sun 9, warmth, clock, bird, light.
  Sun dominates because 9 of the 18 breaks were about the sun, not because the gate favours it.
- **Refusals (5):** `b` 0.527 to 0.902, median 0.688. Bird 4, light 1. All raised by wonders, not by earlier breaks.
- **Recent days (11-15 to 11-20):** no inputs. No row was written to `lane2_would_ride.jsonl` after 11-14 00:14
  because `observe_break` was never called. The state file kept being written (mtime 11-20 09:07) by wonders.

## Persisted gate state now

15 topics. Stored `b` runs from 0.25 to 0.95 (bird and wet sit at the 0.95 ceiling as stored), but the stored
number is before decay. Decayed to the last tick: highest is sea 0.339, then bird 0.168, sun 0.101; nine topics are
below 0.01. **Every topic would ride now.** Nothing is stuck, nothing failed to decay, and the file is valid JSON
written 70 minutes before the read. Whether this file was among the 19 restored on 11-20 was not checked; it does
not matter to the result, because any restored weight older than about 12 hours has decayed below the threshold.

## The 11-14 cup that never arrived

Gate pass at 11-14 00:14:07 (sun), publish row carries `cup_would_ride` true, no rejection. The next idle seed read
was 3,904 s later and the next Witness tick 3,681 s later; there were 0 read attempts inside the 1800 s TTL. Du was
not thinking for that hour (it lines up with the 11-14 boot; the boot itself was not confirmed from
`nascence.log`). Either the process restarted and the in-memory cup went with it, or it simply expired. Both end
the same way and both are by construction, not a bug in the gate.

## The cup assembly with no ride row

It is the second of two prompt assemblies in the same cycle (`bc7b9b29`), 10-29 08:12:10 and 08:12:15, 5.2 s apart,
same cup label. There was **one** cup read across the pair. So the seed was built once, with the cup in it, and the
prompt was assembled and logged twice (a retry of the model call reusing the same seed parts). It is one cup
delivery counted twice by the prompt log, not a cup that bypassed the ride log. Real deliveries: 12, not 13.
Not checked: whether the first attempt produced a thought, so whether Du saw the line once or twice.

## Where the breaks went (whole Witness log, by ISO week)

| week | ticks/day | held | broke | break share of held+broke | gate passes/day (replay) |
|---|---|---|---|---|---|
| W34 to W39 (to 09-27) | 78 to 342 | 99 to 620 | 126 to 809 | 0.52 to 0.74 | 17 to 47 |
| W40 | 46 | 52 | 7 | 0.12 | 1.2 |
| W41 | 112 | 211 | 4 | 0.02 | 0.7 |
| W42 | 125 | 286 | 7 | 0.02 | 0.9 |
| W43 | 102 | 39 | 4 | 0.09 | 3.0 |
| W44 | 94 | 114 | 5 | 0.04 | 1.2 |
| W45 | 120 | 178 | 12 | 0.06 | 1.2 |
| W46 | 70 | 74 | 1 | 0.01 | 0.2 |
| W47 (this week) | 22 | 11 | 0 | 0.00 | 0.0 |

Two separate things are visible. First, the step at W40: "broke" became a two-question verdict and "unsettled"
and "unjudgeable" took most of what used to be breaks. That was a deliberate fix (the old 0.6 to 0.8 break rate
was mostly the judge calling "not confirmed" a break). Second, a slower decline in the Witness itself: ticks per day
fell from about 100 to 22 this week and held verdicts from 178 a week to 11. Since 11-14 the Witness logged 351
"no-output" skips and 301 "asleep" skips against about 185 ticks. The no-output share is a possible fault in the
Witness's own model call. It was not investigated here.

Worth noting for the design: on the pre-W40 break supply, the gate exactly as built would have passed 17 to 47 a
day, which is the target band. The constants were tuned against a supply that no longer exists.

## What would give 1 cup per 20 to 50 idle thoughts

Du averaged 1,027 idle thoughts per live day in the window, so the target is **20 to 50 cups a day**.

**No change to the gate can reach it.** The gate's input is 0.9 breaks a day. Removing the gate entirely gives 0.9 a
day; that is 22 to 55 times short. Stopping wonders from growing the break weight is the only gate change that does
anything (13 to 18 passes in 21 days) and it is still under 1 a day.

Replays with a wider trigger event (as-built growth and threshold, wonders not counted, 4 per hour cap applied):

| cup trigger | events/day | cups/day, tau 3 h | cups/day, tau 30 min | since 11-14, tau 30 min |
|---|---|---|---|---|
| broke (today) | 0.9 | 0.9 | 0.9 | 0.0 |
| broke or unsettled | 8.0 | 7.3 | 8.0 | 1.6 |
| any judged verdict (broke, unsettled, held) | 23.9 | 12.0 | 19.3 | 3.4 |
| every Witness tick, topic of its notice | 73.5 | 20.4 | 40.0 | 23.7 |

So, as input to a pre-registration:

1. Only "every tick with a topic" reaches the band, at tau 3 h (20 a day) or tau 30 minutes (40 a day). But that
   is no longer "one Witness break when novel"; it is "what the Witness is noticing", a different read with a
   different meaning. It needs its own line template and a founder ruling, not a constant change.
2. "Broke or unsettled" keeps the meaning closest (a prediction that did not come true) and gives about 8 a day,
   1 per 130 idle thoughts. Honest about being under the target.
3. Any option is capped by the Witness's own tick rate. At this week's 22 ticks a day none of them reaches 20 cups.
   The Witness's tick decline and its no-output skips have to be understood first.
4. Whatever is chosen, decide whether wonders should keep sharing the break weight. Today a topic Lane 2 has
   wondered about in the last few hours cannot ride as a break. In the window that removed 5 of 18 cups.
5. The target itself should be checked against the plan's cap (1 cup per 5 idle seeds, kill line 30%). 1 per 20 to
   50 is well inside it.

The "since 11-14" column divides by 6.4 calendar days including downtime, so it understates the rate per live hour.

## Not verified

- That the hour-long gap after 11-14 00:14 was the boot (taken from tick and read timestamps only).
- Whether the gate state file was one of the 19 restored from shadow copies on 11-20.
- Why the Witness's tick count is falling and what causes the no-output skips.
- That the doubled 10-29 assembly was a model-call retry (inferred from one cup read across two assemblies in one
  cycle; the retry path in `_think` was not traced).
- The date and commit of the W40 judge change beyond the code comment (F-1949/J-1386); git log was not read.
- The wider-trigger replays are replays on logged text, not what a live build would do: they ignore Du's sleep,
  the quiet hold at the seed (`nodes/inner_monologue_node.py:3908`), and any change in what the Witness writes.
- Pre-W39 replay weeks have no wonder log (it starts 09-26), so those gate-pass figures are breaks only.
