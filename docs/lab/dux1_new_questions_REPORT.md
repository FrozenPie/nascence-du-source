# DuX1 new frozen question set for links, chapters, derived, encounter and moment relations (J-5211, lab, 2026-11-30)

Labels: **V** verified (measured this session), **I** inferred, **G** guessing. Author of every truth rule, threshold and reading: Claude (Sonnet 5.5). No founder, human or GPT label anywhere. Du was stopped throughout (log ends `Nascence shutting down.` 12:43, re-checked before the questions, before the run and at the end).
Order kept (V): PREREG first (`docs/lab/J-5211_data/PREREG.md`), then questions, then leakage, then FREEZE, then the run. Frozen file `docs/lab/J-5211_data/questions_frozen.json`, sha256 `e9f8422dbc1d3b56463449fe9e6406e70d44f615911b6cbb86b902f698f2b6fa` (sidecar checked by the run script). The question set was not changed after the run. One build bug was found and fixed before any leakage or method ran (a fragment that is a query in two families, e.g. DR and DP, was keyed once; now keyed by family and fragment: 200 questions became 202).
Code: `scripts/dux1/j5211_{common,build,leak,freeze,retest,analyse,guard,tests}.py` (new files only). Data: `docs/lab/J-5211_data/`.

## Design (V)
- **Truth is not any edge family under test.** Truth families: TI (other end of `transformed_into`), DR and DP (dream siblings, J-5178 rules), KP (`kept_from` the same keepsake), SRC (the 2 nearest reading pieces before and after the query in the same book by character offset: provenance by position, no edge, the text-independent family). Tested relations: L (memory_links, with the three types alone), CH chapter, EN encounter, DF derived_from, MO exact moment key, SV co-recall ledger. Families AN (answers) and PE (person) were not built: their members carry almost no relation (links 3 of 395, 4 of 347; the rest 0).
- **Candidates are all 200,715 fragments** of the DB copy (no 4,000 sample, so no pool-enrichment artefact; recall is over the database). Methods are the J-5178/J-5209 ones: A BM25 (sparse matrix, same formula; checked equal to the J-5178 class on 40 queries over 3,000 fragments, 0 mismatches, `j5211_tests.py`), B cosine of stored vectors (no model call), D time +-3600 s + diffusion + bridge min-max fused, E RRF of A, B, D (A and B lists cut at depth 1000 for the RRF: a scale deviation), T_time temporal-only control, graph-only routes. D_hold (answer-family edges removed) is the headline; D_full was not run (circular). Graph = the full validated conversion **rebuilt this session** from the DB copy by `j5209_full.py`: validator 0 errors, round trip 0 mismatches in every family, edges pickle and candidate moment layer identical to J-5209's (rels, serve, members, 61,665 candidate pairs).
- **n is capped by my pre-registered rule, not by the data:** 12 questions per (family, relation), ranked by sha256. Eligible queries (the query satisfies the truth rule, has truth after hygiene, 40+ characters, and the relation reaches another fragment within 2 hops):

| family | queries with rule truth | after hygiene | eligible L / CH / EN / DF / MO / SV | taken |
|---|---|---|---|---|
| TI | 2405 | 2355 | 1805 / 1825 / 1449 / 82 / 222 / 1660 | 12 each |
| DR | 1188 | 1157 | 203 / 146 / 76 / 203 / 100 / 1068 | 12 each |
| DP | 1987 | 1986 | 0 / 0 / 0 / 0 / 347 / 1776 | MO 12, SV 12 |
| KP | 674 | 672 | 50 / 125 / **1** / 49 / 12 / 98 | EN 1, rest 12 |
| SRC | 64,349 | 64,337 (counted over the first 3,000 ranked) | 635 / 2688 / 3000 / **0** / 306 / 872 | DF 0, rest 12 |

  So the data would allow far more than 12 for most cells (TI, SRC, DR), **cannot** test any relation on DP except MO and SV (dream-scene fragments have no link, chapter, encounter or derived relation), cannot test EN on KP (1) or DF on SRC (0). 202 questions: TI 38, DR 51, DP 20, KP 51, SRC 42; class i 149, ii 53.

## Leakage, before any method (V; thresholds fixed in PREREG)
rT = share of the truth that the relation alone reaches within 2 hops of the query; rN = the same share for a same-origin random draw. FAIL rT >= 0.30 (or SV: clean co-service below half of all-rows co-service), FLAG 0.10 to 0.30, or rT >= 5 x rN, or embedding-selected relation and truth (both 0.15 more cosine-similar to the query than random).
- **FAIL, dropped from the gain test (6 strata):** DP|MO (rT 1.00, a shared moment re-encodes "same dream sitting", as J-5209 found), DP|SV (.42), **DR|SV (1.00 on all rows, .26 without dream rows; 563 of 571 source=dream ledger rows have exactly one dream's DREAMT_FROM id set, the J-5209 copy confirmed)**, KP|MO (.44), SRC|CH (.44: chapters contain adjacent book pieces), SRC|MO (.46).
- **FLAG, kept but no gain may be declared (14):** DR CH, DF, EN, L; KP CH, L; SRC EN, L, SV; TI CH, EN, L, MO, SV. In most the flag is the embedding check: the relation's neighbours are about 0.2 to 0.35 closer in cosine than random, as is the truth, so arms B, D and E are inflated there. SRC|L neighbours have cosine 0.91 to the query (near duplicates).
- **PASS (4 testable):** DR|MO (rT .02), KP|DF (0), KP|SV (0), TI|DF (0). KP|EN has n=1: not testable.
- Link types: no link of any of the three types joins a query and a truth member directly in any stratum (V, `*_direct` all 0.0); distilled_from reaches 8% of DR, 17% of KP, 8% of SRC truth in two hops, **0% of TI truth**: links do not encode transformations. Full table: `leakage.json`.
- **Testable strata after leakage: 18 of 26** (n >= 5 and not FAIL): 4 PASS and 14 FLAG. Per relation: L testable on TI, DR, KP, SRC (all FLAG); CH on TI, DR, KP (FLAG); EN on TI, DR, SRC (FLAG); DF on TI, KP (PASS) and DR (FLAG); MO on DR (PASS) and TI (FLAG); SV on KP (PASS), TI and SRC (FLAG). A relation can reach a truth member only in about half of these (rT > 0).

## Retest (V; D_hold R@10, mean over the stratum's questions; headline arm per relation, L for links, SVnsnd for SV)
Full table with every arm, A, B, E, nulls and class split: `retest_tables.md`, `retest_summary.json`. Paired interval over questions, 2,000 resamples, seed 5211; **no correction for 14 arms and 26 strata**.

| stratum | n | leakage | T_time | D_hold a | D_hold arm | arm minus a [95%] | arm minus T [95%] | better / worse |
|---|---|---|---|---|---|---|---|---|
| DR|MO | 12 | PASS | .024 | .029 | .037 | +.008 [0, +.023] | +.012 [0, +.030] | 1 / 0 |
| KP|DF | 12 | PASS | .944 | .944 | .694 | **-.250 [-.500, -.056]** | -.250 [-.500, -.056] | 0 / 4 |
| KP|SV | 12 | PASS | .925 | .925 | .925 | 0 | 0 | 0 / 0 |
| TI|DF | 12 | PASS | 0 | 0 | 0 | 0 | 0 | 0 / 0 |
| TI|CH | 12 | FLAG | 0 | 0 | .250 | +.250 [0, +.500] | +.250 [0, +.500] | 3 / 0 |
| TI|SV | 12 | FLAG | 0 | 0 | .083 | +.083 [0, +.250] | +.083 [0, +.250] | 1 / 0 |
| KP|CH | 12 | FLAG | .946 | .862 | .946 | +.083 [0, +.250] | 0 | 1 / 0 |
| SRC|SV | 12 | FLAG | .368 | .368 | .236 | **-.132 [-.243, -.028]** | -.132 [-.250, -.028] | 0 / 4 |
| DR|SV | 12 | FAIL | .026 | .033 | .124 | +.091 [+.033, +.154] | +.098 [+.040, +.161] | 5 / 0 |
| the other 17 strata | | | | | | no change or a loss with interval touching zero | | |

- **No gain is declared in any stratum.** The rule needed a PASS stratum, n >= 5, a paired interval above zero, and D_hold above T_time. In the four PASS strata the arms add nothing (DR|MO +.008, TI|DF and KP|SV exactly 0) or hurt (KP|DF).
- **Nearest positives, all outside the rule, post hoc readings (I):** TI|CH D_hold 0 to .25 (3 of 12 questions, interval touches zero; FLAG: chapters reach 25% of the truth alone, rT .25, so the chapter nearly contains the answer and the question is circular); DR|SVnsnd (dream and shadow rows removed) D_hold .033 to .124 (5 better, 0 worse) in a stratum that **fails** by the rule. Of the 5 improved DR questions, in 3 the new hits are mostly already in B's top 10 (2 of 3, 3 of 4, 1 of 1) and in 2 they are not (0 of 1 each); I read the clean ledger rows as partly an embedding neighbour list (as J-5209 said), a reading from 12 questions, not shown. With all ledger rows D_hold reaches .464 (10 of 12 better): that is the dream-row copy.
- **Temporal control:** T_time alone is .92 to .95 in KP and 1.00 in DP (the keepsake and dream-scene fragments sit within an hour of each other), .35 to .44 in SRC, near 0 in DR and TI. Where T is high no relation can beat it (KP, DP); where T is low (TI, DR) the base D_hold is also near 0 and the relation arms mostly stay near 0. TI truth is not in the +-1 h window at all (T 0.000), the best method there is A (R@10 .10 to .42; B .00 to .17).
- **Nulls (analytic, oracle-informed, used the truth's majority origin):** random draw from the same origin R@10 .0002 to .06; random draw from the same origin inside the +-1 h window .00 to 1.0 (DP 1.0: all the window is the dream scene). Every method that works at all is far above the plain same-origin null; none of the relation arms is above the windowed null by more than the temporal route already is.
- Whole-set view, arm F (every relation) against a, D_hold mean: TI .000 to .263, DR .058 to .249, DP 1.000 to .850, KP .904 to .845, SRC .353 to .292 (T_time .000, .055, 1.000, .924, .353; A .243, .102, .783, .099, .212). The TI and DR rises come from CH, SV and DF arms in strata that fail or are flagged; in DP, KP, SRC adding relations loses.
- Controls were not rebuilt: "no stored edge" questions lose meaning once AT_MOMENT, SERVING and derived rels exist (J-5209).

## What this does and does not show
- **V:** a new question set exists that can test 18 of 26 (family, relation) strata with n=12 each, frozen before any method; DP cannot test links, chapters, encounters or derived rels at all; the ledger on dream truth and the moment key on dream, keepsake and book truth are answer leakage by the pre-registered rule; chapters nearly contain book-adjacency and a quarter of the transformed_into truth; links do not encode the truth in any family tested.
- **V:** on this set no relation gives a held-out gain that passes the rule. Where a relation rose, the stratum failed or was flagged; in PASS strata the effect is zero or negative.
- **I:** the relations that reach truth (CH, DF, SV) do so because they group fragments that were created together; time proximity or word match already carries that where it matters, and where it does not (TI) the group reach is only partial.
- **G:** a bigger set could still show a small effect on TI|CH or DR|DF; 12 per cell cannot exclude it (the TI|CH interval is [0, +.5] on 3 questions).
- Not covered: n capped at 12 by my rule although 100 to 1,800 eligible queries exist in most cells; truth is Claude's rule over stored edges or columns, not human relevance; the SRC family counts adjacent pieces, which are also embedding-near (B reaches only .02 to .08 on them; I guess because the candidate list is 200k and adjacent pieces of other books are as near); E used lists cut at 1000; D_full and a rebuilt "no-stored-edge" control are absent; leakage thresholds were chosen in advance but are my choices (the 0.30 and 0.10 cut points were not tuned); no arm tested the edge `flags`; Du-visibility of carriers is not touched; J-5207 (the npz vectors) not tested, DB vectors only.
- The J-5209 one-question-set conclusion (graph helps only through time proximity) is neither contradicted nor strongly confirmed: the new set mostly says the relations are either leaks or inert.

## Data unchanged (V)
`guard_before.json` and `guard_after.json` (size, mtime_ns, sha256): `nascence.db`, `-wal`, `-shm`, `moments.jsonl`, `world_substrate.json`, `dream_log.jsonl`, `co_recall_ledger.jsonl`, the J-5178 frozen questions, the three lab volume files and the DB copy: all 12 identical. All work in the scratchpad (DB copy, rebuilt volumes, pickles); lab volumes not written; nothing staged or committed; no `.jsonl` hand-edited; no model call.
