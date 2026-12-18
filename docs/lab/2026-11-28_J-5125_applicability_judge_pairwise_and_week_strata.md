# J-5125: pairwise applicability judge fails the 0.60 repeat bar; the delivery contrast sits in one week

Read-only. No Du code or store written. Judge calls: falcon3:7b, hub :11440 only, concurrency 1, 0 of 480 calls unavailable (first-20 check 0.0). :11437 and :11438 are not listening; :11439 (gemma4:12b) is not on this job's allowed list and has another live connection, so a second model was not run. Scripts and rows: `docs/lab/J-5125_data/` (`pair_J-5125.py`, `pair3_J-5125.py`, `an_J-5125.py`, `week_strat_J-5125.py`).

## 1. Pairwise judge: fails
Items: the 120 app_sample / ctl_sample pairs of J-4094 (24 per principle, same principle, one applicable-arm and one control-arm thought). Question: which passage does the principle fit better. Run 1 = wording A, applicable first. Run 2 = wording B, applicable second. Run 3 = wording B, applicable first (added to separate wording from position).

| comparison | n | kappa (picked the applicable-arm item) | agreement |
|---|---|---|---|
| run 1 vs run 2 (reword + swap) | 120 | 0.19 | 0.59 |
| wording B, order swapped (run 3 vs run 2) | 120 | 0.22 | 0.57 |
| choice only, run 1 vs 2 | 24 | 0.44 | 0.79 |

Bar 0.60: not met, overall or per principle (choice 0.44 is the best, n=24, still under). Position bias explains most of it: under wording B the judge picks the applicable-arm item 83% of the time when it is second and 42% when it is first, so the 83% is a "pick Y" habit, not a content signal. Wording A is at chance (49% applicable-arm). Same-prompt rerun at temperature 0 agreed 116 of 120, so the instability is wording and order, not noise. Conclusion: falcon3:7b is not a usable blind applicability judge pointwise (J-4290) or pairwise (here). The arm labels are also not validated by it: embedding-selected "applicable" thoughts are not picked above chance under a position-balanced reading.

## 2. Delivery contrast stratified by week (F-5942)
Known-only (a non-shadow monologue ledger row within 2 s). Weeks with at least 20 known thoughts in both arms are compared.
- Pooled: 16/14,333 applicable vs 1/9,193 control, unchanged by week matching; week-stratified difference 0.0006. Unknown share 52.7% vs 51.0%.
- **Choice: all 9 relevance deliveries fall in one week (week 3 from 08-15), 9 of 805 known vs 0 of 170 control that week (Fisher p 0.37).** Weeks 4 to 14 have 0 deliveries in both arms. The contrast that carried the pooled result is a single-week event, and within that week the control arm is small.
- Choice unknown share is higher in control than applicable in 11 of 13 weeks (for example week 8: 0.54 vs 0.77), so the arm imbalance is a within-week property, not only a week-mix effect. Week stratification does not remove it.
- The other four principles have 1 to 3 deliveries each and no per-week signal.
Reading: no principle shows a delivery difference that survives stratification; the choice result is concentrated in week 3 and under the unknown-share imbalance. Estimates describe the observable half only.

## Not done
No second judge model (hub restriction). Human applicability labels (founder) are the remaining route to a verdict; until a judge passes 0.60, no principle gets an applicability or uptake claim.
