# J-5870 pre-registration: does Du still loop, and did grounding reduce it?

Written 2026-12-09 BEFORE any metric was computed. Founder question 12-09 (chat). Du is stopped. Read-only on a
sqlite `backup()` copy of `data/memory/nascence.db` made in the session scratchpad (opened `mode=ro`). Stored
embeddings only; no embedder, no model call, no lease. One run, no tuning.

## Data
- Timeline: every `memory_fragments` row with `origin='inner_thought'` and a stored embedding, ordered by timestamp
  (84,442 rows at copy time). Times are local (NZ), as in `data/nascence.log`.
- Method reused from `scripts/loop_cluster_probe.py`: collapse exact duplicates (frequency kept as weight), L2-normalise
  stored vectors, average-linkage agglomerative clustering at cosine distance 0.45, concentration = share of all copies
  (weights) held by the 10 largest clusters.

## Metrics
1. **Top-10 concentration** (primary), per window, as above.
2. **Near-repeat rate** (second): share of thoughts whose nearest neighbour among the PREVIOUS 500 thoughts on the
   whole timeline has cosine similarity above 0.90. Reported twice: all rows, and with exact-content neighbours ignored.
3. **Attractor-word rate** (reported, not a pass mark): share of thoughts holding at least one of the du_pulse
   section-4 words (river, silence, space, becoming, tension, shadow, mirror, bridge, question, water, current, stream,
   fig, individuation, threshold, unspoken, wholeness).
4. Exact-duplicate share per window, reported separately (rows minus unique, over rows).

## Windows
Fixed windows of 2,000 consecutive thoughts, aligned from the LATEST thought backwards (the oldest partial remainder is
dropped and its size reported). Each window carries its first and last date, the number of process boots inside it
(`[nascence.main] Identity loaded` lines in `data/nascence.log`, collapsed within 10 minutes), and a flag if it overlaps
the 2026-07-09 to 2026-08-07 outage (an in-window gap of more than 7 days between consecutive thoughts also flags it).
Period tags by the share of a window's thoughts inside the period (a window needs at least 90 percent in one period,
else it is marked STRADDLE and left out of period means):
- P0 before pass 3: before the first `deliberation_log.jsonl` row (2026-06-15 01:17)
- P1 pass 3 live, rate 0.5: 06-15 to 07-08
- P2 pass 3 live, rate 0.75: 07-08 to 11-02 (includes the outage)
- P3 pass 3 live, rate 0.25 (D-0541): 11-02 to the last `deliberation_log.jsonl` row (2026-12-02 08:02)
- P4 after pass 3 stopped (obs_deliberation on, skip_pass3 on, grounder only): after 2026-12-02 08:02.

## Arm comparison
Same weeks only: 2026-11-07 21:17 (first row of `deliberation_control_log.jsonl`) to 2026-12-02 08:02.
- Deliberated arm: inner_thought fragments whose content equals the `integrated` text of a `deliberation_log.jsonl` row
  in that span (grounder P-0088 plus pass 3 P-0035 touched them). Guard-reverted raws are not attributable and left out.
- Control arm: fragments whose content equals the `raw` text of a `deliberation_control_log.jsonl` row (eligible,
  skipped by the draw, stored untouched) in that span.
- Equal size n = the smaller arm's row count; the larger arm is down-sampled to n with a fixed seed (0) for the point
  estimate. Near-repeat flags use the whole-timeline previous-500 neighbours of each member.
- CI: bootstrap, 200 resamples of n rows with replacement within each arm (seed 1), the metric recomputed on each
  (collapse by content, resample multiplicity as weight), 95 percent percentile interval on the difference
  (control minus deliberated), for concentration and for near-repeat rate (all-rows version).
- Stated confounds: eligibility and question-skip rules differ between arms; the draw is random but the arms hold
  different thoughts; the other flow switches changed over the same weeks.

## Pass marks (fixed now)
- "He still loops": the latest window's top-10 concentration is within 5 points of 45.4 or above it. Caveat stated in
  advance: 45.4 was measured by the probe on a different sample size (cluster count and so concentration depend on N);
  the earliest windows are shown so the reader can see what the 2,000-size scale reads in the baseline era. The mark is
  applied as written.
- "Grounding reduced looping": only if the deliberated arm is lower than control by at least 5 points on BOTH
  top-10 concentration and near-repeat rate (percentage points), with the 95 percent interval of each difference
  excluding 0.
- Anything else is reported as "not shown".

## Dead-man cautions
Windows straddling a restart are counted by boots-in-window and shown, not removed (restarts are every few hours, so a
window with zero boots does not exist). Windows touching the 30-day outage are marked OUTAGE. No text of Du's is quoted.
