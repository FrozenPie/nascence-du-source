# R3 report: a fitted recall ranker on reader-labelled pairs (J-5399, D-1243 A)

Pre-registration: `R3_PREREGISTRATION.md` (written first, unchanged). Scripts: `R3_run.py`, `R3_volume.py`. Data:
`R3_pairs.jsonl`, `R3_reader_{gemma4,phi4,falcon3}.jsonl`, `R3_labelled_pairs.jsonl`, `R3_result.json`,
`R3_dimension_check.json`, `R3_volume/`.

## What was run
- 600 thoughts from the cohort (125,910 fragments), 3 candidates each (wording, hand-weighted Euclidean, tuple
  match), 1,800 pairs. No query was skipped as short or too long.
- Readers: gemma4:12b and phi4 (primary), falcon3:7b (sensitivity only). 600 of 600 replies parsed for each.
- Conditional logit fitted on the first 420 queries by time, scored on the later 180.
- Lab volume: 9,528 records, validator ok, 0 records visible to reader `du`.

## Result: not useful (pre-registered rule)
Held-out top-1 agreement with the two primary readers (chance 0.333).

| Arm | Held out | Train | Scrambled control (20 seeds) |
|---|---|---|---|
| W, wording | 0.436 | 0.430 | |
| W6, plus the Euclidean features | 0.439 | 0.445 | 0.433 |
| WL, plus features and tuple labels | 0.428 | 0.465 | 0.418 |
| W + place | 0.433 | 0.437 | 0.437 |
| W + weather | 0.436 | 0.437 | 0.430 |

| Difference, points | Mean | 95% interval |
|---|---|---|
| W6 - W | +0.3 | -5.3 to +6.1 |
| W6 - W6s | +0.6 | -4.5 to +5.9 |
| WL - W | -0.8 | -6.7 to +5.3 |
| WL - WS | +1.0 | -3.0 to +5.0 |
| W+place - W | -0.3 | -2.2 to +1.7 |
| W+weather - W | 0.0 | -2.5 to +2.5 |

The best arm (W6) is under 1.0 point above wording and under 1.0 point above its own scrambled control. Both
"not useful" conditions of the rule are met. WL gains on train and loses held out, which is what overfit looks
like. J-5106 (place and weather as single additions) shows no gain either.

## How far the result reaches
- The intervals on W6 - W and WL - W are about 6 points wide on each side. A real gain of 3 points is not excluded
  by this sample; it was not shown.
- Primary reader agreement on the best pick is kappa 0.30 (grades: Spearman 0.39). Above the 0.20 "weak" line,
  and low. On the 325 queries where the two agree (94 held out) W is 0.457, W6 0.426, WL 0.415.
- Each primary reader alone: gemma4 W 0.417, W6 0.400, WL 0.378; phi4 W 0.456, W6 0.467, WL 0.467. Neither
  clears its control.
- Sensitivity reader falcon3 alone does show WL over its scrambled control (+6.6, 2.0 to 11.0) and W+place over
  its control (+2.3, 0.6 to 4.2). WL over W for that reader is +4.4 (-1.1 to 10.0), so it does not meet the bar
  even alone. Its kappa with the primary readers is 0.19 and 0.24. It does not decide.
- All three readers prefer the wording ranker's candidate: mean grade gemma4 1.72 / 1.48 / 1.41, phi4 2.19 / 1.89 /
  1.76, falcon3 2.46 / 2.32 / 2.24 (wording / Euclidean / tuple).

## Dimension check
- `abstraction` is dead (modal share 0.988) and was dropped. `provenance` is near-constant (0.951).
- Participation ratio of the 15 features: 9.7.
- Query emotion embeddings have mean pairwise cosine 0.972, over the 0.95 warning line: `affect_match` is fed
  near-identical vectors, so this run says little about affect as a recall dimension.
- 1,696 of the 1,800 candidates are `inner_thought`.

## Deviations
- The falcon3 arm stopped at 574 of 600 on 2026-12-03 and the result file on disk had been fitted with 1 falcon3
  judgment. The last 26 calls were made on 2026-12-13 on the same port (:11440) and model name, then `fit` and
  `R3_volume.py` were rerun. The primary table is identical before and after.
- No manual read was made: the rule asks for one only against a numeric pass.

## What it means
Under this test a fitted mix of the Euclidean features and tuple labels does not pick a better memory than wording.
`euclidean_memory_plan` stays retired. Nothing was wired live. The labelled pairs are ready for R4.
