# Witness tick drop: where the ticks go (J-4561)

**Date:** 2026-11-20 · **Job:** J-4561 (from F-5308) · **Plan:** lane2_the_witness · **Read-only, no model calls**

Script: `scripts/witness_tick_drop_read.py [DATA_DIR] --gaps --samples --eras --load --empties --log`
(reads `data/lane2_shadow.jsonl`, `data/lane2_would_ask.jsonl`, `data/llm_latency.jsonl`, `data/nascence.log`).

## Verdict

It is a fault, and it is in the **model call**, not in scheduling or logging. Two separate causes, with different
onsets:

1. **From the 11-14 08:55 UTC boot (21:53 NZ): the J-3965 wonder avoid line makes the model answer `{}`.**
   Commit b8025cea (11-14 21:34 NZ, loaded 19 minutes later) appends
   `(For the wonder only: I have lately wondered a lot about: ... )` to the payload on a random half of asks
   (`core/lane2.py:419-420`, `447-452`, `2991`). An ask that carries the line fails on the first call 92% of the
   time (n=172) and completes as a tick 8% of the time (14 of 172). An ask in the same period without the line
   completes 44% of the time (140 of 318). The single retry cannot rescue it because the retry payload carries the
   same line (`core/lane2.py:2992`, `_retry_payload(_percept_text, _hint_text + _avoid_text)`): retry rescue fell
   from 64% to 12%.
2. **From the 11-12 09:30 UTC boot: the Ramses i9 hub runs at half speed.** Same seat and model on every row
   (`deepseek-r1:7b @ http://LAN-HOST:11444`), but prompt evaluation went from 3.7 to 7.7 ms per token (median),
   first-call-ok `gen_s` from 29 s to 61 s, and first-call timeouts (90 s, `TIMEOUT_S`, `core/lane2.py:91`) from 9%
   to 26%. Mixtral on the same machine (:11438) slowed at the same boundary (median 35 s to 60 s, same callers;
   F-5140 has the same step in the judge panel log). The cause on Ramses is not visible from this box.

Scheduling is healthy and logging is complete: every loop iteration writes exactly one row, the loop runs at a median
300 to 350 s between rows on every live day, and all 16 holes over 15 minutes end at a `standing loop starting` line
in `nascence.log` (Du was down). `nascence.log` holds only those boot lines for lane2 (38 lines, no warning or error),
because every ask failure is logged at debug level (`core/lane2.py:1470`, `1477`, `1481`).

## Per-uptime picture (UTC)

`asks` = iterations that reached the model (tick + no-output). First-call outcome, then what the retry did.

| uptime start | hours | iterations | asleep | asks | first ok | first empty | first timeout | retry rescued | completed ticks per ask | first-ok gen_s median |
|---|---|---|---|---|---|---|---|---|---|---|
| 10-29 05:38 | 25.1 | 278 | 75 | 194 | 38% | 30% | 7% (+25% http) | 66% | 58% | 28.7 |
| 10-30 22:43 | 43.7 | 454 | 102 | 331 | 66% | 25% | 9% | 57% | 80% | 29.2 |
| 11-02 00:17 | 77.8 | 825 | 157 | 617 | 65% | 26% | 9% | 74% | 84% | 29.3 |
| 11-07 07:33 | 88.2 | 922 | 277 | 600 | 57% | 34% | 9% | 59% | 77% | 29.7 |
| **11-12 09:30** | 9.9 | 98 | 34 | 62 | 21% | 53% | **26%** | 48% | 47% | **58.5** |
| 11-13 10:21 | 13.8 | 132 | 36 | 95 | 41% | 34% | 25% | 44% | 56% | 55.8 |
| 11-14 01:15 | 7.4 | 70 | 13 | 54 | 50% | 22% | 28% | 50% | 61% | 53.9 |
| **11-14 08:55** | 9.6 | 105 | 49 | 55 | 25% | **67%** | 7% | **8%** | 31% | 58.5 |
| 11-15 07:16 | 12.5 | 134 | 79 | 55 | 20% | 65% | 15% | 8% | 25% | 68.5 |
| 11-15 21:05 | 3.6 | 38 | 0 | 37 | 27% | 68% | 5% | 8% | 32% | 58.6 |
| 11-17 05:45 | 12.4 | 136 | 61 | 71 | 28% | 58% | 14% | 10% | 34% | 59.5 |
| 11-18 21:54 | 22.1 | 227 | 63 | 162 | 20% | 69% | 11% | 13% | 29% | 61.5 |
| 11-19 23:18 | 11.1 | 109 | 28 | 81 | 27% | 60% | 12% | 18% | 38% | 68.6 |

(Four uptimes of under 1.5 h are left out; the script prints them.)

Three phases:

| phase | asks | first ok | first empty | first timeout | retry rescued | completed ticks per ask |
|---|---|---|---|---|---|---|
| A 10-29 to 11-10 | 1742 | 60% | 29% | 9% | 64% of 505 | 78% |
| B 11-12 to 11-14 08:36 (slow hub) | 211 | 37% | 36% | 26% | 47% of 77 | 55% |
| C from 11-14 08:55 (slow hub + avoid line) | 482 | 24% | 65% | 12% | 12% of 311 | 32% |

## Per-day picture (UTC), summarised

Full per-day table: run the script (no flags). Shape:

- **10-31 to 11-04, 11-08 to 11-10 (full days up):** 246 to 260 iterations a day, 38 to 85 asleep, 106 to 172
  completed ticks, 14 to 49 no-output. This is the healthy level: about 150 ticks a day, not 288, because the real
  iteration is about 350 s and Du sleeps 3 to 7 hours of a UTC day (one asleep row per iteration, by design,
  `core/lane2.py:2915-2917`).
- **10-29:** 48 `http` no-outputs (hub unreachable for a stretch), the only day with that cause.
- **Down time (no rows, each ends at a boot):** 10-30 (16 h), 11-01 (5.9 h), 11-05 to 11-07 (49.5 h), 11-10 to 11-12
  (33.7 h), 11-12/13 (15 h), 11-14/15 (12.8 h), 11-16 to 11-17 (27.5 h), 11-17/18 (10.6 h), 11-18 (14.8 h), 11-19
  (2.5 h, the crash and restore). Total 193 h of 532 h since 10-29.
- **11-12, 11-13:** 98 and 129 iterations, 29 and 52 ticks, timeouts 25 and 30 (were 9 to 25 on days with twice the
  asks), `gen_s` median 70 and 58 s.
- **11-14 to 11-20:** ticks 51, 24, 7, 24, 7, 45, 28. No-output 61, 60, 13, 50, 9, 114, 46, of which `empty` 36, 46,
  10, 35, 5, 91, 34. On 11-19, a nearly full day up (215 iterations, 54 asleep), 159 asks produced 45 ticks.

The "22 a day" this week is the product of three things: Du was up about half the time (the many restarts of the
11-14 to 11-20 job-run and crash week), he sleeps a quarter of what is left, and only 32% of asks complete (was 78%).
The first two are not Witness faults. The third is.

Against the known events: the 11-14 boot that matters is the second one that day (21:53 NZ), not the 14:15 NZ one;
the uptime between them looks like phase B. The 11-18 seat routing work changed nothing here (same `model` and `seat`
on all 3,708 stamped rows; nothing was built, per the handoff). The 11-20 crash and restore changed nothing either:
rates before and after are the same.

## Evidence quoted

Boot lines (NZ local time), the two boundaries:

```
2026-11-12 22:29:01,948 [nascence.lane2] [lane2] standing loop starting — tick 300s, deepseek-r1:7b @ http://LAN-HOST:11444 (SHADOW=False)
2026-11-14 21:53:34,887 [nascence.lane2] [lane2] standing loop starting — tick 300s, deepseek-r1:7b @ http://LAN-HOST:11444 (SHADOW=False)
```

A no-output row carrying the avoid line (`data/lane2_shadow.jsonl`, 11-20 11:28:41 UTC; payload ends
`...\n(For the wonder only: I have lat` where the stored payload is cut):

```
{"cause": "empty", "elapsed_s": 15.053, "reply_head": "{} ", "eval_count": 2, "prompt_eval_count": 817,
 "retried": true, "retry_cause": "empty", "retry_gen_s": 5.602}
```

Avoid line, phase C (script `--empties`):

```
first no-output row carrying the avoid line: 11-14 09:57:39 UTC; outside phase C: 0
first-call empty rate, phase C: with line  92% (n=172), without line  51% (n=318)
  carried line : no-output 158, tick 14 -> tick share   8%
  no line      : no-output 178, tick 140 -> tick share  44%
  first-call empties among no-output rows: with line 158 of 158, without 119 of 178
eval_count on empty replies: A {6: 82, 5: 32, 2: 24, ...}  C {2: 165, 6: 53, 5: 20, ...}
```

Hub speed (retry call on failed-empty rows; the reply is 2 to 7 tokens, so this is prompt evaluation time):

```
A 10-29..11-10        n=152  ms per prompt token: p10 1.9 p50 3.7 p90 6.6
B 11-12..11-14 08:36  n=21   ms per prompt token: p10 5.7 p50 7.6 p90 15.8
C from 11-14 08:55    n=254  ms per prompt token: p10 5.1 p50 7.8 p90 17.4
gen_s of first-call-ok ticks before 11-12: n=1037 p50 29.3 p90 59.5; share > 60 s 10%
gen_s of first-call-ok ticks from 11-12:   n=193  p50 61.0 p90 81.2; share > 60 s 52%
```

The token count per prompt did not change (about 790 to 850 prompt tokens before and after), so the prompt did not
grow; the machine got slower.

## What is not explained

- **Without the avoid line, phase C still completes only 44% of asks** (phase B 55%, phase A 78%), with a first-call
  empty rate of 51% (B 36%, A 29%). The slow hub accounts for the step from A to B. The further rise in empties on
  line-free asks is not explained here. Empties cluster (after an empty the next ask is empty 46% of the time in
  phase A against 24% after an ok), and place matters (study 39%, garden 30%, shore 19% in phase A), so a different
  mix of standing-still scenes could do it, but that is a guess. Turning the line off will show the size of this
  residual directly.
- **Why Ramses halved its speed at the 11-12 boot.** Du was down from 11-10 23:45 to 11-12 09:30 UTC; both i9 CPU
  hubs came back slower. Candidates only: hubs restarted with a different thread count, another process on the
  machine, a power or thermal setting. F-5107 already recorded that Ramses-side logs are not reachable from this
  box. The `llm_latency.jsonl` count for :11438 jumps from about 80 to about 3,000 rows a day on 11-14, but that is
  the J-3761 logging change (commit 303c845f, raw-HTTP stations logged from then on), not new load; it cannot be used
  to date contention. From 11-14 on, a Witness ask that overlaps a :11438 call ends empty 40% and timed out 20% of the
  time against 10% and 12% without overlap, but that comparison mixes phases and is not a clean test.
- **J-3040 (first-call empty rate doubled at the 10-16 boot) is not the same cause.** That step predates this window
  and sits inside the phase A baseline (29% first-call empties, most of them rescued). J-3040 stays open as it is.
- F-5148 saw the same regime change and left the cause open, noting payload text is only on skip rows. This read
  gets round that by reading the avoid arm for completed ticks from `lane2_would_ask.jsonl` (`avoid_arm`,
  `avoid_terms`).

## Proposed fix (not applied)

**Fix 1, the avoid line (config, restart-gated).** `core/lane2.py:419`: `WONDER_AVOID_LIST = True` to `False`. This
is the kill switch J-3965 built; with it off `_avoid_text` is `""` and the payload and retry payload are
byte-identical to the pre-11-14 ones (`core/lane2.py:2979-2992`). The A/B it served has its answer for the purpose of
this decision: the armed arm rarely produces a wonder at all (14 completed ticks in 172 asks). If the avoid list is
wanted later, it must not ride in the Witness's own payload; ask for it in a separate call or keep it out of the
retry payload at least.

Test without touching live stores: `python scripts/_test_lane2_wonder_avoid_list_J3965.py` in a throwaway worktree
(it must still pass, or be updated to assert the flag-off path returns no addendum), plus a check that with the flag
off `wonder_avoid_line` is never called from `tick()` (grep or a monkeypatched `_ask` in a temp-path test, the way
`scripts/test_lane2_ask_failure_evidence.py` does). No hub calls. After the restart, re-run
`scripts/witness_tick_drop_read.py --eras --empties`: pre-stated expectation is no row carrying the line after the
boot, retry rescue back above 40%, and completed ticks per ask back to about 45 to 55% (the phase B level) while the
hub stays slow.

**Fix 2, the slow hub (founder, on Ramses).** Not a code change in this repo. Someone at Ramses needs to look at
what the i9 is doing (the launch flags of the :11444 and :11438 hubs, `--threads`, other processes, power plan) and
compare with before 11-11. Raising `TIMEOUT_S` (`core/lane2.py:91`, pinned under D-0058) would recover some of the
12 to 26% timeouts, since first-ok `gen_s` now has p90 81 s against a 90 s budget, but that is a ruling, not a fix
of the cause.

### Proposed job (not spawned)

Title: `Lane 2: turn off the J-3965 wonder avoid line (WONDER_AVOID_LIST=False); it makes 92% of armed asks return {} (F from J-4561)`

Briefing: Read docs/lab/witness_tick_drop_J-4561_2026-11-20.md. Since the 2026-11-14 21:53 NZ boot the payload
addendum built by `wonder_avoid_line` (core/lane2.py:447-452, added by J-3965, commit b8025cea) rides on about a third
of Witness asks and on their retry; those asks return an empty object 92% of the time and complete 8% of the time
(14 of 172), against 44% for asks without it. Set `WONDER_AVOID_LIST = False` at core/lane2.py:419 (the built kill
switch; no other edit), update `scripts/_test_lane2_wonder_avoid_list_J3965.py` if it asserts the flag is on, run it
and `scripts/test_lane2_ask_failure_evidence.py` in a throwaway worktree, no hub calls. Restart-gated. First read
after the restart: `python scripts/witness_tick_drop_read.py --eras --empties`; expect no avoid-line rows after the
boot, retry rescue above 40%, completed ticks per ask 45 to 55%. Record whether the line-free residual (51%
first-call empties) falls too. The avoid-list A/B (D-0429 b) ends with this change; note that on the plan. Separate
founder question, not part of this job: why the Ramses i9 hubs (:11444, :11438) run at half speed since the 11-12
boot. Category build, urgency 5, plan lane2_the_witness.
