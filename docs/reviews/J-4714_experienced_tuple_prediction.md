# J-4714: does the experienced tuple at t predict the tuple at t+1? (I-0189 premise)

Verdict under the pre-registered bar (`J-4714_experienced_tuple_prediction_prereg.md`): **FAILS**. 0 of 10 coordinates have signal.
Script `J-4714_tuple_predict.py`, raw numbers `J-4714_tuple_predict_results.json`. Offline, scratch copy of `data/geometry_tuples.jsonl`, no Du data written, no model server used.

Population: 80,492 idle non-stamp rows (13,468 stamp rows dropped per D-0688), 78,573 consecutive pairs with dt <= 300 s (median gap 42 s), chronological 70/30 split (23,572 test pairs).

| coordinate | persistence | clock-only | model (full tuple + hour) | model minus best baseline | changes in test |
|---|---|---|---|---|---|
| place | .979 | .331 | .971 | -0.8pp | 2.1% |
| standpoint | .974 | .350 | .332 | -64pp | 2.6% |
| weather | .998 | .686 | .336 | -66pp | 0.2% |
| light_band | .980 | .455 | .949 | -3.0pp | 2.0% |
| warmth | .975 | .085 | .209 | -77pp | 2.5% |
| fire (study only) | .992 | .757 | .977 | -1.4pp | 0.8% |
| tide (shore only) | .993 | .746 | .949 | -4.3pp | 0.7% |
| valence tercile | .950 | .412 | .941 | -1.0pp | 5.0% |
| arousal tercile | .978 | .654 | .978 | -0.02pp | 2.2% |
| sound count | .987 | .864 | .970 | -1.7pp | 1.3% |

What it says:
- At this cadence persistence is already 95 to 99.8% on every coordinate. The experienced tuple barely changes between idle rows 42 s apart, so there is very little left to predict (0.2% to 5% of pairs change).
- The model never beats persistence. On the pairs that do change, it finds the new value for 0% to 9% of them, and when it predicts a change it is right 0% to 13% of the time. No transition signal at this grain.
- Three coordinates (standpoint, weather, warmth) collapse for the model, far below persistence. Cause not isolated: probable train/test drift (values and distributions in the last 30% differ from the first 70%) with a classifier that does not copy the input value. This is a weakness of the chosen model, not evidence of signal; persistence is the strong baseline either way, and the pre-registered bar was not met.
- Not tested: longer horizons (t to t+N minutes), the transitions themselves under a model built to predict changes (hazard model), sources other than idle, and the actual thought text as a predictor. The verdict is for next-idle-row prediction from the experienced tuple's own coordinates.

Deviation from prereg: HistGradientBoosting was run with `early_stopping=False` after the default crashed on rare classes (a mechanical fix, made before any results).
Implication for I-0189: a predictive-model node on next-row tuple prediction has no signal to stand on at this grain; any case for it would have to come from longer horizons or transition (change) prediction, not from this measurement.
