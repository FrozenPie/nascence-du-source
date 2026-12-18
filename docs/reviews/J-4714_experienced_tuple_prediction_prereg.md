# J-4714 pre-registration: does the experienced tuple at t predict the tuple at t+1?

Written before the analysis was run (2026-11-27). Script: `docs/reviews/J-4714_tuple_predict.py`. Data: scratch copy of
`data/geometry_tuples.jsonl` (read-only copy, live store untouched). I-0189 / F-5490 premise check.

## Population
- Rows with `source == "idle"` and no `stamp` field (D-0688: stamp rows dropped; idle row is canonical), de-duplicated by `ts`, sorted by `ts`.
- Pairs (t, t+1) of consecutive rows with 0 < dt <= 300 s (shape of the gap distribution looked at first: median 42 s, p95 176 s; outcomes not looked at).
- Chronological split: first 70% of pairs train, last 30% test. No shuffling.

## Experienced coordinates (rules of core/experienced_tuple.py re-applied to the stored rows, absence is a value "none")
place, standpoint, weather, light_band, warmth (as stored, categorical), fire (only when place is study), tide (only when place is shore),
valence tercile, arousal tercile (terciles fitted on train), sound count (0, 1-2, 3+).

## Predictors of coordinate k at t+1
- P persistence: value at t.
- C clock-only: most common value of coordinate k in train at the same UTC hour as t+1.
- M model: one-vs-rest-free multinomial HistGradientBoostingClassifier on the whole tuple at t (one-hot) plus hour sin/cos, trained on train pairs.
  (M is deliberately given persistence information, it sees the value at t, so beating P means it adds transition knowledge.)

## Metrics
- Test accuracy per coordinate for P, C, M.
- Change-subset: test pairs where the coordinate at t+1 differs from t. Report M recall of the new value, and share of M predictions that predict a change and are right.
- Day-block bootstrap (blocks = UTC day, 1000 resamples) of acc(M) - max(acc(P), acc(C)).

## Bar
A coordinate HAS SIGNAL if acc(M) - max(acc(P), acc(C)) >= 1.0 percentage point AND the bootstrap 95% lower bound > 0.
The premise (a predictive node has a signal to stand on) HOLDS if at least 3 coordinates have signal AND at least one of them is a
coordinate where persistence accuracy is below 95%. PARTIAL if 1-2 coordinates pass. FAILS if none pass.
Caveat registered in advance: where persistence is near ceiling, any gain is small in absolute terms; gains there are reported but a
coordinate with P >= 99% cannot count toward the "below 95%" requirement.
