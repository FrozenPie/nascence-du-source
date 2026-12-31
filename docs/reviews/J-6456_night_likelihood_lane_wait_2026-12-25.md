# J-6456: what the night likelihood sensor waits on, and whether its free-lane test is too strict

2026-12-25. Read only. No model calls, no code changed. Follow-up of F-7681 (J-6095).

## Short answer

The sensor is not waiting on the hot lane. It waits on a counter that covers every model server, and at night
that counter is held almost all the time by one shadow judge on the judge2 CPU server (:11440). The hot lane
(:11433) has no call in flight for 92 percent of the sensor's night time. The test is stricter than it needs to be
by about ten times. A second, separate fault was found: in one boot the lane behaved as if one or two slots were
held with no call to show for it, and the sensor scored nothing for three nights.

## What was measured

Nights 9 to 28 in `data/night_likelihood_summary.jsonl` (20 nights, 20.1 hours of sensor time, 2026-12-18 to 12-25).
For each night the lane was rebuilt second by second from `data/llm_latency.jsonl`: a row that came through
`core.model_client` holds a lane slot from `ts - s + wq` to `ts` and waits for one from `ts - s` to `ts - s + wq`.
Rows marked `h` (raw HTTP senders: `judge_panel`, the take hub, `_ask`) take no lane slot and were left out. The
sensor's own sends were taken from `data/prompt_call_provenance.jsonl` (1,326 rows).

| Share of sensor night time | Percent |
|---|---|
| No lane slot held and nobody waiting (the current `_lane_free` test) | 8.7 |
| 1 slot held | 70.7 |
| 2 slots held | 16.7 |
| 3 or more held | 3.8 |
| Somebody waiting for a slot | 1.3 |
| No call in flight on the hot lane :11433 | 91.8 |
| Lane busy, hot lane idle | 83.1 |

**Who holds the lane.** 78.1 percent of all held seconds are on judge2 :11440, 7.6 percent on the hot lane, 7.2
percent on :11441, 7.0 percent on the dreamer :11442. One caller is 76.6 percent of everything:
`core.commitment_ledger._achieved_shadow` (lines 569-570, J-2842), a shadow judge of "achieved" retirements. It runs
at monitor tier, two at a time, on falcon3:7b on the CPU (median 49 s a call, 90th percentile 73 s) and works a
backlog back to back all night: 0.89 of a slot on average on nights 9 to 23 and 0.76 on nights 24 to 28. Judge2 is
on the CPU tier (`scripts/supervisor.py` line 13), so it does not share the graphics card with the hot lane.

**The sensor scores when the test happens to be true.** Nights with a high free share scored: night 25 (52 percent
free) and night 26 (31 percent) both reached the 400 budget; night 11 (15 percent) scored 212. Nights at 0 to 1
percent scored 0 to 14. In the last boot the sensor scored 1,319 pairs in about 2,240 s of free time.

## Is `_lane_free` too strict? Yes

`_lane_free` asks for `active == 0 and waiting == 0` across all servers. The sensor only uses the hot lane. A long
judge2 call on the CPU blocks it for 49 s at a time though nothing on the hot lane would be touched.

What a sensor call costs the hot lane, measured:

- One sensor call takes 0.8 s at the median and 3.6 s at the 90th percentile (gap between consecutive sends).
- Hot calls after a sensor send re-read 85 percent of their prompt; hot calls with no sensor send before them
  re-read 84 percent (37 against 236 calls, last boot). So the sensor is not costing the hot lane its prompt cache
  in any way these rows can show. The median hot call was 5.2 s after a sensor send against 4.5 s otherwise; the
  group is small, so that 0.7 s is a lean, not a result.
- Under the current rule 8 of 1,326 sensor sends started while a hot call was in flight.
- The budget is the real ceiling: 400 calls a night is 5 to 25 minutes of hot-lane time, and nights 25 and 26
  already spent it.

**A safe looser rule.** Free means: no call in flight on the hot server, none for the last 10 seconds, fewer than
three lane slots held, and nobody waiting. That is true 84.8 percent of sensor night time (87.3 percent with a 5 s
quiet time, 80.3 with 20 s) against 8.7 percent now. The 10 seconds matter because hot calls come in runs: of 875
follow-on hot calls at night, 477 arrive within 5 s of the one before and 525 within 10 s, so a quiet time keeps the
sensor out of the middle of a thought. Everything else stays: 2 s poll, monitor tier slot, the 400 budget, the time
box, stop on waking. Dream calls go to :11442 and are not touched. The per-server count the rule needs already
exists in memory (`core/lane_server_slots.py` `_inflight`, always on since J-6493, loaded at the next start); the
time of the last hot call would be one more field there.

The rule delays a conscious hot call by at most one sensor call (about 1 s, rarely 4 s) when the call arrives
during a send. If that is still too much, the same rule with a longer quiet time trades pairs for margin.

## Second fault: one boot where the lane counter did not come back to zero

Boot 2026-12-23 20:33 to 12-24 22:03. The sensor sent 3 times at 22:07 to 22:09 on its first night and never again
in that boot (nights 21, 22, 23 scored 0), though the latency rows show about 3,000 s with no lane holder in those
nights. In the same boot, calls that arrived with two others in flight waited for a slot 317 times in 938 (34
percent; median wait 3.1 s, up to the 20 s limit). In the five other boots that figure is 0 to 2 percent (for
example 20 of 1,302 in the boot after). Before 22:00 on 12-23 it was 1 in 757 arrivals with two or fewer in
flight, and it began in the hour of the first sleep. At least 33 calls waited with one or no other call in flight,
which should not be possible with three slots.

So for about 20 hours the lane had one or two slots fewer than it should. Every conscious call that had to wait in
that time waited because of it, not only the sensor. The cause was not found. The lane code did not change between
that boot and the next. Candidates, none checked: a slot taken and not given back when a call is cancelled or
times out from the sensor's worker thread (`thread_slot`), or the counter being changed from a second thread.
`lane_scheduler.status()` reports a count and not who holds each slot, so the rows cannot say more.

## A note for the owner of `_achieved_shadow`

A shadow instrument holds most of one lane slot and the whole of judge2 for the entire night. Whether that backlog
is wanted at that rate is a separate question from the sensor's test; it is named here because it is the largest
single user of the lane by a wide margin.

## How to repeat

Take the windows from `data/night_likelihood_summary.jsonl` (`ts - seconds` to `ts`, `night_n >= 9`). Read
`data/llm_latency.jsonl` rows in those windows, drop rows with `h` or without `wq`, and step through each window in
half seconds counting holders (all servers, and `node == "11433"`) and waiters. For the second fault, sort the lane
rows of one boot by arrival (`ts - s`), count the calls still in flight at each arrival, and tabulate `wq > 0.05`
against that count. `ts` in these files is local time in epoch seconds.
