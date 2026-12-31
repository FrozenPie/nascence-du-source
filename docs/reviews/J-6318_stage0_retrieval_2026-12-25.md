# Stage 0 of capability test 2: does my recall find the record more often than plain search? (J-6318, 2026-12-25)

Ruled first by D-1585. Retrieval only, no generation, no model server. Du down, lab lease held, a copy of the store
under lab isolation; the live store and embedding matrix hashed the same before and after. 120 items x 7 arms = 840
rows in 9.4 minutes (limit 75), not partial. Rows (ids and numbers only): `docs/lab/J-6318_data/stage0_rows.jsonl`.

## Short answer

No. Recall found the gold record for 56 of 120 questions (46.7%), plain search for 55 (45.8%). The gap is 0.8 points:
14 items only recall found, 13 only search found, exact McNemar p = 1.0. D-1585 named this as its defeater ("stage 0
shows recall no better than search"), so whether test 2 runs next as written is a question for Travis (J-6585).

## Pre-check (run before any score was read)

`scripts/test_precheck.py` on the rows: PASS. 120 real chances in every arm; the score varies (modal share 0.66); the
two unchanged runs returned the same passages for 120 of 120 items, so the run-to-run margin is 0.

## What was compared

| Arm | What | Found | Best share of key details | Gold-record word overlap |
|---|---|---|---|---|
| A (`in`, `in2`) | store.retrieve for the question + deep-recall balance + associative trail | 56 / 120 | 0.45 | 0.55 |
| A, time bias "all" | the same, all ages weighted alike | 58 / 120 | 0.45 | 0.56 |
| P | top-k cosine, same embedder and store, k = A's passage count (mean 25.6) | 55 / 120 | 0.40 | 0.50 |
| swap | A's passages for another item of the same class and age band | 13 / 120 | 0.28 | 0.27 |
| neutral | A's passages for a neutral line | 5 / 120 | 0.14 | 0.21 |
| out | no passages | 0 / 120 | 0 | 0 |

`found` was fixed before the run: one passage holds every key detail, or at least half of the gold record's content
words. A against swap is +35.8 points (47 to 4), so the measure can tell the right passages from another question's.

## Where they differ

- Only 15.5% of A's passages are also in P's list: the two find the record about equally often by different passages.
- By class (A / P of 24): did 18 / 20, told 9 / 0, read 9 / 13, world 15 / 17, held 5 / 5. Plain search found no
  "told" record at all; A's nine came from `lived` rows and session summaries.
- By age (A / P): 1 to 7 days 29 / 24 of 44; 8 to 30 days 18 / 19 of 38; over 30 days 9 / 12 of 38. A is ahead only on
  the newest band.
- Of A's 56 hits, 45 came from the store's own retrieve and 11 from the trail; none from deep-recall balance.
- When P finds the record it is usually its first passage (median rank 0); A's median rank is 10 of about 26.

## Limits

- A is retrieval for the bare question. A real turn adds the Perception summary to the query, router keys, a time
  bias chosen by the router and a climate tilt; none were run (they need model calls). D-1664.
- `found` is a token match, read by no one. A paraphrase is a miss; a shared-word coincidence is a hit (swap: 10.8%).
- The key is a draft without a second reader (J-6583). Template questions carry part of the record as their cue, which
  favours any embedding search, P included.
- P's pool is the trail's embedding matrix (hidden, dormant and system-note rows left out); A's retrieve uses its own
  pool. The zero for "told" under P is not explained and may be a pool difference.
- One run, one key, one day's store.
