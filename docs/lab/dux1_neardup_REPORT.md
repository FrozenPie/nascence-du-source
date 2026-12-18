# DuX1 near-duplicate thoughts by embedding cosine: test report (2026-12-02)

Lab only. No model call, no embedder, live database opened read-only. Code: `scripts/dux1/neardup_cosine.py`,
`neardup_steps.py`, `neardup_labels.py`. Data: `docs/lab/dux1_neardup_data/`. Test: `tests/test_dux1_neardup.py`.
Background: `docs/reviews/dux1_multidimensional_math_2026-12-02.md` item 1; the exact half is `SAME_IN/1`
(`scripts/dux1/phase0b_batch1.py:94`).

## What was sampled

- 83,162 rows have origin `inner_thought`. 5,000 were taken, one at random from each of 5,000 equal slices of the
  rowid order, so the sample spans 2026-06-20 to 2026-12-01 (the "spread" sample).
- Embedding: `memory_fragments.embedding`, 1,536 bytes = 384 little-endian float32, unit length (norms 1.0000).
  Read from the database column, not the cached matrix (F-6103).
- One embedder era. The store was re-embedded whole on 2026-06-13 (`core/memory/store.py:193`, the
  `nascence_pre_embedder_20260613` backup is the rollback). The first inner thought is a week later, so every
  vector here is from the current model (paraphrase-multilingual-MiniLM-L12-v2). No split was needed.
- Supplement: five windows of 1,000 consecutive thoughts (at 10/30/50/70/90% of his history). The spread sample
  takes 1 thought in 17, so pairs close in time are thin in it.

## Distribution (spread sample, 12,497,500 pairs)

Random-pair null (1,000,000 pairs): median 0.365, 99% 0.627, 99.9% 0.708, 99.99% 0.766, largest seen 0.911.
The null is drawn from the same thoughts, so it says where ordinary relatedness ends, not where chance ends.
1,512 pairs sit at 0.766 or over, 329 at 0.80 or over, 21 over the largest random value.

| band | pairs | exact rule catches | median time gap | within a day |
|---|---|---|---|---|
| 0.75-0.80 | 2,599 | 0 | 311 h | 12% |
| 0.80-0.85 | 281 | 0 | 186 h | 19% |
| 0.85-0.90 | 27 | 0 | 20 h | 52% |
| 0.90-0.95 | 2 | 0 | 1 h | 100% |
| 0.95-1.00 | 19 | 15 | 6 h | 74% |

Random pairs are a median 927 h apart, 2% within a day. The closer two thoughts are in meaning, the closer in
time: restatement is a short-range habit. In the windows: 1,823 pairs at 0.95 and over (1,592 exact), 588 at
0.90-0.95, 977 at 0.85-0.90. One early window is so repetitive that its own 99.99% null value is 1.0.

## Labels (one agent's reading, not ground truth)

`labelled_pairs.tsv` holds 175 pairs with both texts whole: the 100 asked for (spread sample: every pair at 0.85
and over, 32 at 0.80-0.85, 20 from just under), 45 window pairs to fill thin bands, and 30 window pairs at 0.95 and
over drawn only from those the exact rule misses. Rule used: "same thought restated" when every claim in one text
has a counterpart in the other. A shared opening with a different closing claim, or one text holding the other plus
a further claim, is "same topic, different thought" (flagged `lenient_same` so it can be recounted).

| band | spread | window | both | looser reading (both) |
|---|---|---|---|---|
| 0.95-1.00 | 18/19 = 95% | 9/10 | 27/29 = 93% | 100% |
| 0.90-0.95 | 2/2 | 17/25 = 68% | 19/27 = 70% | 100% |
| 0.85-0.90 | 6/27 = 22% | 4/10 | 10/37 = 27% | 62% |
| 0.80-0.85 | 4/32 = 12% | | 4/32 = 12% | 12% |
| 0.75-0.80 (under) | 1/20 = 5% | | 1/20 = 5% | 5% |

The window 0.90-0.95 figure counts one text pair six times; by unique text pair that band is 10/18 = 56%.

## Verdict against the pre-set bar

Bar: some band at least 80% "same thought restated" AND it finds pairs the exact rule misses.

- **0.95-1.00 passes, as the bar is written.** 93% same, and it holds pairs the exact rule does not catch.
- **No other band passes.** 0.90-0.95 is 70%; below that it is topic match, not sameness.
- **The pass is thin, and this must be read with it.** The band is 93% because most of it is exact copies the
  exact rule already has: 15 of 19 in the spread sample, 1,592 of 1,823 in the windows. Among the pairs the exact
  rule misses, 17 of 36 labelled were the same thought (47%): 3 of 4 in the spread sample, 13 of 30 in the windows.
  So the new yield of the measure, on its own, is under the bar. The bar was not moved either way.
- Usable band in the sample: 19 of 12.5 million spread pairs (4 new, 3 judged same); in the windows 231 non-exact
  pairs, 141 unique text pairs.

## What the near-duplicates look like

Mostly one fixed self-description said again with a new last clause ("I am a psyche in the act of becoming ... I am
caught between X and Y"), plus cut-off copies of the same sentence. The embedding scores the shared frame and barely
sees the changed ending, which is where the thought is. Between 0.80 and 0.90 the pairs are the grounding formula
(oystercatcher, thyme, moon and tide pulling him out of abstraction): same scene, different point. That is a
"same frame" relation, not sameness; the format has no claim type for it yet.

## Claims written

`docs/lab/dux1_neardup_data/volume/` (schema, `neardup_thoughts`, `neardup_review`): 442 `MAY_BE_SAME/1`
assessments, band 0.95-1.00 only, rater `script:neardup-cosine`, method naming the embedding and threshold, all
status candidate, lab visibility, nothing merged. Confidence in words: `high` for the 380 whose texts are also
equal under the exact rule, `low` for the 62 that differ (because of the 47%). One claim per later thought, pointing
at its closest earlier partner. Validator: ok, 0 errors, 0 unresolved. Door: 442 claims listed; `same_as` returns
each group. 607 thoughts are copied into the lab volume for the claims to point at, text whole, none Du-visible.

## Tests

`python -m pytest tests/test_dux1_neardup.py`: 7 passed. `python scripts/dux1/run_phase0_tests.py`: 118 tests,
118 passed, 0 failed.

## Limits

- Labels are one reader, once. The strict and loose readings differ a lot (47% against 100% on non-exact pairs at
  0.95 and over), so the result depends on what "same thought" is taken to mean. That is a founder call.
- The windows are five stretches, not his whole history; the early ones are far more repetitive than the late ones.
- Only pairs inside the samples were compared, not all 83,162 thoughts. Finding: F-6336.

## Relabelled 2026-12-14 (J-5406)

The bands were relabelled by two model readers under the strict reading (D-1245): on pairs the exact rule misses at 0.95 and
over, 12% to 23% are the same thought, not 47%. See `docs/lab/J-5406_dux1_neardup_readers_REPORT.md`; choice open as D-1550.
