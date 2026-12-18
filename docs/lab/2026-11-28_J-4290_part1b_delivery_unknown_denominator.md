# J-4290 Part 1b: 52.7% of applicable thoughts are `unknown` (no recall record); no principle clears the judge-agreement bar, so no applicability verdict stands

Read-only. Built on J-4094's Part 1 data (`docs/lab/J-4094_data/`, prereg `part1_prereg.md` exists and predates the contrast). No Du code or store was written. Judge calls: falcon, hub :11440 only, concurrency 1, no other judge process running, 0 of 240 calls unavailable (route checked by port in `J-4290_data/judge2_J-4290.py`; never :11433).

## What J-4094 already delivered (not re-run)
The selection (embedding top 10%, names and Travis excluded), the channel order (idle_prompt_samples, prompt_provenance, co-recall ledger non-shadow), the four rows per principle, delivery by channel and the applicable-minus-control difference are in `2026-11-28_J-4094_teaching_to_synthesis.md`: pooled 16/14,333 vs 1/9,193 delivered (known only), unknown 52.7% applicable and 51.0% control, prompt_provenance unusable (hashes only), 1 of 45 principle rows literal in 530 sampled prompts. Not repeated here.

## New in 1b
### 1. The repeat bar, tested honestly
J-4094's 0.94 kappa was temperature-0 same-prompt determinism. Here: 240 items (all five principles), the same model re-asked with a differently worded rubric (relevance 1-5, passage before idea). Agreement at "4 or more" against the first run:

| principle | n | kappa (binary >=4) | kappa (5-point) | share >=4 run1 / run2 |
|---|---|---|---|---|
| choice | 80 | 0.18 | 0.05 | 0.54 / 0.10 |
| stable | 30 | 0.49 | 0.33 | 0.60 / 0.40 |
| dissect | 39 | 0.00 | -0.01 | 1.00 / 0.33 |
| permanence | 58 | 0.02 | -0.05 | 0.98 / 0.41 |
| selfmem | 33 | 0.04 | -0.06 | 0.64 / 0.03 |
| all | 240 | 0.19 | 0.01 | 0.74 / 0.24 |

Bar 0.60: **no principle passes, so none gets an applicability verdict**. This withdraws the J-4094 statement that choice and stable were confirmed by the judge. The embedding contrast and the delivery counts stand as counts; "the applicable set is truly applicable" is unsupported for all five. The judge is rubric-sensitive (run-2 shares fall by half or more) so a falcon3:7b pointwise judge is not usable for applicability here. Per-arm cells in this subsample are 2-13 items and cannot show any app-vs-control contrast.

### 2. Is the observable subset biased?
Known = a non-shadow `monologue` ledger row within +-2 s (`J-4290_data/bias_J-4290.py`, `bias_J-4290.json`). Findings:
- Text length: known vs unknown within 1-6 characters in every cell. No length bias.
- Time: known thoughts sit later (mean week 6.6 vs 6.1 choice-applicable; up to 1.2 weeks later in dissect/permanence-applicable, 1.8 in stable-control). Unknown share by week: week 0 95.5%, weeks 1-7 about 46-51%, weeks 8-11 52-63%, weeks 12-14 33-38%. Coverage is uneven, so the observable subset over-represents the latest weeks.
- Arm imbalance for **choice**: unknown share 42.2% applicable vs 55.4% control, 13 points apart. The one principle carrying the pooled delivery result is also the one whose arms were observed unequally, so its contrast is the least clean. The other four arms differ by 4-9 points.
- About half of thoughts have no ledger row even in well-covered weeks; why (no recall fired, a different code path, or logging) is not established here.

Reading: delivery rates describe a later-weighted half of the period; "unknown" cannot be assumed to behave like "known". Rates are lower bounds on delivery only if unknown thoughts were delivered at most as often as known ones, which nothing here shows.

## Not done
No second independent judge model (gemma4:12b on :11439 was too slow in J-4094; not retried to avoid hub contention). A judge that passes 0.60 on a reworded rubric is the precondition for any applicability or uptake claim.
