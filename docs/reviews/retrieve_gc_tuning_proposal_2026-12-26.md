# Retrieve delta_rows GC pauses: tuning proposal (J-6634, from F-7875)

## Recommendation

Change no GC setting now. J-6447 (flag `NASCENCE_TIER_INDEX_SERVE`, on in the launcher) stops building the ~79k
`_PoolRow` objects per call on the served path, which is the allocation that triggers these collections
(`gc_n` median ~38 per call, `gc_collected` median 0: the collections reclaim nothing). Read the probe after the
next boot. Only if long pauses remain, propose `gc.freeze()` plus a raised `gen0` threshold to Travis.

## Offline replay

Script kept outside the repo (session scratchpad, `J-6634_gc_bench.py`): Python 3.14.3 (incremental collector),
200 calls of 80k slot objects with a synthetic long-lived heap. No Du data. The heap shape is a stand-in, so
compare options with each other, not with Du's milliseconds (his tail median is 245 ms of GC).

GC milliseconds per call, 3M long-lived objects:

| option | p50 | p95 | max | RSS growth |
|---|---|---|---|---|
| default | 0.0 | 0.0 | 115.9 | 4 MB |
| `gc.freeze()` | 5.3 | 5.8 | 6.1 | 2 MB |
| `gc.set_threshold(100000, 10, 10)` | 0.0 | 0.0 | 111.6 | 17 MB |
| threshold + freeze | 0.0 | 0.0 | 5.9 | 9 MB |
| `gc.disable()` around the build | 0.0 | 0.0 | 0.0 | 17 MB |
| disable around the build, then `gc.collect(0)` | 0.1 | 0.1 | 0.1 | 2 MB |

## What each option costs, and how to measure it

All are read with `data/retrieve_latency_probe.jsonl`: `delta_rows_gc_ms` (inside the build), `gc_ms` (whole call),
`gc_n`, and process RSS for growth.

- Fewer objects (built, J-6447): no GC cost. The pause does not move, it is mostly not triggered. Served rows carry
  `tier_index_ms` and no `delta_rows_*` fields, so compare `gc_ms` and `elapsed_ms_sql + elapsed_ms_score`.
- `gc.freeze()` after the pool loads: frozen objects are never examined again, so a later dead cycle among them
  stays in memory until restart. A steady small cost replaced the rare long pause in the replay.
- Raised threshold: fewer collections, more young garbage held. Alone it did not remove the worst pause.
- Disable around the build: process-wide, so other threads' collections wait about 15 ms; concurrent calls need a
  restore-previous-state guard. Collection work moves to after the build. Only worth it for the fallback path
  (every row built), which should be rare with J-6447 on.

## The 13 tail rows that are not GC

From the live probe (566 delta rows with GC fields): the 13 have `delta_rows_ms` 50 to 132, median 55 against 23
for non-tail rows, and `delta_slots_ms` 25 against 10. SQL and scoring are about 2x slower too, while the matrix
product (which releases the GIL) is unchanged, and no lock wait, rebuild or tidy shows. Inferred: GIL or CPU
contention from another thread during the call. Not verified; the probe has no field that names the other thread.
J-6447 removes the Python loop these rows were slowed in.

## Not verified

The effect on Du's live process, RSS under his real heap, and whether `tier_index_ms` (about 26 ms offline after a
pool change) holds under load.
