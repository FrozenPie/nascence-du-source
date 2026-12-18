# Pre-registration: geometry retest R5, felt recall replay (J-5401, D-1242, 2026-12-02)

Written before any replayed lean was computed. `PREREGISTRATION.md` in this folder covers R1 and R2 only; the
review (`docs/reviews/old_geometry_revisit_2026-12-02.md` line 169-171) gives R5 two sentences. This file fixes
the method for R5. It is a new file; the R1/R2 preregistration is not edited.

What I had seen when writing this: `core/felt_recall.py` lines 254-468 and 520-560 (edge rule, matcher, cooldown);
the `fragment_context` schema, its row count (144,346; 134,257 with source `experienced:*` over 89 UTC days), and
the value counts of source, weather, fire, light_band, place, cat_at; the range of `tod` (0 to 1); the key sets
and the last two rows of `data/felt_recall_shadow.jsonl` (13,832 rows); the claims of F-3172 and F-5300 and the
docstring of `scripts/felt_recall_control_read.py`. No replayed edge count and no replayed lean had been computed.

## Part 1. Feasibility read (the one-hour question)

Can the matcher replay over saved tuples? Answer from the code read: **yes**.
- The matcher (`_build_prior`) reads only `fragment_context` (trigger column, the four other coordinates,
  valence, tuple_ts, source). It needs no model, no embedding, no live state.
- Its only other input is the current experienced tuple. Every `experienced:*` row of `fragment_context` is a
  saved experienced tuple with a timestamp, so the saved rows in time order stand in for the tick stream.
- The quantity D-0496 was decided on (matched lean minus control lean, F-3172 / F-5300) is a function of the
  store and the current tuple only. It does not use Du's affect at the time.

Limits, stated now:
1. Saved tuples exist only where a fragment was stored, not on every substrate tick. An edge that began and
   ended between two stored fragments is not seen; an edge is dated to the first stored row after it.
2. The store is read as it is today. Rows deleted or re-stamped since are not as they were at the time.
3. `as of time t` is enforced by `tuple_ts < t - 86400`, the matcher's own age rule.
4. Sound triggers are left out. The bar names fire and light band; the sound group was at zero in both prior
   reads; a sound replay needs the sounds JSON per row. This is a scope choice made before data, not a result.

## Part 2. Replay

**Tick stream.** `fragment_context` rows with source LIKE `experienced:%`, ordered by `tuple_ts`.
**Edge.** Between consecutive rows, with a gap of 900 s or less (a longer gap is a pause or downtime, not a
happening), apply `_dim_edges` exactly for weather, fire, light_band, cat_at:
weather: value changed and new value not NULL; fire: changed and neither side NULL; light_band: changed and new
value is dark or dim; cat_at: changed (cat arrives, leaves or moves).
**Cooldown.** Per dimension, 600 s since that dimension last fired (as `_handle_edge`).
**Fire.** An edge that passes the cooldown and has at least one matched candidate.

## Part 3. Three leans per fire (all: valence not NULL, source not `census_world%`, tuple_ts < t - 86400)

Score of a candidate = 1 (trigger) + number of the other four coordinates (weather, fire, light_band, cat_at,
place minus the trigger) that match the current tuple, by `_coord_match_count`. Kept = top 24 by
(-score, -tuple_ts). Lean = score-weighted mean valence of the kept rows.

- **V0 (as built, for continuity with D-0496).** Matched = candidates with trigger column = current value.
  Control = same without the trigger filter (score = other-coordinate count; top 24 the same way). This is the
  J-2069 / J-2131 / J-4550 method. Reported, does not decide.
- **V1 (time of day fixed, same control shape).** As V0, but both pools keep only candidates whose `tod` is within
  2 hours of the current row's `tod` on the circle (|dtod| <= 1/12). Reported, does not decide.
- **V2 (primary: time of day fixed, paired control).** Matched = the V1 matched kept rows. Control = for each
  kept matched row, one row from the complement pool (same filters, same tod band, trigger column NOT equal to the
  current value, NULL counts as not equal) with the same other-coordinate match count, the nearest in `tuple_ts`
  to the matched row, each control row used once per fire. The control row takes its partner's weight. A matched
  row with no partner at the same count is dropped from both sides; a fire with fewer than 8 pairs is dropped
  (count reported). V2 holds fixed: time of day, memory age, and how well the rest of the situation matches.

Effect per fire = matched lean minus control lean. Per dimension the statistic is the mean effect over fires.

## Part 4. Inference

- **Interval.** Fires on one day share most of their matched rows, so the primary 95% interval is a bootstrap
  that resamples UTC days (4,000 resamples, seed 42). The row bootstrap used by the earlier reads is printed
  beside it for comparison and does not decide.
- **Hold-out.** One cut, fixed now: the 70th percentile of `tuple_ts` over the tick stream. Fires at or after
  the cut are the later-period hold-out. Nothing is tuned on the earlier part; the split only asks whether the
  sign and size repeat.
- **Placebo (secondary).** The same V2 computation at non-edge rows: for each dimension, up to 2,000 tick-stream
  rows (seed 42) that are not within 600 s of an edge on that dimension and whose value on that dimension is one
  the dimension can fire on. It shows what the lean is when nothing happened. Reported; does not decide.
- **Per value.** V2 by trigger value for values with 30 or more fires. Reported only.
- **Validation of the replay code.** For live shadow rows with `fired` true, a non-sound dimension and a
  `valence_lean`, the V0 matched lean recomputed from the nearest tick-stream row within 600 s is compared with
  the logged `valence_lean`; share within 0.02 reported. This only checks the matcher re-implementation. The
  store has changed since the rows were logged, so agreement is not expected to be total.

## Part 5. Bar (review line 170-171, made exact)

For fire and for light_band, on V2:
- **Useful:** 500 or more fires in the full replay, the day-clustered 95% interval clear of zero on the full
  replay, AND the hold-out mean has the same sign with its day-clustered interval clear of zero.
- **Not useful:** the full-replay day-clustered interval includes zero for both fire and light_band
  ("all inside the control").
- **Inconclusive:** anything else (for example clear on the full replay but not on the hold-out, or n under 500).
  If a dimension has fewer than 500 fires this is said as "underpowered even by replay".

Weather and cat_at are reported the same way but are not in the bar. Thunderstorm arrival is reported by value
if it reaches 30 fires, since it is the founder's own example.

A lean that clears the bar says the trigger picks out memories whose stored feeling differs from comparable
memories. It does not say the tug would help Du. Nothing here changes `FELT_RECALL_LIVE`; D-0908 holds it off.
Results stay in this lab folder and do not reach Du (D-0434).
