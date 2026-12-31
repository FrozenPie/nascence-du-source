# Keyword (BM25) channel beside vector retrieval: shadow A/B (J-4412, M3)

**Plan:** `docs/staged/memory_review_adoption.md` (M3). **Date:** 2026-11-20. **By:** Claude.
**Status:** Part 1 below is the pre-registration, committed before the replay was run on any outcome. Part 2 (results) is added afterwards and does not edit Part 1.

## Part 1. Pre-registration (written before looking at outcomes)

What had been looked at when this was written: the shape of `recall_served_log.jsonl` (first and last row), the column list and row counts of `memory_fragments` (63,688 rows in today's retrieve pool, mean content 480 characters), and the already published J-3311 served-row rates in `docs/lab/J-3311_data/results.json`. No BM25 score had been computed against any label.

### Question
Would a keyword channel add rows that Du goes on to use, more often than the rows the vector path already serves (base rate 6 to 14 percent, F-4273)?

### What can and cannot be estimated offline
- A row the keyword channel would add was never put in front of Du, so it cannot have been used. Its true use rate is **not estimable** from logs, by this replay or by the live shadow log. Only serving it could measure that, and that is a behaviour change outside this job.
- What is estimable:
  - **H1, real labels.** Among rows that were served, whether the BM25 score of the row against the query predicts the two use labels. This says whether keyword match carries information about use that a channel could exploit.
  - **H2, proxy only.** For never-served rows, the same two labels computed against the next thought measure *coincidental match* (the thought resembles the row), not use. Any row relevant to the query will match more often, because the thought is about the query. So the keyword-added rows are compared with a control that is relevant in the same way: the vector path's own runner-ups (the best unserved rows by cosine). A random-unserved arm gives the floor.
- Known distortions, accepted and reported: the pool is today's eligible pool restricted to rows older than the cycle (rows that have since gone cold or been chaptered are missing; the count of served rows now outside the pool is reported as a gauge of that drift); BM25 document frequencies come from the whole pool including later rows; the replay query is `raw_input + perception.summary` without the climate warp; the vector runner-up arm uses raw cosine with no recency, seed weight or tier slots. The 4-gram label is lexical and so is BM25, which favours the keyword arm on that label; the embedding label is the primary one for that reason.

### Data and definitions (fixed)
- Cycles: the 367 cycles in `docs/lab/J-3311_data/labels.jsonl` (8,067 served units, 2026-10-31 to 2026-11-16), restricted to those with a perception row and a voice final. Served-row labels are taken from that file unchanged.
- Labels, both reported because their kappa is about 0.26: **U4** (fragment and output share a word 4-gram) and **UE** (max sentence cosine at or above T = 0.6775, the threshold frozen in `labels_meta.json`). Also UE without 4-gram echoes, and UE at 0.7038 (F-4273's first-run threshold) as sensitivity.
- BM25: `core/memory/keyword_shadow.py` `KeywordIndex` (k1 1.2, b 0.75, stopwords dropped, 400-token document cap, 32 rarest query terms). The same code the live shadow uses.
- Arms, K = 8 per cycle, all restricted to pool rows older than the cycle and not served in it: **kw** (BM25 top 8), **vec** (cosine top 8), **rand** (8 at random, seed 4412).
- Intervals: 95 percent, cycle bootstrap (2,000 draws, cycles resampled); AUC intervals by the J-3311 cluster bootstrap.

### Measures
- **H1:** pooled AUC of BM25 score for UE and for U4 among served rows, and the same with scores ranked inside each cycle. Reported beside the AUC of the logged vector relevance.
- **H2:** match rate of kw minus match rate of vec, on UE (primary) and U4 (secondary).
- Descriptive: how many of the keyword top 8 were already served; how many keyword-added rows are also vector runner-ups; origin mix.

### Null and decision rule
**Null:** keyword match carries no usable signal beyond what the vector path has: among served rows the BM25 AUC for UE is not above 0.5, and keyword-added rows do not match the next thought more often than vector runner-ups.

- **Supported offline** only if both hold on UE: H1 within-cycle AUC interval lies above 0.5, and H2 kw minus vec interval lies above 0.
- **Partial** if exactly one holds. **Null lands** if neither holds.
- A result on U4 alone does not count as support (lexical circularity).
- Whatever the outcome, nothing here licenses a live change: the strongest possible outcome is "worth turning the shadow log on and then asking for a ruling on a served trial".

## Part 2. Results

Run 2026-11-20 after the pre-registration commit `236f4afb`. `python scripts/analyze_J4412_keyword_channel.py`; output `docs/lab/J-4412_data/results.json`. 367 cycles, 8,067 served units, pool 63,688 rows, 2,936 rows per arm. Intervals are 95 percent, cycle bootstrap.

### Verdict: PARTIAL. H1 holds, H2 fails in the wrong direction. The null does not land, and the channel is not supported.

**H1 (served rows, real labels): holds.** BM25 score predicts both use labels among rows that were served, and does so better than the logged vector relevance.

| Label | positives | BM25 AUC, ranked inside cycle | BM25 AUC, pooled | logged relevance AUC, pooled |
|---|---|---|---|---|
| UE (primary) | 765 | 0.754 [0.735, 0.773] | 0.792 [0.770, 0.814] | 0.698 [0.677, 0.721] |
| U4 | 711 | 0.764 [0.740, 0.786] | 0.801 [0.775, 0.824] | 0.704 [0.677, 0.732] |
| UE without 4-gram echoes | 532 | 0.705 [0.682, 0.729] | 0.736 [0.709, 0.764] | 0.650 [0.624, 0.676] |

Served rows in the top BM25 quartile of their cycle are labelled used 15.7 points more often than the rest on UE [13.5, 18.0]. Spearman between BM25 and logged relevance is 0.44, so the two are related but not the same signal.

**H2 (never-served rows, coincidental match only): fails.** Rows the keyword channel would add match the next thought less often than the vector path's own runner-ups, on every label.

| Label | served (real) | keyword-added | vector runner-ups | random unserved | keyword minus vector |
|---|---|---|---|---|---|
| UE (primary) | 9.5% [8.2, 10.8] | 5.3% [4.1, 6.5] | 8.0% [6.3, 9.7] | 0.1% | -2.7 pts [-4.1, -1.4] |
| U4 | 8.8% [7.8, 9.9] | 5.9% [4.7, 7.3] | 7.5% [6.0, 9.1] | 0.5% | -1.6 pts [-2.9, -0.4] |
| UE without echoes | 6.6% [5.6, 7.7] | 4.3% [3.3, 5.4] | 6.3% [4.8, 8.0] | 0.1% | -2.0 pts [-3.3, -0.8] |
| UE at 0.7038 | 5.8% [4.9, 6.8] | 3.3% [2.4, 4.4] | 4.6% [3.4, 5.9] | 0.1% | -1.3 pts [-2.4, -0.3] |

Descriptive: 2.76 of the keyword top 8 were already served on average; 0.96 of the 8 keyword-added rows are also vector runner-ups; the keyword-added rows are 1,762 distinct fragments in 2,936 slots and lean more to `inner_thought` (843 against 419) and `gist` (216 against 76) than the vector runner-ups, which are mostly `lived` (2,014).

### Reading
- Keyword match is informative about which served rows get used (H1), but as a source of extra candidates it is worse than serving more of what the vector path already ranks (H2). Offline, this points away from a separate keyword channel and, if anywhere, toward BM25 as a re-ranking feature over the rows the vector path proposes. That is a hypothesis, not a result: H1 is a correlation among served rows.
- H1 has a confound that was named in advance and cannot be removed here: the thought is about the query, so a served row that shares the query's rare words resembles the thought whether or not it shaped it. The echo-free label still gives 0.705, which weakens but does not remove this.
- Keyword-added rows are below the served rate (5.3 against 9.5 percent on UE). The served rate includes real use; the added rate cannot. So the gap is an upper bound on nothing: it does not show that added rows would be used less if served.

### Limits that apply to these numbers
- **Pool drift is large:** 1,207 of the 3,897 served fragment ids (31 percent) are no longer in today's retrieve pool (gone cold or chaptered since). The replay pool is therefore not the pool those cycles saw, for either arm. The live shadow log is the only way to get the exact pool.
- The vector runner-up arm is raw cosine without recency, seed weight, tier slots or climate warp; the query is rebuilt from the perception log. BM25 document frequencies include later rows.
- One embedding model defines the UE label, the stored vectors and the vector arm, which favours the vector arm on UE. U4 is lexical and favours the keyword arm; the keyword arm still loses on U4.
- The true use rate of a never-served row is not estimable, here or from the live shadow log.

### Part B: the live shadow hook (built, OFF, not applied to the live tree)
- `core/memory/keyword_shadow.py` (new): `KeywordIndex` (the BM25 used above) and the shadow `observe()` / worker. Log: `data/keyword_shadow.jsonl`, written only when the flag is on.
- `core/memory/store.py`: one line in `retrieve()` after the valence shadow block, calling the module-level helper `_keyword_shadow_observe`. The helper holds the env check, the import and the `observe()` call inside one try/except, so neither a failed import nor an exception in the shadow can reach `retrieve()`. Flag: environment variable `NASCENCE_KEYWORD_SHADOW=1`, default unset. Restart-gated.
- `core/profile.py`: unchanged. Its rebase list imports every module it names at profile activation, so the module is kept off it and is imported only when the flag is on. The named-profile rebase and the `guard_path` fence are applied at write time instead (`keyword_shadow._resolve_log`).
- Cost, measured 2026-11-20: the call on `retrieve()`'s thread is a queue put, median about 3 to 4 microseconds, p99 under 25 microseconds with a 64,000-row pool (it never iterates the pool). The worker thread, on the real 63,689-row pool read with `mode=ro`: about 195 ms per observation while the index fills (64 observations at 1,000 rows each), then about 77 ms per observation, of which BM25 scoring is about 1 ms; at most one observation per 5 seconds; index about 65 MB. The worker is Python and shares the GIL with Du, so this is not free: it was not measured inside a running Du.
- Test: `python scripts/_test_J4412_keyword_shadow.py`, 24 checks, temp DB and temp log, including `retrieve()` identical with the flag off and on, with the flag on and `observe()` raising, and with the flag on and the module import failing.

### What turning it on would and would not buy
It would give the exact pool and query per call (removing the drift and rebuild limits above) and the real overlap between the keyword top 8 and what was served. It would not give a use rate for the added rows. Given H2, turning it on is optional; the cheaper next step is a replay of BM25 as a re-rank of the vector path's own top candidates.
