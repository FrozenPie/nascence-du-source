# Pre-registration: geometry retests R1 and R2 (2026-12-02)

Written before any statistic was computed. Source of the bars: `docs/reviews/old_geometry_revisit_2026-12-02.md`
lines 143-154 (R1, R2). What I had seen when writing this: file sizes, table schemas, row counts per ledger
source, column fill counts, thought length and gap statistics, and two ledger tail rows. No label agreement, no
similarity, no angle had been computed.

Nothing here changes after results are seen. A deviation is recorded in the report with its reason, and the result
is given under both rules where possible. "Bar met, not supported" is used if a manual read contradicts a numeric
pass.

## R1. Co-evocation against a query-matched null

**Question (review):** do co-recalled memories share situation labels more than other memories equally close to
the query?

**Data.** `data/co_recall_ledger.jsonl` (streamed), rows with `n_ids >= 2`, source not ending `_shadow` (same rule
as F-0651's script). Per-fragment situation labels from `fragment_context`, embeddings from
`memory_fragments.embedding` (stored column, read-only). Eligible pool: fragments with a context row and an
embedding. Event kept if all ids are in the pool (after removing duplicate ids, still 2 or more).

**Sample.** If more than 20,000 events qualify, a uniform random sample of 20,000 (seed 42). Per-source counts
and results are reported for every source with 200 or more sampled events.

**Statistic (same as F-0651).** Nine fields: place, weather, fire, light_band, standpoint, cat_at, held (as a
set), sounds (as a set), affect quadrant (valence and arousal cut at 0.5). coherence(a, b) = agreeing fields /
fields filled in both; undefined if fewer than 2 are filled in both. Event score = mean coherence over its pairs.
Observed = unweighted mean of event scores.

**Query.** The ledger does not store the query text. Proxy, fixed now: Q1 = the latest `inner_thought` fragment
with timestamp at least 1 second before the event `ts` and not among the event ids, no older than 30 minutes
(event dropped if none). Sensitivity: Q2 = the inner_thought before Q1 (covers the case where Q1 was written
from the recall instead of driving it). Q1 is primary. This is a known limit: for some sources the true query is
a memory or a seed, not a thought.

**Matched null (primary).** For each event and each member m: s = cosine(Q, m); age = event ts minus the
member's `tuple_ts`; age bands: under 1 hour, 1 hour to 1 day, 1 to 7 days, 7 to 30 days, over 30 days.
Candidates: pool fragments, not in the event, not the query, `tuple_ts` before the event, same age band,
|cosine(Q, c) - s| <= 0.02. If a member has fewer than 5 candidates the band widens to 0.05; if still fewer
than 5 the event is dropped (count reported). One draw = one candidate per member, distinct within the event.
200 draws (seed 42). Each draw gives one mean over events; z = (observed - mean of draws) / sd of draws;
one-sided p = share of draws at or above observed.

**Permutation null (also reported).** As F-0651: same-size groups drawn uniformly from the whole pool, 200 draws.

**Long range (the bar).** Task wording: "pairs far apart in time". Primary long-range statistic, pair level:
within each event only pairs whose `tuple_ts` differ by 1 day or more are scored (event score = mean over those
pairs; events with none are left out); in each null draw the same rule is applied to the drawn group. Also
reported: F-0651's event-level version (events whose span is 1 day or more, all pairs scored). If the two
disagree, both are stated and the pair-level one decides, because the event-level one lets same-hour members
inside a long-span event carry the score.

**Bar (review, fixed).** Useful: z >= 3 on the long-range subset against the matched null. Not useful: z < 2,
"which removes D-0123's stated basis". Between 2 and 3: inconclusive. The full-sample matched z and both
permutation z values are reported but do not decide.

## R2. Rumination label check

**Question (review):** does turning angle over text embeddings separate circling from exploring?

**Data.** `memory_fragments` rows with origin `inner_thought` (about 83,000), ordered by timestamp; text and the
stored embedding (384 float32) read by indexed, column-selective query.

**Sample.** Order thoughts by time. A window is ten consecutive thoughts with no gap over 30 minutes between
neighbours. Cut the ordered list into non-overlapping blocks of ten; keep blocks that satisfy the gap rule;
split the kept blocks into 30 equal-count strata by time; draw 10 per stratum (seed 42): 300 windows. Window ids
are random codes; readers see the ten whole thoughts in order and nothing else (no dates, no scores).

**Labels.** ruminating / moving / unclear, by reading, with the rubric in `R2_RUBRIC.md` (written before any
labelling). Reader A: this agent's model (Claude Fable 5.2), in batches. Reader B: a different model given the
same windows and rubric blind. Which model B is, and whether it counts as a different family, is stated in the
report. Agreement: Cohen's kappa on the three classes over all 300. Review rule: void if kappa < 0.6. If void,
the numbers are still reported, marked void.

**Label used for scoring.** Primary: windows where A and B agree on ruminating or on moving (others left out).
Also reported: A alone, B alone (unclear left out).

**Measure (computed only after all labels are saved).** Embeddings x1..x10, unit length. Steps d_i = x_(i+1) -
x_i. Turning measure T = mean over i of (1 - cos(d_i, d_(i+1))) / 2. This is the accumulation inside
`C:/UDMS/core/math/hodge_governor.py:50-56`, without its cap. Direction fixed now, as the governor states it:
higher T = ruminating. Secondary, reported only: the governor's capped `curl_ratio`, its `gradient_ratio`
(lower = ruminating), and its THROTTLE decision at the default 0.60.

**Baseline (review).** B1 = mean cosine of neighbouring thoughts in the window (higher = ruminating). Also
reported: B2 = mean cosine over all 45 pairs. The +0.05 is tested against B1; the gap to the better of B1 and B2
is also stated.

**Split.** Windows ordered by time; first 70% (210) train, last 30% (90) held out. AUC needs no threshold; the
train part is used only for a threshold (Youden) whose held-out accuracy is reported, and for a secondary
"direction chosen on train" AUC, which is marked as secondary.

**Null.** Labels shuffled within the held-out set, 2,000 times: p for the held-out AUC. Bootstrap 95% interval
(2,000 resamples) for AUC and for the AUC gap to B1.

**Bar (review, fixed).** Useful: held-out AUC of T >= 0.70 in the stated direction AND at least 0.05 above B1.
Not useful: AUC < 0.60, or no better than the baseline. Otherwise inconclusive. Void if kappa < 0.6. If fewer
than 15 held-out windows fall in either class, the result is reported as underpowered and the all-windows AUC
is given beside it.

## Founder principles that bind
Readers get whole thoughts. Labels are claims by a named reader. Scores are measurements by script. R2's result
is the instrument's view of Du and must not reach him (D-0434). Results stay in this lab folder.
