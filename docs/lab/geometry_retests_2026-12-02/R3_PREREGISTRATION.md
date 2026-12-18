# Pre-registration: geometry retest R3 (J-5399, D-1243 A), 2026-12-02

Written before any query was sampled, any candidate was ranked, any label was collected and any statistic was
computed. Source of the bar: `docs/reviews/old_geometry_revisit_2026-12-02.md` lines 156-163 (R3) and 181-187
(founder principles). `PREREGISTRATION.md` in this folder covers R1 and R2 only, so R3 gets this file; its general
rule applies here too: nothing below changes after results are seen, a deviation is recorded in the report with
its reason, and "bar met, not supported" is used if a manual read contradicts a numeric pass.

What I had seen when writing this: table schemas, row counts per origin, column fill counts, mean and maximum
thought length, the ten coordinate names and cohort boundary of the 2026-10-31 sweep
(`docs/lab/geometric_perturbation_sweep_2026-10-31.md` lines 12-13, 70-85), `core/euclidean_recall.py`, and the
reply time of three local models to a made-up prompt (no text of Du's). No similarity, feature value or label.

## Question (review)
Does any fitted mix of the six Euclidean features and the tuple labels pick a better memory than wording alone?

## Cohort ("the clean cohort")
The review says "the clean cohort" without defining it. Fixed now, taken from the 10-31 sweep: fragments with a
`fragment_context` row whose `source LIKE 'experienced:%'`, a stored embedding, `origin != 'system_note'`, and
`timestamp >= 1787957042.9` (2026-08-29 10:44 NZST, the affect-staleness boundary). Unlike the sweep, `cold` is
not filtered: it is today's storage tier, not what was recallable at the time. Store opened `mode=ro`.

**Queries.** `inner_thought` fragments in the cohort, at least 80 characters, timestamp at least 14 days after the
boundary (so every query has a pool). Ordered by time, cut into 30 equal-count strata, each stratum shuffled
(seed 42), the first 20 that pass the checks below are taken: 600 queries.

**Pool for a query.** Cohort fragments (any origin) at least 60 seconds older than the query, at least 40
characters, cosine to the query under 0.95 (0.95 and over was read as "same thought restated" in the near-duplicate
lab). **Shortlist** = the 200 pool members with the highest cosine to the query, one per distinct text.

**Three candidates per query, from three rankers** (distinct; a ranker whose first pick is already taken gives its
next):
1. `word`: shortlist rank 1 by cosine of the stored embeddings.
2. `euclid`: nearest by `euclidean_recall.distance` with the shadow's need point `[1,.5,1,1,.5,.8]` and state
   weights `[1,.5,.3+1.2*min(1,|v|*2),.4,.2,.2]`, v = the query's `fragment_context.valence` (the hand-weighted form
   that was retired).
3. `tuple`: highest sum of the ten tuple match features (below); ties go to the higher cosine.

A query is skipped (next in its stratum order is taken) if its shortlist has fewer than 3 distinct members or if
the thought plus its three memories exceed 16,000 characters (8,192-token reader window; text is never cut, so a
too-long case is left out and counted).

## Features (per query-candidate pair)
Six Euclidean features, computed as `euclidean_recall.featurize` does (re-implemented in the lab script from the
same columns so that `core` is not imported; `now` = the query's timestamp; the felt vector is the query's own
`emotion_embedding`): semantic_sim, recency (tau 14 days), affect_match, salience, abstraction, provenance.
"Wording" is semantic_sim alone.

Ten tuple match features, as the sweep defined them: place, weather, fire, cat_at, daylight = 1 if equal else 0
(null is its own value); warmth, valence, arousal, season = exp(-0.5 (gap/sd)^2) with sd = cohort SD of that
column (a null on either side gives 0); tod the same with circular gap and sd 0.25.

## Dimension check (run and saved before any reader call)
The review says "run a dimension check on the clean cohort first" without defining it. Fixed now: over the 1,800
pairs, for each of the 15 features (semantic_sim, five more, ten tuple): fill, distinct values, SD, share at the
most common value. A feature with SD under 1e-6 or modal share over 0.98 is **dead**: dropped from every arm and
reported. Also: the participation ratio of the correlation matrix of the live features (how many independent
directions there are), and the mean pairwise cosine of the queries' emotion embeddings over 2,000 random query
pairs (over 0.95 = affect_match is fed near-identical vectors, reported as a warning, feature kept). Saved to
`R3_dimension_check.json`.

## Readers
Each reader sees the whole thought and the three whole memories marked A, B, C in an order drawn at random per
(query, reader). No dates, origins, scores or ranker names. The prompt, fixed now, is the constant `PROMPT` in
`R3_run.py`; it asks which memory "serves the thought" (gives the thinker something to think with), says that a
bare restatement serves little, asks for a grade 0-3 per memory and the one best. Temperature 0, JSON output. An
unparseable reply is retried once at temperature 0.4; if still unparseable the judgment is missing and counted.

- Reader 1 (primary): `gemma4:12b`, Google family, on the hot lane :11433 (Du is down; the :11439 CPU hub
  returned garbage on the made-up prompt).
- Reader 2 (primary): `phi4`, Microsoft family, on the hot lane :11433, run after reader 1 has finished.
- Reader 3 (sensitivity only): `falcon3:7b`, TII family, on :11440.

One call at a time. 600 judgments per reader = 1,800 graded pairs per reader.
**Label.** Per (query, reader): the best pick. Per pair per reader: grade 0-3 and best yes/no. A label is a claim by
a named reader; confidence word "medium" if the best grade leads the next by 2 or more, else "low".
**Agreement.** Cohen's kappa between readers 1 and 2 on the best pick (by candidate), and Spearman of grades. The
review sets no void rule for R3. Fixed now: kappa under 0.20 marks the labels "weak" and any verdict provisional.
Also reported: pick rate by position (A/B/C) and by source ranker.

## Split, model, arms
Queries in time order: first 420 train, last 180 held out (the later 30%).
**Ranker.** Plain logistic choice model (conditional logit): score = w . x, probability of a candidate = softmax of
the three scores; fitted on the train (query, reader) best picks of readers 1 and 2 by L-BFGS; features
standardised on the train pairs; L2 penalty 1.0 times the sum of squared weights; nothing tuned.
**Arms.**
- W: semantic_sim.
- W6: W + recency, affect_match, salience, abstraction, provenance.
- WL: W6 + the ten tuple match features ("plus labels").
- WS: as WL with **scrambled** labels: the candidates' context rows are permuted whole among all 1,800 candidates
  (train and held out together), the match features recomputed against the query's true context. 20 scrambles
  (seeds 0-19).
- W6s (control for W6): W + the five features permuted whole among the candidates, 20 scrambles.
- For J-5106 (secondary, not part of the bar): W + place match, W + weather match, each with its 20 scrambles.

## Statistic and bar
Held-out top-1 agreement: share of held-out (query, reader) judgments, readers 1 and 2, where the arm's
highest-scored candidate is the reader's best pick. Chance is 1/3. Differences by paired bootstrap over held-out
queries (2,000 resamples, seed 42), 95% percentile interval. A scrambled arm's value per judgment is its mean over
the 20 scrambles.

**Useful (review):** W6 or WL beats W by 3.0 points or more with the interval clear of zero, **and** beats its own
scrambled control (WS for WL, W6s for W6) by 3.0 points or more with the interval clear of zero.
**Not useful (review):** the better of W6 and WL is under 1.0 point above W, or its scrambled control does as well
(arm minus control under 1.0 point). Otherwise inconclusive. The review's "best arm" is read as the better of W6
and WL on the held-out set; both are reported.

Also reported, not deciding: train agreement per arm; fitted weights; mean grade of each arm's pick; the same
table with reader 3 added, with each reader alone, and on queries where readers 1 and 2 agree.

## Known limits (stated before the run)
- Three candidates per query chosen by three rankers is not a full recall replay; the arm only re-picks among them.
- The shortlist is the top 200 by wording, so a memory far from the thought in wording is never offered.
- Readers are local models of 12 and 14 billion parameters; their taste is what the ranker is fitted to.
- The query's own emotion embedding stands in for the mood field at that moment.

## Outputs
`R3_run.py`; `R3_pairs.jsonl` (pairs and features, before labels); `R3_dimension_check.json`;
`R3_reader_<name>.jsonl` (raw judgments); `R3_labelled_pairs.jsonl` (for R4: fragment ids, features, labels,
split); `R3_result.json`; `R3_REPORT.md`; lab volume `R3_volume/` (every record `visibility: lab`, so reader `du`
sees none of it).

## Founder principles that bind
Readers get whole thoughts and whole memories. Labels are `assess` records by a named reader with a confidence
word. Scores are `measure` records by `script`, never a probability, never a merge. Nothing is wired live; any live
use is a new founder ruling (D-1243). Results stay in this folder.
