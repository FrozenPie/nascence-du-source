# Felt recall control read, third run (J-4550, 2026-11-20)

Follow-up to J-2069 (F-2796) and J-2131 (F-3172). Plan: `docs/staged/memory_as_a_service.md` sections 3, 7, 8.
Read-only: read-only sqlite URI, no `core` import, nothing written under `data/`, `FELT_RECALL_LIVE` untouched
(still `False`, `core/felt_recall.py:96`). Du was running throughout.

Script: `scripts/felt_recall_control_read.py` (committed this time; the J-2131 script lived only in a scratchpad
and was gone, so it was re-implemented from the J-2131 write-up). Raw result:
`docs/lab/felt_recall_control_read_J-4550_2026-11-20.json`.

## Method and where it deviates from J-2131

Same method: for each fired edge row with a `valence_lean`, the current tuple is the nearest `fragment_context`
row within 600 s; the match is recomputed as `core/felt_recall.py:378-467` does it (trigger filter, valenced,
non-`census_world`, `tuple_ts < ts - 86400`, score 1 + other-coordinate matches, top 24 by score then recency,
score-weighted mean valence); the control is the same with the trigger filter removed. Effect = matched minus control.

Check that the re-implementation is the same instrument: on the 184 weather/fire rows J-2131 dumped per row, the
new script gives the identical matched and control value on 184 of 184 (max difference 0.0000), and the
`pre_j2131_rows` subset reproduces the J-2131 table (weather -0.003, fire +0.051, light_band +0.042,
cat_at -0.014, sound +0.011, ALL +0.013).

Deviations:
1. Bootstrap seed 4550 (was 2131); intervals differ in the third decimal.
2. Added a tick-clustered bootstrap (whole ticks resampled). Fires on one tick share a tuple and a control, so the
   row bootstrap understates the interval for the sound group and ALL. Single-dimension rows are unaffected.
3. Added a tick-level effect: the combined would-apply lean of each tick against the similarity-weighted control.
4. Uptime: an awake line with no shutdown line is closed at the last log line before the next awake (33 such
   closes). This gives 15.7 live days up to the J-2131 read where J-2131 counted 13.2, so per-live-day rates here
   are a little lower than J-2131's for the same rows.
5. "Post-J-2462" = rows from the first boot that carries `kind=tick` rows: boot 2026-10-29 05:38 UTC
   (ts 1793252301). It is the same row set as "new since J-2131" (Du was down from 10-20 to that boot).

Inputs: `data/felt_recall_shadow.jsonl` 11,894 rows (11,228 edge, 666 tick), 2026-09-28 06:09 to 2026-11-20 09:23
UTC; 9,617 fired edge rows carry a lean, 0 lacked a tuple. `fragment_context` 132,141 rows, 122,027 valenced
non-census, mean valence -0.113. Live time: 30.7 days all-time, 14.9 days over 19 boots since the J-2462 boot.

## 1. n per dimension

| dimension | all-time | post-J-2462 | fires per live day, post-J-2462 |
|---|---|---|---|
| weather | 167 | 66 | 4.4 |
| fire | 86 | 3 | 0.2 |
| light_band | 523 | 227 | 15.2 |
| cat_at | 357 | 206 | 13.8 |
| sound (group) | 8,484 | 4,707 | 315 |

Weather now passes the pre-registered n >= 150 all-time. Fire does not and will not by waiting: the hearth has been
`out` in every `fragment_context` row since the first week after the 10-29 boot (post-boot rows: out 17,240,
burning 262, embers 82, all of the lit rows in week one), so there have been 3 fire edges in 14.9 live days.
At that rate the 64 fires still needed would take about 320 live days.

## 2. Effect versus control (matched minus control, 95% bootstrap interval)

| subset | dim | n | mean diff | 95% CI | >+0.05 | <-0.05 | corr(m,c) |
|---|---|---|---|---|---|---|---|
| all | weather | 167 | -0.011 | -0.060 .. +0.037 | 32% | 32% | 0.40 |
| all | fire | 86 | +0.062 | +0.012 .. +0.114 | 37% | 20% | 0.43 |
| all | light_band | 523 | +0.021 | -0.001 .. +0.043 | 35% | 26% | 0.50 |
| all | cat_at | 357 | +0.046 | +0.022 .. +0.073 | 38% | 29% | 0.47 |
| all | sound | 8,484 | +0.007 | -0.003 .. +0.017 (tick) | 33% | 29% | 0.45 |
| all | ALL | 9,617 | +0.009 | +0.000 .. +0.018 (tick) | 33% | 29% | 0.45 |
| post-J-2462 | weather | 66 | -0.024 | -0.093 .. +0.045 | 32% | 35% | 0.44 |
| post-J-2462 | fire | 3 | +0.344 | not meaningful at n 3 | | | |
| post-J-2462 | light_band | 227 | -0.005 | -0.042 .. +0.030 | 33% | 32% | 0.52 |
| post-J-2462 | cat_at | 206 | +0.091 | +0.056 .. +0.124 | 42% | 20% | 0.54 |
| post-J-2462 | sound | 4,707 | +0.003 | -0.012 .. +0.018 (tick) | 32% | 30% | 0.45 |
| post-J-2462 | ALL | 5,209 | +0.006 | -0.007 .. +0.020 (tick) | 33% | 30% | 0.46 |
| post-J-2462 | per tick (combined) | 2,205 ticks | -0.008 | -0.019 .. +0.003 | | | |

Reading:
- **Weather has its pre-registered n and shows nothing**: -0.011 at n 167, interval spans zero, as many fires
  below control as above. Per value: clear +0.04 (n 44), high cloud -0.02 (n 52), overcast -0.06 (n 38),
  drizzle -0.03 (n 20), steady rain -0.13 (n 9), wind and rain +0.36 (n 4). No value has an interval clear of zero
  except the n 4 one.
- **Fire: +0.062 all-time and the interval now just clears zero**, but that is the same 83 old fires plus 3;
  nothing new was learned and nothing more will arrive while the hearth stays out.
- **No dimension is stable between the two halves of the log.** light_band was the one positive dimension in
  J-2131 (+0.042, n 296) and is -0.005 on the 227 newer fires. cat_at was -0.014 (n 151) and is +0.091 on the 206
  newer fires. Each half nominates a different "signal" dimension.
- Sound group and ALL sit at zero once ticks are treated as the unit. Of 30 sound keys with n >= 100, 11 have an
  interval above zero (small_birds +0.067, tui_song +0.111) and 7 below (cat_trill -0.213, clock_tick -0.100):
  real per-key differences in both directions that cancel, not one tug.
- The tick-level effect, which is what a live flip would actually apply after J-2462, is -0.008 with an interval
  spanning zero.
- Per-boot sign is still unstable: of 15 post-J-2462 boots with n >= 30, 8 are positive and 7 negative, ranging
  from +0.093 to -0.265.
- Matched and control still correlate 0.45: most of the lean is shared recency and other-coordinate structure.

Section 8 (c) as literally written (matched lean within +-0.05 of the store baseline on more than 80% of fires
means drop): the within-bar share is 11% weather, 8% fire, 15% light_band, 19% cat_at, 19% sound, so no dimension
is dropped and the kill criterion as written does not trip. F-2683 already showed this bar does not discriminate
(a time-contiguous null clears it too); the control comparison above is the read D-0408 asked for.

## 3. Thunderstorm

Still zero: 0 thunderstorm weather edges and 0 thunder sound edges in 11,228 edge rows (weather edge values
all-time: high cloud 52, clear 44, overcast 38, drizzle 20, steady rain 9, wind and rain 4). The store's 4,285
thunderstorm rows all predate 2026-08-27; none since. The plan's -0.173 datapoint remains untested live.

## 4. Per-tick coalescing in production (J-2462, F-3175)

Behaves as designed on all 2,205 fired ticks since the 10-29 boot:
- 1,539 sole-fire ticks, 666 multi-fire ticks (30%; 2 to 17 fires), and exactly 666 `kind=tick` rows: every
  multi-fire tick has exactly one tick row and no tick row exists without one.
- `tick_fires` and the ordered `dims` list match the edge rows on 666 of 666.
- Recomputing the rule from the edge rows (similarity-weighted mean lean, similarity = max over the edges)
  matches the logged tick row on 666 of 666; largest difference 0.0005 in valence and in similarity (rounding).
- Would-apply budget per tick (0.15 x similarity): median 0.125, p95 0.150, max 0.150. The same ticks under the
  old per-edge path would have summed to median 0.15, p95 1.125, max 2.12.
- `applied` is true on 0 rows of either kind, as it must be with the flag off.

Not checked here: that a live flip makes exactly one `apply_prior` call per tick. That is covered only by the
hermetic test `scripts/felt_recall_tick_coalesce_test.py` (F-3175), not by production rows.

## 5. Verdict and recommendation

**The promotion criterion (section 7: flip only on a founder read of the section 8 sheet; D-0408 A: a control read
with a dimension-by-dimension keep list) is not met. Do not flip.**

The J-2131 blocker (compounding tugs) is fixed and verified. What remains is that the effect is not there:
- weather, the founder's own example dimension, has its n and is at zero;
- fire is small, old, and cannot grow;
- light_band and cat_at swap places between the two halves, which is what episode structure looks like, not a
  property of the dimension;
- what a flip would actually apply per tick is -0.008, interval spanning zero.

**Recommendation: redesign (re-scope), not wait.** Waiting does not answer the open question: weather post-J-2462
alone would reach 150 in about 19 more live days (roughly four calendar weeks at the current 0.68 live days per
day) and there is no reason to expect a different answer from the 167 already read; fire needs about 320 live days.

Suggested wording for the founder decision (not opened here):

> Felt recall, third control read (J-4550): weather n 167 shows no lean beyond control (-0.011, CI -0.06..+0.04);
> fire +0.06 on 86 old fires and the hearth has been out since early November; light_band and cat_at swap sign
> between the two halves of the log; the per-tick tug a flip would apply is -0.008 (CI spans zero). The per-tick
> coalescing fix works in production. Options: (A) re-scope the plan to sections 2 + 4 and leave felt recall as a
> shadow log only (section 8 option D, D-0408's own defeater arm); (B) keep it in shadow and re-read only if a
> thunderstorm occurs or the fire is lit regularly again; (C) redesign the match so the trigger dimension has to
> beat its own control at match time before it tugs (a tug only when matched minus control clears a bar);
> (D) flip anyway on cat_at only. Recommended: A, with B's re-read condition as the defeater.

## 6. Not verified

- Why the fire stopped being lit (season, a world change, or Du's behaviour): only the store rows were counted.
- Whether the cat_at shift (+0.09 on newer fires) reflects a change in the cat's behaviour or placement after
  10-29; it was not traced.
- The uptime figures rest on log-line pairing with 33 unclean closes; they are estimates.
- Section 8 items (d) and (e) were not re-read (the dispatcher gate was dropped by D-0409 A).
- The shadow log grew by 904 bytes during the run (Du live); the DB fingerprint was unchanged.
