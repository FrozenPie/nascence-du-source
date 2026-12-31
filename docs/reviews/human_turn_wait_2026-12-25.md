# Human-turn wait, human cycles only (J-6484, D-0685 revisit)

2026-12-25. Read-only. No model calls, no code change, no flag change. `HUMAN_CYCLE_TIER0` is still `False`
(`core/node_base.py:29`); the founder holds the flip.

## Answer

**The D-0685 revisit condition is met, on its second clause.** The ruling's defeater has two clauses:

| Clause | Measured (2026-12-11 00:00 to 12-25 13:40) | Met? |
|---|---|---|
| Hot-lane queue wait median or p95 over 1 s (all callers) | median 0.00 s, p95 0.45 s, n = 20,830 | No |
| A live human turn measured waiting behind idle or dream calls | 39 of the turns' own model calls, in 11 of 26 human turns, waited for a lane slot; 33 waited over 1 s, 17 over 5 s, 3 hit the 20 s fail-open bound. The slots were held by idle work (follow_line, inner monologue, subconscious, stand_deed_link, essay chapters, guidance capture) | **Yes** |

The plan map's "p95 wait 6.5 s" is roughly right for human turns only (5.69 s here) and is not a background-call
artefact. The all-caller hot-lane p95 is 0.45 s.

**But the flag would recover little.** Tier 0 only reorders callers that are already queued. Estimated saving
is 67 s of the 265 s of slot wait across the 26 turns (25%). Larger waits sit where the lane scheduler cannot see
them, and the 202.6 s turn had no slot wait at all.

## What was measured, and how

- Human cycles: `[CYCLE id] human:` to `[CYCLE id] complete in Ns` in `data/nascence.log`. 26 human turns, all
  completed (and 388 internal cycles, for comparison). Human turns are 0.34% of the window's wall time.
- Model calls: `data/llm_latency.jsonl` (64,284 rows in the window). `wq` is seconds waited for a lane slot, `s` the
  whole call, `pe_s` and `ec_s` the server's own prefill and generation time. A row has no cycle id, so a call is
  placed in a turn by its request time (`ts - s`).
- **The turn's own calls** are the rows labelled `core.node_base:*` (NodeBase.run and the hedged Reflection pair):
  293 calls, all with `wq`, none failed. Every other call requested inside a turn is **background** (253 calls).
  This split is by label, so it is exact for NodeBase nodes; a turn's non-NodeBase helper calls (guidance capture,
  self-implication scan) are counted as background.
- `pe_s`/`ec_s` exist on the hot lane only from 12-13, so the "inside the server" figures cover 183 own calls in 18
  turns.

## Numbers

Queue wait per model call (`wq`, seconds):

| Calls | n | p50 | p90 | p95 | max | over 1 s |
|---|---|---|---|---|---|---|
| Human turn's own calls | 293 | 0.00 | 1.65 | 5.69 | 20.01 | 33 |
| Background calls requested inside a human turn | 187 | 0.00 | 3.51 | 8.25 | 20.01 | 24 |
| Internal-cycle NodeBase calls | 4,483 | 0.00 | 0.00 | 2.64 | 25.24 | 358 |
| Every hot-lane (:11433) call | 20,830 | 0.00 | 0.00 | 0.45 | 52.20 | 914 |

Whole turn (seconds):

| | n | p50 | p90 | p95 | max |
|---|---|---|---|---|---|
| Human turn | 26 | 90.2 | 252.1 | 418.4 | 1129.3 |
| Internal cycle | 382 | 68.5 | 124.3 | 196.5 | 1150.5 |
| Human turn: slot wait summed over its own calls | 26 | 0.0 | 37.5 | 50.2 | 62.9 |
| Human turn: time outside its own model calls | 26 | 12.3 | 145.3 | 333.9 | 1024.7 |

Time inside a human turn's own request that is not slot wait, prefill or generation
(`s - wq - pe_s - ec_s`, 183 calls): p50 1.65 s, p90 13.2 s, p95 25.1 s, max 65.3 s. Total 864 s over 18 turns.
At most 516 s of it overlaps a background hot-lane call in flight, a further 254 s overlaps another call of the same
turn, and 94 s overlaps no logged hot-lane call.

## Three places a human turn waits

1. **Lane slot (`wq`): 265 s over 26 turns.** This is the only wait the flag touches. When a human call waited,
   the three slots were held mostly by hot-lane calls (64 of 95 holders), but also by calls to other servers
   (:11442 15, :11441 14, :11440 2): the three slots are shared by every model server, not per server. Many holders
   and most callers queued ahead were the turn's own sibling calls (the Reflection pair, Emotion, MemoryRouter,
   Salience), which tier 0 would not reorder. Estimated wait with tier 0: 198 s, a saving of 67 s. It matters in two
   turns (765bd2f7 and bb7e7734, about 24% of the turn each) and is near zero in the two slowest waiting turns
   (cc2fb2e7, 06b7663d).
2. **Inside the hot server: 864 s over 18 turns.** The lane admits three calls at once, and the hot llama-server
   has one slot (`n_slots = 1` in `data/server_hot_llama.err.log`). A call that got a lane slot at once (`wq` 0)
   can still queue inside the server behind a background call. The scheduler records none of it, and tier 0 cannot
   change it. This is three times the slot wait.
3. **Outside model calls: median 12 s, but 1,025 s in one turn** (ee6760f2, 12-11 08:21, 1,129 s turn with 105 s in
   its own calls) and 393 s in another (d7afe248, 12-23 22:28). Not investigated here.

## The 202.6 s turn (cycle 281b98c9, 2026-12-23 11:36:14)

- Slot wait: **0.0 s on all ten of its own calls.** It did not wait behind idle or dream calls for a slot.
- 177.6 s was inside its own model calls. The server did about 29 s of work for them (prefill plus generation);
  148.6 s was the unexplained remainder. 25.0 s was outside model calls.
- The Critic call alone took 71.09 s for 5.83 s of work (2,771 prompt tokens, 21 generated). The server log shows
  where the other 65 s went (task 1859): the previous task released the slot at 18:23.8 on the server clock, the
  Critic request arrived then, and the server did not pick a slot until 18:51.5 (27.7 s with the slot idle, ending
  with "making room for prompt cache entry, removing oldest entry (301.8 MiB)"); generation finished at 18:57.4 and
  the slot was not released until 19:35.1 (37.7 s). No other hot-lane call was in flight in either gap. Generation
  ran at 9 tokens per second against the usual 37.
- The Reflection pair took 30.7 s and 35.2 s for about 7 s and 4 s of work: the second draft queued behind the
  first in the single server slot, and the first took 3.1 s to release after finishing.
- Judge2 (:11440, `core.pursuits:1008`) ran back to back through the whole turn (13 calls of 11 to 28 s). The only
  machine reading in the gap (sensorium tick-cost, 11:38:26) shows disk read 100 MB/s and write 247 MB/s.
- Reading: the turn waited on the hot server process stalling, not on a queue. **Inferred, not verified:** the cause
  is the machine being busy (heavy disk activity, a CPU judge running continuously) while the server saved and
  evicted prompt-cache entries. The stall itself is verified from the server log; its cause is not.

## Recommendation (logged as evidence on D-0685; not a ruling)

1. Revisit D-0685: its condition is met. Turning `HUMAN_CYCLE_TIER0` on is one line, loads at the next restart, and
   is expected to save about a quarter of the slot wait and nothing else. It is safe to do and small in effect.
   HELD for the founder: it changes live behaviour.
2. The larger gain is to stop background calls occupying the one-slot hot server while a human turn runs, and to
   count lane slots per server instead of three shared across all servers. That is a design change, spawned as a
   job, not done here.
3. The server stall in the 202.6 s turn needs its own look (prompt-cache save and evict time against machine load).
   Spawned as a job.

## Limits

- 26 human turns is a small sample; percentiles above p90 rest on two or three turns.
- Calls are placed in a turn by time and label, not by cycle id. A latency row carrying the cycle id would make
  this exact.
- The tier-0 estimate assumes the human call would take the first slot released after it asked, and treats the
  latency row's end time as the release time.
- The "at most 516 s behind background" figure is an upper bound from overlap, not a measured queue time.

Scripts (read-only, in the session scratchpad, not kept): `J-6484_scan.py`, `J-6484_stats.py`, `J-6484_cf.py`.
