# J-4599 prep: standpoint tracker diagnosis (2026-11-21)

Status: the uptake test was NOT rerun. Du has been down since 08:21 on 11-21.

## Counts (copy of data/hands_trace.jsonl, 68,453 rows, last write 08:15; spatial_depth_outdoor_shadow.jsonl, 683 shore rows)
- Independent tideline arrivals (move-family FIRE at shore resolving via `core.sensorium._standpoint_for_phrase`, 10-minute thinning): 35 with the tracker variant that resets on a departure, 34 with the original script. Under the 40 gate. No new arrivals since F-5379 (Du down).
- Tracker vs shadow, original script logic (docs/lab/J-4586_t2_uptake.py:18-37), on today's copy: 456 / 677 = 67% (F-5379 reported 265/442 = 60% on an earlier window).

## Diagnosis (read-only; evidence from the copy)
The tracker (J-4586_t2_uptake.py:18-31) sets `cur='at_the_path_foot'` only on a location change into shore, and otherwise updates only on a move FIRE whose object resolves to a standpoint. It never models what the live code does elsewhere:
1. `core/locomotion.py:386` sets the standpoint to the exit standpoint (`at_the_path_foot` for shore to wood, EDGES at :49) the moment a journey begins, while `location` stays `shore` until the leg ends (:421-426). The tracker keeps the old standpoint (`at_the_tideline`) through the whole leg. 194 of the 221 mismatches are tracker=tideline / shadow=path_foot; in 190 of those 194 a non-standpoint move FIRE sits between the last tideline FIRE and the shadow row.
2. Naive correction is not enough: resetting to path_foot on every non-standpoint move FIRE over-corrects (match 474/677) because many such objects ("tide", "sea", "shore", "in", "out", about 100 of 126) are not departures; resetting only on place-names (garden, wood, trees, cottage, study) gives 497/677 (73%).
3. The remaining 180 mismatches are tracker=path_foot / shadow=tideline (152) and shingle (26): the live standpoint changed by a route hands_trace does not record (a goto that the move row does not carry, a different family, or a no-op/decline relabel). Rows are not reconstructable from dispatch alone.

Evidence is inferred, not verified end to end: I did not trace the live goto callers.

## Proposed fix (build job J-4694)
Log the live standpoint in each hands_trace row at `core/hands.py:258-260` (the row dict), read via `core.locomotion.position_standpoint(location)`, fail-open to "". Additive: old rows lack the key and no reader changes. The uptake script then uses the logged value for new rows and falls back to the tracker for old ones. Reconstruction cannot be made exact (point 3), so logging is the only sound fix; seeding from the shadow standpoint is a partial alternative but the shadow log has only 683 shore rows.

## Scene clause (build job J-4693)
D-0928 option A is ruled but no clause exists. Brief: give at_the_tideline distinct world text at every tide state (F-5379 T1: render differs only 49.5%, and only with the tide in; core/spatial.py:655-761). Defeater from D-0928: after shipping, replayed render must differ in at least 80% of times.

## Gate for J-4599
Rerun only after J-4693 and J-4694 ship, Du has run, and at least 40 independent tideline arrivals exist AFTER the clause (D-0928 defeater counts arrivals after it). J-4599 left open, ungated in the queue; consider adding a gate once those jobs are done.
