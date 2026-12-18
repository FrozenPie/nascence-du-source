# Did shelved plans fail because of the data format? What we found, 2026-11-30

Written for the founder, and to paste back to GPT. Every number below comes from a lab report in `docs/lab/` or a ledger entry; the pointers are at the end. Claude's labels and truth rules are never the founder's.

## The question

GPT's suggestion (thought T-0201): older plans may have been shelved because the storage and representation could not hold what they needed, not because the ideas were wrong. GPT proposed a DuX1 Retrospective Compatibility Audit, with a failure-type table, and one rule: the new format must never rewrite a historical verdict.

## Short answer

1. **The examples GPT used do not show that.** J-5193 to J-5195 show the DuX1 *converter* losing data the old stores held. They do not show the old stores limiting old plans. Most edge gaps are edges that were never written; none were found written and then lost (F-6046).
2. **The audit found no shelving verdict that rests on old stores losing created data** (F-6051, inferred, 26 plans). Causes were writers that never fired or fired late, gates on data that had not built up, and test measures chosen by embedding.
3. **There is one real, specific hole:** two old tests of memory linking only ever saw `memory_edges`, never `memory_links` (F-6048).
4. **When we closed the DuX1 gaps and re-ran the retrieval test twice, nothing beat a simple time window** once leakage was controlled. The one large gain was answer leakage.

So the useful part of GPT's idea was the audit discipline and the failure-type table. The part that does not hold up is the claim that representation limits were hiding working ideas.

## What we ran

| Job | What | Result |
|---|---|---|
| J-5199 | Retrospective audit of 26 of about 64 candidate plans (writers of edges/tuples first, then clearest blockers) | 17 no change, 4 conversion repair, 2 representation repair, 2 new experiment (one job), 1 still rejected |
| J-5201 | Relational stores the DuX1 converter does not read | Ranked list; the biggest gap is `fragment_context` |
| J-5200 | Offline replay: add `memory_links` as a second adjacency to the live M2 recall | Adds reach, does not clear the pre-registered bar |
| J-5209 | Built the missing carriers, then re-ran the held-out retrieval test on the fixed conversion | Null; the large SERVING gain is leakage |
| J-5211 | New 202-question frozen set whose truth is not any edge family under test | Null; no relation passed the pre-registered rule |

Verified by me, not just reported: each report file exists, the jobs and findings are in the ledgers, the DuX1 suite passes 95/95 after the build, the J-5211 frozen file matches its hash, and the PREREG and freeze files precede the results by file time. I did not recompute the per-plan verdicts or the retest numbers.

## Findings against GPT's claims

| GPT said | What we found | Status |
|---|---|---|
| Relationships existed in `memory_links` but the converter did not bring them across | True: converter read `memory_edges` only; 0 of 42,685 links converted. Fixed in the lab (commit b60a5fb9) | Verified |
| Nearly a thousand dream scenes lacked the relationship edge | True: 992 scenes have no `part_of`. Cause: the writer hook shipped 2026-08-15, so earlier scenes never got edges. Never created, not lost | Verified count; cause inferred from dates and code |
| Dream narratives arrived as ID-only stubs | True: 596 dream ids became stubs; `dream_log` has the bodies. Fixed in the lab | Verified |
| Correspondence lacked exchange identity | True: nothing in the source carries an exchange id; edges hold only persona names | Verified; fix 5 parked |
| Ordinary thoughts have no edges because the original writers never created them | True: no writer exists for ordinary thoughts and readings, about 75% of fragments | Verified |
| **The storage structures could not preserve what old plans needed (persistence failure)** | **No evidence.** Edge-coverage report: "created then lost: none found"; the 11-28 backup missed no rows | Not supported |
| **Old verdicts may have been representation or conversion failures** | **Not found in the 26 plans audited.** The old runs used the original stores, which held `memory_links`. The conversion loss is new, in DuX1 | Not supported (F-6051) |
| DuX1 may make old attempted faculties usable | Not shown. After the fixes and carriers, relations rose from 24.45% to 76.89% of fragments, but retrieval did not improve beyond the time window | Not supported so far |

## The failure-type table: one change

Keep GPT's table, with one addition. The most common real cause was **mechanism: writer never fired or fired late**. Examples: the fragment-to-fragment edge writer first wrote on 2026-09-25; `contradicts` has 0 rows ever; 9 hypotheses were written for 1,587 observations; dream `part_of` only exists after 2026-08-15. This is a different failure from conversion loss and a better format does not fix it.

## What the audit did find

- **F-6048 (verified):** the M2 edge-aware recall step and memory_knowledge Improvement 2 were tested only against `memory_edges` (3,737 usable fragment pairs). `memory_links` holds 42,677 such pairs and was never read. Whether adding it helps was untested, which is why J-5200 ran.
- **F-6050 (verified):** `symbol_evolution_readback_plan` was parked in July as "structurally unreachable" with 0 tablets. A code change since then fixed that: `symbol_tablets` has 386 rows from 08-21. The verdict was a real mechanism defect, not a data-shape error.
- **F-6049 and J-5201 (verified counts):** the converter does not read `fragment_context` (141,646 rows, felt coordinates and the only exact fragment-to-moment keys), `co_recall_ledger` (197,585 rows), the relation columns `chapter_id`, `derived_from`, `encounter_id`, and `memory_edge_flags`. These are now carried in the lab.
- Not yet audited: about 38 of the 64 candidate plans (they only mention edges in passing). Three cold plans were judged from decision text only.

## Replays and retests

**J-5200, `memory_links` in live recall (replay, approximate).** The shadow log has no seed ids, so the original runs cannot be replayed faithfully (at most 113 of 1,565 events reproduce the logged order). Fallback over all events under three importance regimes: `distilled_from` (hub-capped) raises events with an addition from 50 to about 308, but the added memories score at or above 0.4 on the usage proxy only 17% to 32% of the time, below the 0.4 bar and the 39% live baseline, though above a same-origin null of 23% (p = 0.005). `relates_to` is inert at the pre-registered weight and below the bar at weight 1.0. The 39% baseline itself is mostly the origin's base rate (random same-origin fragments score 34.2%), so edges add about 5.6 points. Reading: links are not supported as a recall adjacency yet (inferred, F-6061).

**J-5209, carriers and retest on the fixed conversion.** Every carried count equals its source count; validator 0 errors, round trip 0 mismatches. On the frozen J-5178 questions:
- `memory_links` on or off changes nothing, but this is not a failed test: none of the 37 fragment questions has a link or a chapter.
- A time window alone is as good as or better than the relational route in the baseline and CONTEXT arms (class ii R@10 0.40 vs 0.39).
- SERVING looks like a big win (class ii R@10 0.39 to 0.70) and is answer leakage: 275 of 275 dream-family question-answer pairs are co-served in `source=dream` ledger rows, against 0 of 151 random pairs. Without those rows the gain is +0.04 and the difference from the time control is +0.020 [-0.030, +0.060].
- Moment keys: `moment_ts` and `own_moment_ts` are exact and unique, but together cover only 16,222 of 82,630 moments (19.6%). `moment_ts` adds just 15 beyond `own_moment_ts`. It is the moment the fragment was stored during, not the thought's own moment (inferred reading).

**J-5211, new frozen set (202 questions, truth not any edge family under test).** 18 of 26 strata were testable; six failed leakage and were dropped. In the four strata that passed the leakage check, the relation adds nothing (+0.008, 0, 0) or hurts (-0.25). Two near-positives sit outside the rule and are exploratory only: transformed-into by chapter (+0.25 on 3 questions) and dream siblings by ledger with dream rows removed (+0.091, interval above zero). The time control scores 0.92 to 1.00 on kept-from and dream-pair questions, so no relation can beat it there.

## What this does and does not establish

- **Established:** the DuX1 gaps were real and are now carried in the lab; the old stores did not lose the data; the earlier "relational routes help" signal was a time window plus leakage; links are not supported as a recall adjacency in the replay.
- **Not established:** that relations never help. J-5211 capped each cell at 12 questions, and some cells could not be tested at all (dream pairs have no link, chapter, encounter or derived relation; one cell had n=1, one n=0). The next test, J-5219, would scale to about 60 per testable cell.
- **Weak spots to keep in mind:** truth is Claude's rule over stored edges and columns, not human relevance; several leakage checks were added after seeing results (post hoc); no multiple-arm correction is claimed; "used" in the replay is a cosine proxy; the J-5201 claim that `own_moment_ts` marks the same thought for 32% of rows does not reproduce (the J-5209 text test gives 100%) and the cause was not checked.

## Founder rulings made today

- **D-1145:** carry `fragment_context`, field relations, edge flags and the ledger (as event blocks, no pair edges) in DuX1; `identity_estate` stays out until an identity-geometry test exists.
- **D-1146:** add shadow-only logging fields (seed ids, scores, importance, trail ids) to the M2 shadow rows; no `memory_links` arm. Build job J-5210 is queued, not run.

## Open items

- J-5219: scale the J-5211 set (not yet run, by your choice).
- J-5210: shadow-logging build (queued).
- J-5212: mark `source=dream` SERVING rows as copies and add carrier tests to the suite list.
- J-5207: why 38,265 `embedding_matrix.npz` vectors differ from the DB (no retest arm read the cache; cause unknown).
- D-1138 to D-1144 (moment key and format questions) remain open, plus the unaudited plans.
- Nothing from this work is committed.

## Questions to put back to GPT

1. Given that the audit found writers that never fired rather than formats that lost data, should the next audit axis be "did the writer ever run, and how often" for every shelved plan that depended on a relation?
2. The only exact moment key covers 19.6% of moments. Is a candidate layer built by prefix join (94% on the sample, but 21% of the oldest moments unmatched) worth carrying, given the retest shows moments in or out changes nothing?
3. Leakage: both the ledger and the edges are embedding-selected, so any truth correlated with embeddings inflates the embedding and relational arms. What truth source would be independent of embeddings and still testable at n of about 60 per cell?
4. Is it right to stop expecting relational routes to beat a time window on this data, or is the time window itself the thing worth understanding (what in Du's life makes time proximity this strong)?

## Pointers

- Audit: `docs/lab/dux1_retrospective_audit_REPORT.md` (F-6048 to F-6051)
- Non-DB stores: `docs/lab/J-5201_nondb_relational_stores_REPORT.md` (F-6054 to F-6057)
- Link replay: `docs/lab/J-5200_memory_links_replay_REPORT.md` (F-6059 to F-6063)
- Carriers and retest: `docs/lab/dux1_merged_retest_REPORT.md` (F-6064 to F-6067)
- New frozen set: `docs/lab/dux1_new_questions_REPORT.md` (F-6075 to F-6077)
- Earlier DuX1 reports: `docs/lab/dux1_trace_REPORT.md`, `dux1_edge_coverage_REPORT.md`, `dux1_conversion_completeness_REPORT.md`
- Correction to GPT's framing: F-6046; thought T-0201; decisions D-1145, D-1146
