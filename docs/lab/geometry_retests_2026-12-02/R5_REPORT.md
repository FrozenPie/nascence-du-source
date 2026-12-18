# R5 report: felt recall replay over saved tuples (J-5401, D-1242, 2026-12-02)

Method fixed in `R5_PREREGISTRATION.md` before any lean was computed. Script `R5_replay.py` (read-only, 38 s on the
CPU), numbers in `R5_result.json`, one row per replayed fire in `R5_fires.jsonl`, console output in `R5_run.log`.
Du was down and is not involved. Nothing here reaches him (D-0434). `FELT_RECALL_LIVE` is untouched (D-0908).

## Answer in three lines

1. **Feasibility: yes.** The matcher replays over `fragment_context` with no model and no live state. The
   re-implementation reproduces the live shadow log: of 743 live fires that could be lined up with a saved tuple,
   96.9% recompute to within 0.02 of the logged `valence_lean` (median difference 0.0003).
2. **The bar is not met for fire or for light band.** Fire is underpowered even by replay (the whole store holds
   209 fire edges, 179 fires, 138 usable under the primary control; the bar asks 500). Light band has the count
   (1,180) but its lean is negative, equal to the lean at moments when nothing happened, and does not repeat in
   the later period.
3. **Against D-0496:** the two numbers that kept the question open (fire +0.051, light band +0.042) do not
   survive. With time of day held fixed neither has an interval clear of zero in the as-built comparison, and
   under the paired control both turn negative. This supports D-0908 (felt recall stays a shadow log).

## What the replay gave

Tick stream: 134,257 saved experienced tuples over 89 days. Hold-out cut: 2026-11-02 11:28 UTC (70th percentile).

| Dimension | Edges | Fires | Live fires at F-5300 | Usable V2 (8+ pairs) |
|---|---|---|---|---|
| weather | 343 | 333 | 167 | 299 |
| fire | 209 | 179 | 86 | 138 |
| light_band | 2,398 | 1,494 | 523 | 1,180 |
| cat_at | 1,415 | 702 | 357 | 659 |

The review guessed replay "could give thousands of rows". It gives two to three times the live count, not
thousands, because the store itself is the limit. Thunderstorm arrival: 3 fires in the whole store.

## Leans (matched minus control, valence; interval = 95% bootstrap over days)

V0 = the as-built comparison D-0496 used. V1 = V0 with both sides kept within 2 hours of the current time of
day. V2 (primary) = time of day fixed and each matched memory paired with a non-matching memory of the same
situation-match count and nearest age.

| Dimension | V0 full | V1 full | V2 full | V2 hold-out | V2 at non-edge moments |
|---|---|---|---|---|---|
| fire | +0.009 (-0.031..+0.049) n 179 | +0.015 (-0.015..+0.043) n 173 | -0.040 (-0.101..+0.015) n 138 | n 4, no interval | -0.015 (-0.060..+0.028) n 1,488 |
| light_band | +0.015 (-0.008..+0.037) n 1,494 | +0.008 (-0.005..+0.019) n 1,493 | **-0.051 (-0.071..-0.031)** n 1,180 | +0.011 (-0.025..+0.051) n 198 | -0.045 (-0.079..-0.011) n 1,669 |
| weather | +0.001 (-0.042..+0.041) n 333 | 0.000 (-0.036..+0.033) n 321 | -0.018 (-0.051..+0.016) n 299 | +0.034 (-0.016..+0.089) n 88 | -0.026 (-0.052..+0.001) n 1,700 |
| cat_at | +0.043 (+0.015..+0.071) n 702 | +0.019 (-0.014..+0.050) n 693 | -0.017 (-0.030..-0.003) n 659 | -0.016 (-0.049..+0.019) n 192 | -0.057 (-0.098..-0.019) n 384 |

Row-bootstrap intervals (the earlier reads' method) are in the result file; they are narrower, as expected,
because fires on one day share most of their matched rows.

## Verdict against the preregistered bar

- **Fire: underpowered even by replay, and no sign of an effect.** n 138 (179 before the pairing rule), under
  the 500 the bar asks. Every version's interval includes zero. D-0496's "+0.051, suggestive" on 83 live fires
  reads +0.009 on 179 replayed fires. The hold-out has 6 fires (the hearth has read out since late October), so
  there is no later-period check at all. More live days will not fix this unless the fire is lit regularly.
- **Light band: inconclusive by the letter of the bar, and I read it as no usable effect.** The full-replay V2
  interval is clear of zero, so the "not useful" wording (both intervals include zero) is not literally met. But
  (a) the sign is negative, the opposite of the +0.042 that D-0496 noted; (b) the hold-out is +0.011 with an
  interval across zero, so it does not repeat; (c) the same computation at dark or dim moments where no edge
  occurred gives -0.045, the same size. So what V2 measures is that memories stored in dark or dim light carry
  slightly lower valence than their paired neighbours in the earlier period. That is a property of the light
  level, not of arriving in the dark, and it is gone after 2026-11-02. The positive V0 figure shrinks to +0.008
  once time of day is fixed: D-0496's caution that it "may be the clock" was right.
- **Weather (not in the bar):** zero in every version, as F-3172 and F-5300 found. By value, overcast is -0.095
  (interval -0.180..-0.005, n 67) and clear +0.055 (across zero); one of four values clearing zero at this n is
  what chance gives. Thunderstorm has 3 fires and cannot be read.
- **Cat (not in the bar):** the +0.043 in V0 (F-5300 saw +0.046) falls to +0.019 across zero with time of day
  fixed and to -0.017 under the paired control, weaker than its own placebo (-0.057). No edge effect.

So: "Useful" is met by no dimension. Fire is underpowered. Light band is formally inconclusive and in substance
a level-and-period difference, not a trigger effect.

## What this does and does not show

- The V0 comparison the three earlier reads used carries a positive bias at non-edge moments (fire +0.015,
  light band +0.023, both with intervals above zero on about 2,000 random moments each). Its control keeps the
  most recent well-matching memories and the matched side reaches further back, so part of every earlier
  "lean" was the comparison, not the trigger. This is a measurement of the method, found by the placebo.
- It does not show that a memory-driven tug on feeling is a bad idea. It shows this trigger set, matched this
  way, does not pick out memories that feel different from comparable ones.
- D-0908's revisit condition names a redesign "in which the trigger must beat its own control at match time".
  The placebo here is that test run offline, and the built trigger does not beat it.

## Limits and one defect

1. Saved tuples exist only where a fragment was stored. The replay misses edges that came and went between two
   stored fragments, and 576 of 1,319 live fires could not be lined up with a saved tuple of the same value
   within 600 s. The replay is a larger sample of the same kind of moment, not the same moments.
2. The store is read as it is today.
3. Sound triggers were left out by the preregistration (scope).
4. Pairing by match count does not force the same coordinates to match; for fire, a complement memory may come
   from another room with the same count. V2 dropped 35 fire and 313 light-band fires for having under 8 pairs.
5. Defect in my script, not rerun: when every control candidate has a match count of 0 the V0 control mean
   divides by zero (the live code would return 0). It produced `nan` in one secondary cell only (cat_at placebo
   V0). No replayed fire and no V1 or V2 number is affected.

No deviation from the preregistration.
