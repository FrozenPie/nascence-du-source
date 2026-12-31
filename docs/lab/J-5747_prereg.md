# J-5747 pre-registration: delivery-set replay of the Phase 2 coupling policy

Plan technical_positioning_audit, Phase 4 level 2, delivery half only. Written and committed before the first
run on `data/coupling_rides.jsonl`. Script: `J-5747_delivery_replay.py` (its constants are the parameters).
Already known when this was written: the level 1 numbers (F-6687).

## Question

Which logged read moments would each policy deliver on, and how do those sets differ. NOT asked: whether any
delivery improved a decision (`what_changed_next` is null everywhere; no ground truth).

## Reader lines and eligible moments

- A reader line is (row kind, stop, line, key, dose) over `probe` and `ride` rows.
- Eligible moment: a row whose gate entry for the key carries `fresh` (D-0446 expectation rule) and is not
  `residual_dropped`. Stale re-reads (`fresh` false) are eligible moments on which the residual gate is silent.
- Excluded and counted: pre-D-0446 rows (a different gate), D-0750-dropped climate rows (the live policy
  delivers nothing there), and rows with no gate (witness cup, hub standing reads).
- Climate keys therefore cover only the span between D-0446 and D-0750.

## Policies

All state resets at a restart, inferred as a gap over 300 s between consecutive rows of the whole log.

1. `residual` (Phase 2, dosed_coupling 4b): deliver iff the LOGGED `residual_fire` is true. Not recomputed, so
   spring and expectation state are the live ones. First reads after a boot (residual null) are not delivered;
   they are counted separately.
2. `none`: never.
3. `all`: every eligible moment.
4. `fixed`: N = the residual count of that line; moments number floor((i+0.5)*M/N), i in 0..N-1, of M.
5. `bucket`: content-blind token bucket, capacity 3, starts full (not refilled at restarts), refills with live
   time (gaps of 300 s or less); delivers whenever it holds a whole token. The refill rate is bisected so the
   count is as near N as possible; the achieved count is reported.
6. `novelty`: deliver iff the value differs from the value last delivered on this line since the last boot.

## Measures, per reader line and policy

- Delivery count; deliveries per live hour (live time of the line = summed gaps of 300 s or less between its
  eligible moments).
- Burstiness: Goh-Barabasi (sd-mean)/(sd+mean) of the live-time intervals between deliveries; and the most
  deliveries in any 3600 live seconds.
- Value changes: a change is an eligible moment whose value differs from the previous eligible moment of the
  same boot. It counts as delivered if the policy delivers at it or later, before the next change or boot.
  Share delivered; median and 90th percentile lag in live seconds. `all` and `novelty` reach 1.0 by
  construction and are reference points, not results.
- Set overlap between each pair of policies: precision, recall, F1, Jaccard, both base rates and the chance
  Jaccard. No raw agreement. Pooled over lines for `residual` against each of the others.

## No pass or fail

This is descriptive. No threshold here promotes, drops or retunes anything.
