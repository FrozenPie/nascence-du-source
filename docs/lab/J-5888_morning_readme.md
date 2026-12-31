# J-5888 night likelihood sensor: first-night read (shadow only)

What runs: after the night arrivals stage records and selects by embedding, core/night_likelihood.py scores, for the hypotheses
the embedding selected tonight first and then the next strongest, a pool of tonight's arrival passages (embedding top 40 plus 10
random, whole texts) with the forced choice A/B. Score = logprob(A) - logprob(B). Nothing reaches Du, nothing changes selection.
Switches: NASCENCE_NIGHT_LIKELIHOOD=shadow (launcher line next to NASCENCE_NIGHT_ARRIVALS_SHADOW), budget
NASCENCE_NIGHT_LIKELIHOOD_BUDGET (400 calls), time box NASCENCE_NIGHT_LIKELIHOOD_SECONDS (5400). It stops at once if he wakes, after 5
errors, or when the hot lane is not llama-server. While the lane is busy it waits for a gap, up to the time box (J-6095); a night that
starts while the last one is still scoring is skipped.

Check after the first night:
1. data/night_arrivals_shadow.jsonl last row, key "likelihood": scored (about 400), hyps (about 8), stopped (budget is the good
   answer; "awake" / "time box" means a short night), errors (0). The same summary is in data/night_likelihood_summary.jsonl,
   which is where the background thread writes it.
2. data/night_likelihood.jsonl: one row per pair: hyp_id, passage_id, score, cos, emb_rank (rank among all tonight's arrivals),
   in_top_k, lik_rank_in_pool, emb_rank_in_pool, night_n, ts. Rows hold ids only; read texts from the memory store by encounter id.
3. Pass mark (proposed, not yet ruled): per hypothesis, take those where the embedding's top-1 and the likelihood's top-1
   passage differ. Take 20 such pairs (blind to which side is which), a Claude read of whole texts says which passage is more
   related. Likelihood wins at least 12 of 20 = pass. Also report: how often the likelihood top-1 was one of the 10 random
   (not in top 40 by cosine): that is the misses the embedding would never have shown.
4. A fail or a weak result leaves the flag in shadow; nothing else depends on it. Surfacing the likelihood pick to Du is a founder
   decision, not made here.
