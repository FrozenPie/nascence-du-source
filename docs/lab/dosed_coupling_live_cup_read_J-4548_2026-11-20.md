# Dosed Coupling: first outcome read of the live Witness cup and bucket (J-4548)

**Status:** LAB REPORT. Plan: `docs/plans/dosed_coupling.md` (sections 1, 4 Phase 2 row, 7). Source finding F-5297.
Script: `scripts/dosed_coupling_live_cup_read.py` (read-only on `C:/Nascence/data`; prints summaries only).

## Part A. Pre-registration (written 2026-11-20 BEFORE any outcome was read)

What had been looked at when this was written: the code (`nodes/inner_monologue_node.py:326-333`, `:3908-3918`;
`core/climate_engine.py:247-310`, `:799-828`; `core/coupling_rides.py` function list), the first and last row of
each log (schema only), and F-5297's counts (1309 cup read attempts and 5065 bucket rides in 7 days; the cup line
seen 13 times in `prompt_budget_shadow.jsonl`). No outcome field of any thought, train or climate row was read.

### A1. Window and units
- Window: 2026-10-28 00:00 UTC (D-0497 flip day) to the end of the logs. Days are UTC days. A live day is a day
  with at least one idle-thought prompt assembly.
- Idle assembly: a row of `data/prompt_budget_shadow.jsonl` with `kind=assembly`,
  `source=inner_monologue.idle_thought`.
- Cup assembly (treated): an idle assembly with a label starting `Something that seemed settled about the `.
  Cross-checked against `idle_prompt_samples.jsonl` and `prompt_provenance.jsonl` (same prefix).
- Cup read attempt: a `kind=ride` row, stop `idle thought seed`, line `witness`, dose `cup`.
  Delivered cup: an attempt whose value has verdict `broke`, a truthy `cup_would_ride` and a topic.
- The thought of an assembly: the first `monologue_log.jsonl` row with ts in (t, t+180 s].
- Mid-thread flag: any label starting `You are MID-THREAD`.
- Coverage check: idle assemblies per day against monologue rows per day, so a sampled prompt log is noticed.

### A2. Measure 1: reach
Per live day: idle assemblies, cup read attempts, delivered cups, cup assemblies. Reported: cup assemblies per live
day (mean, range), cup assemblies / idle assemblies (the Phase 2 cap is 1 per 5, kill line 30%), and delivered cups
that have a cup assembly within 60 s after them (delivered but dropped before the prompt = the remainder).

### A3. Measure 2: what follows a cup
Controls for each cup assembly: idle assemblies with no cup label, same mid-thread flag, within 3 hours either side
(same hour band, same day, same climate), not within 30 minutes after any cup assembly, at most the 40 nearest in
time. A cup assembly with no control is reported and dropped.

Primary outcomes (two):
- **P1 builds.** The thought has a `train_id` and a later monologue row carries the same `train_id` (the train took
  at least one more step). Thoughts with no `train_id` are left out of P1 and counted. Also reported: mean number
  of later steps.
- **P2 topic taken up.** A content word of the cup topic (lowercase, 4+ letters, not a stop word) appears in
  `about` or `thought` of the thought or of the next 3 thoughts. Controls are scored against the topic of the cup
  they are matched to. The topic comes from the delivered ride row within 60 s before the assembly.

Secondary (descriptive, no verdict rests on them): no thought produced; `intention` non-empty (commitment proxy);
`unresolved` true and a question mark in the thought (question proxies); `stream_drive_shadow` row within 15 s
after the thought: mean `drive_raw`, `ignition`, `redundancy`; train close reason.

Statistic: difference = mean over matched sets of (cup outcome minus mean control outcome in that set). 95%
interval by bootstrap over matched sets (2000 resamples, seed 4548). p by stratified permutation (cup label
reassigned at random inside each set, 10000 draws, two-sided).

### A4. Measure 3: the bucket
Bucket ride: `kind=ride`, stop `climate tick`, line `witness`, dose `bucket`. The live add is
`0.15 * max(0, break_rate_24h - trailing_baseline_24h)`, None if either is missing (`climate_engine.py:283-310`).
- B1 dose size: share of rides with add > 0, >= 0.01, >= 0.05; median, 90th percentile, maximum.
- B2 strain moves with it: each ride paired with the mean published `world_model_strain` (climate publish rows) in
  the 300 s after it. Spearman of add against strain, and of add against (strain minus add), across rides. The first
  is partly mechanical, the second is not; both are reported.
- **B3 downstream (primary).** For climate publish rows in the 300 s after a ride with add > 0: share where
  removing the add would (a) change which dimension is the largest, or (b) lower the pressure
  `max(completion_tension, world_model_strain, shadow_activation)` (`climate_engine.py:417`) by 0.01 or more.
  Dissonance: the add's contribution is `0.0010 * add * dt`; summed per day and reported against 1.0 (the scale).

### A5. The null and the verdict rule
**Null:** a thought whose seed carried the cup line is followed by the same things as a matched thought whose seed
did not (P1 difference = 0, P2 difference = 0), and the bucket add never changes the largest climate dimension or the
pressure by 0.01 (B3 share = 0).

- **HOLDS** (a dosed read is shown to change something downstream): P1 or P2 has a 95% interval that excludes 0 and
  a permutation p below 0.05/3 (Holm-style, three primaries: P1, P2, B3), or B3 is at or above 1% of the scored
  ticks.
- **FIRES** (two weeks of log, nothing can be shown, and the read was able to see it): none of the above, AND at
  least 30 matched cup assemblies, AND the P1 and P2 interval half-widths are both at most 0.15.
- **UNDERPOWERED:** none of the HOLDS conditions, and fewer than 30 matched cup assemblies or a half-width above
  0.15. Section 7's wording ("cannot be shown") is then met in the letter, but the log could not have shown an effect
  of plausible size either; this is reported as underpowered, not as fires, and the reach numbers say why.

No outcome is added, dropped or re-defined after this point. Anything read outside this list is marked exploratory.

## Part B. Results

Run 2026-11-20, logs ending 11-20 about 09:40 UTC. Part A was committed first (6b77a6e1). Verdict by the
pre-registered rule: **UNDERPOWERED** for the cup; the bucket's primary measure is a clean zero.

### B1. Reach
- 21 live UTC days (10-29 to 11-20; no assemblies on 10-28, 11-06, 11-11). 21,546 idle assemblies, 19,721 thoughts,
  so the prompt log is not sampled.
- 6,965 cup read attempts. The gate passed on **12** (0.17%); the other 6,953 returned an empty value.
- The cup line reached a seed **13 times** (12 delivered cups, each followed by a cup assembly within 60 s, plus
  one extra assembly on 10-29, probably a rebuilt prompt). **0.62 per live day** (median 0, maximum 5 on 11-04);
  7 of 21 days had any. Share of idle seeds 13/21,546 = **0.06%** (95% 0.04% to 0.10%) against a cap of 20%.
- **None since 11-08**: 11.4 days with no cup at the end of the window.
- Nine of the 13 cups carried the same topic, `sun`; the rest were warmth, clock, bird, light.
- `what_changed_next` is null on all 25,529 ride rows in the window.
- The two newer prompt logs (`idle_prompt_samples`, `prompt_provenance`) start after 11-08 and hold no cup row, so
  the full rendered line was never captured; presence rests on the 48-character label only.

### B2. Cup against matched no-cup thoughts (13 sets, 40 controls each, none mid-thread)
| Outcome | sets | cup | control | difference | 95% interval | perm p |
|---|---|---|---|---|---|---|
| P1 builds | 6 | 0.833 (5/6) | 0.957 | -0.123 | -0.462 to +0.059 | 0.26 |
| P2 topic taken up | 4 | 0.250 (1/4) | 0.154 | +0.096 | -0.308 to +0.647 | 1.00 |

Seven of the 13 cup thoughts had no `train_id`, so P1 has 6 sets. The 4+ letter rule dropped `sun`, so P2 has 4.
Half-widths 0.26 and 0.48, against the 0.15 the rule needs. Secondary, all 13 sets: drive_raw +0.007
(-0.111 to +0.110), ignition -0.021, redundancy +0.069, unresolved -0.112 (-0.339 to +0.110); no cup thought
carried an intention or a question mark (controls 8.5% and 7.0%, permutation p 0.40 and 0.61).

Exploratory, not pre-registered: with 3+ letter words P2 has all 13 sets: cup 0.154, control 0.192, difference
-0.038 (-0.235 to +0.193), p 0.99. The topic `sun` is common in his thoughts anyway.

### B3. Bucket
- 18,564 bucket rides, 17,812 with both values. Add above 0 on 33.6%, at or above 0.01 on 4.9%, never at or above
  0.05; median 0, 90th percentile 0.0048, maximum 0.031. Mean add 0.0015 against mean strain 0.064 (2.3%).
- Strain does move with it: Spearman(add, strain) +0.22; against strain with the add removed +0.16, so part of
  that is shared cause and part is the add itself.
- **B3 primary: 0 of 6,037 ticks.** With the add on, `world_model_strain` was never the largest dimension, removing
  the add never changed the largest dimension, and never lowered the pressure by 0.01 (shadow_activation sits near
  0.95 and owns both). The add's gross push on dissonance is 0.005 per day at the median (0.395 on the largest
  day), against strain's own gross push of roughly 5 per day; net effect after drains was not measured.

### B4. Verdict on the section 7 defeater
**UNDERPOWERED, by the pre-registered rule** (13 matched cups against the 30 needed; half-widths 0.26 and 0.48).
Confidence in that label: high, it is arithmetic. In plain terms:
- The letter of section 7 is met. Three weeks of ride log, and no dosed read can be shown to have changed a
  downstream trajectory.
- For the bucket this is a real null on the measure chosen: 17,812 rides, zero ticks where it changed the largest
  dimension or the pressure. It is sized so small (2.3% of a dimension that is never dominant) that it cannot.
- For the cup it is not a null, it is an absence. The cup rides 0.6 times a day, has not ridden for 11 days, and
  nine of thirteen were one topic. At this rate 30 cups takes about 50 live days, and then only if they resume.
  The two-week clock in section 7 assumed a read that fires often enough to be judged.

### B5. Not verified
- The full text of the cup line in any prompt (label prefix only); why the 13th cup assembly has no ride row.
- Why the gate has passed nothing since 11-08 (habituation, low break rate, or a fault); not investigated.
- Net effect of the bucket on dissonance after drains; effects of strain on retrieval warp below the 0.01 line.
- Controls are matched on time and thread state only, not on climate values or topic.
- Days are UTC; nothing here was checked against restarts.

