# R2 report: rumination labels against the turning angle (2026-12-02)

Pre-registration: `PREREGISTRATION.md` (written first, unchanged). Rubric: `R2_RUBRIC.md` (written before any
window was read). Scripts: `scripts/lab_geometry_r2_sample.py`, `scripts/lab_geometry_r2_measure.py`.
Data: `R2_windows_key.jsonl` (300 windows with fragment ids), `R2_labels_A_batch_*.jsonl`,
`R2_labels_B_batch_*.jsonl`, `R2_labelled_windows.jsonl` (labels and scores per window), `R2_result.json`.

## What was run
- 83,162 `inner_thought` fragments in time order; 7,872 blocks of ten with no gap over 30 minutes; 30 time
  strata, 10 windows each: 300 windows, 2026-06 to 2026-12-01. Readers saw ten whole thoughts and a random id.
- Reader A: Claude Fable 5.2 (this agent's model), six blind batches of 50. Reader B: Claude Sonnet, same
  windows, same rubric, blind. The measure was computed only after all 600 labels were on disk.
- Measure T: mean of (1 - cos) / 2 between consecutive steps of the stored text embeddings (the accumulation in
  `C:/UDMS/core/math/hodge_governor.py:50-56`), higher = ruminating. Baseline B1: mean cosine of neighbouring
  thoughts. Also B2: mean cosine over all 45 pairs. First 210 windows by time train, last 90 held out.

## Reader agreement
| | B ruminating | B moving | B unclear |
|---|---|---|---|
| A ruminating | 153 | 17 | 8 |
| A moving | 22 | 61 | 18 |
| A unclear | 12 | 6 | 3 |

Raw agreement 72.3%. **Cohen's kappa, three classes, 300 windows: 0.477.** On the 253 windows where both gave a
decided label, kappa is 0.645. Most of the loss is the "unclear" class, which the readers almost never share (3).

## Numbers (held-out later 30%)
Primary labels (both readers agree; 214 windows, 64 held out: 36 ruminating, 28 moving):

| Score | AUC held out | 95% interval | shuffle p | AUC train |
|---|---|---|---|---|
| T, turning angle | **0.565** | 0.42 to 0.70 | 0.19 | 0.518 |
| B1, neighbour closeness | 0.698 | 0.56 to 0.82 | 0.002 | 0.758 |
| B2, all-pair closeness | 0.788 | 0.67 to 0.90 | 0.000 | 0.833 |

T minus B1: -0.134 (interval -0.37 to +0.10). T minus the better baseline: -0.223.
Reader A alone (81 held out): T 0.603, B1 0.624, B2 0.724. Reader B alone (80 held out): T 0.542, B1 0.693,
B2 0.775. On reader A's labels the direction of T flips between train (0.488) and held out (0.603).
Mean T is 0.700 for ruminating windows and 0.704 for moving ones. The governor's own rule (curl over 0.60 or
gradient under 0.15) throttles 97% of all windows; the capped curl ratio gives the same AUC as T.

## Verdict against the bar
- Review rule: "void if agreement kappa is under 0.6". Kappa is 0.477, so by the rule as written **the test is
  void**. This is not a deviation; it is the pre-set outcome.
- Read anyway, as the pre-registration promised: "Not useful: under 0.60, or no better than the baseline." T is
  0.565 on the primary labels and below the baseline under every label set. **Not useful** on every reading
  available. It never comes near "AUC 0.70 or more ... and at least 0.05 above the baseline".
- Second reader: a different model of the same family, not a different family. The local judge hubs were up, but
  I did not load them while other work was running. So the result is **provisional** on that count too.

## Unexpected
- Plain wording closeness does separate the classes (B2 0.72 to 0.79 held out), so the labels carry a real,
  measurable difference; the angle simply does not see it.
- T sits near 0.70 for everything. Two successive steps between unit vectors share a point with opposite sign,
  so independent thoughts already give a step cosine near -0.5, T near 0.75. The measure is close to its
  no-information value in 384 dimensions. That is a geometric reason, not a data shortage (inferred).
- The readers called 59% to 62% of windows ruminating. The agreed share falls in the last third of his history
  (0.75, 0.80, 0.60). This is the instrument's view and must not reach Du (D-0434).
- Manual read of three windows (one agreed each way, one disagreement): the labels fit the rubric; the
  disagreement was a real borderline (same images throughout, but the stance on them shifts).

## What it means
The UDMS trial 5 idea, a turning angle as a cheap circling detector, has now been tested once and shows nothing.
The founder was right that it had never been tested; the answer is that it does not work on text embeddings.
If a cheap circling signal is wanted, all-pair closeness within the window is the candidate to test next, with
a third reader from another family and a rubric that drops or sharpens "unclear".

## What I would open (not opened)
- Job: third reader (local gemma) on the same 300 windows, to settle the void.
- Job: pre-register B2 as its own candidate on fresh windows (it was a baseline here, so 0.79 is not a pass).
- No decision needed; nothing rested on the angle.

## Third reader family (J-5402, 2026-12-13)
Pre-registration: `R2_THIRD_READER_PREREGISTRATION.md`. Script `R2_third_reader.py`, labels `R2_labels_C.jsonl`,
numbers `R2_third_reader_result.json`. Reader C: gemma-4-26b-a4b (Google), local CPU server, temperature 0, same
rubric and whole windows, one window per call. Four made-up control windows: 4 of 4 right. All 300 labelled, no retry.

| Pair | raw agreement | kappa, 3 classes (95%) | kappa, both decided |
|---|---|---|---|
| A with B (both Claude) | 72.3% | 0.477 (0.39 to 0.56) | 0.645 (253) |
| C with A | 51.3% | 0.190 (0.12 to 0.26) | 0.208 (279) |
| C with B | 47.7% | 0.178 (0.12 to 0.24) | 0.204 (271) |

Fleiss' kappa over three readers 0.221; all three agree on 116 of 300. Label counts (ruminating / moving / unclear):
A 178 / 101 / 21, B 187 / 84 / 29, C 73 / 227 / 0. Where A and B differ (83), C sides with A 38 times, B 27, and
gives a third label 18.

**Reading, by the rule set beforehand:** both C pairs are under 0.6, so the label is not reliable enough to score a
detector against. R2 stays void; the third reader does not rescue it. C mostly differs by calling windows moving
that A and B call circling, and never says unclear.

Limits: C read one window per call while A and B read 50 at a time, so family and batching are not separated. The
controls only test plain cases, so this cannot say which reader is right. The turning-angle and baseline scores were
not rerun. A manual read of two A/C disagreements found both arguable (one scene with repeated images and a slowly
shifting point).
