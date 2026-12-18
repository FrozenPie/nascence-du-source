# J-5887 pre-registration: night matching, embedding shortlist then likelihood re-rank (written before any scoring)

Founder D-1429 ("match by meaning at night"). Follow-up to J-5868 / F-6871. Offline lab, Du stays down, calls only to llama-server :11433.
Script: `docs/lab/J-5887_shortlist_rerank.py`. Data (holds Du text, uncommitted): `docs/lab/J-5887_data/`.
Labels: birth source only (the book the claim was born from). No human labels. The check on top is the author's own reading of 20 random
(a) vs (c) disagreements, reported with stated uncertainty.

## Sample
New seeded sample, seed 5871, 300 claims (claims whose id is in the J-5868 sample are excluded; up to 6 per book, same eligibility as J-5868:
book-born claims, passages origin reading/book, length >= 300 chars, passage timestamp before claim birth). Pool per claim: 40 passages =
1 same-book positive + 39 other-book, of which 10 = the other-book passages with highest cosine to the claim on the stored fragment vectors
(the embedder's nearest) and 29 random other-book. Whole passages and whole claims only; nothing cut.

## Rankers
(a) S1 alone (whole-text multilingual MiniLM cosine, J-5868 `embed_whole`). (b) S2F alone on all 40 (forced-choice A/B logprob, J-5868 prompt).
(c) shortlist: S1 top-10 of the 40, S2F re-rank of those 10, the other 30 follow in S1 order. (d) C12: mean of within-claim normalised ranks of S1 and S2F over all 40.
Metrics: precision@1, hit@3, MRR, AUC (positive vs 39 negatives), bootstrap CI (cluster = book, 2000 resamples, 95 percent), S2F calls per claim, seconds.

## Pass marks (fixed now)
1. (c) MRR >= 0.90 x (b) MRR, with <= 10 S2F calls per claim (against 40 for b).
2. (c) MRR - (a) MRR >= 0.05, paired cluster-bootstrap 95 percent CI excluding 0.
Both must hold for "shortlist-then-rerank is worth building". No tuning after seeing results; one run. Caveat stated in advance: 10 of 39 negatives are
chosen by the same embedder that forms the shortlist, so the pool is adversarial to (a) and (c) alike; the pool is a stress test, not the night distribution.

## Amendment before scoring (sample size)
Build found only 219 eligible claims (46 books) once the J-5868 claims were excluded and the 6-per-book cap applied, not 300. All 219 are used (8,760 pairs). Pass marks unchanged.
