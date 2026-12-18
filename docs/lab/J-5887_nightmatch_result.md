# J-5887 result: embedding shortlist then likelihood re-rank (one run, pass marks from the prereg, not tuned)

219 claims (46 books, 8,760 pairs; 300 not reachable after excluding J-5868 claims, see prereg amendment), pool 40 (1 pos, 10 embedder-nearest, 29 random). Cluster (book) bootstrap 95% CI.
| ranker | P@1 | hit@3 | MRR | AUC | S2F calls/claim |
|---|---|---|---|---|---|
| (a) S1 | 0.050 | 0.087 | 0.151 [0.126,0.178] | 0.711 | 0 |
| (b) S2F all | 0.256 | 0.361 | 0.366 [0.316,0.421] | 0.790 | 40 |
| (c) S1 top-10 then S2F | 0.155 | 0.228 | 0.253 [0.206,0.302] | 0.735 | 10 |
| (d) C12 rank mean | 0.100 | 0.210 | 0.229 [0.188,0.278] | 0.775 | 40 |
c - a MRR +0.102 [+0.073,+0.133] (mark 2 PASS). c vs 0.9 x b: 0.253 vs 0.329 (mark 1 FAIL). c - b -0.113 [-0.152,-0.075].
Positive inside the S1 top-10 for only 82 of 219 claims (37%), which caps (c). Timing: S1 ~11 s/claim (CPU, whole passages), S2F 0.79 s/call (~31 s/claim at 40, ~8 s at 10).
Caveat: 10 of 39 negatives are the embedder's own nearest, so the pool punishes S1 and any S1 shortlist alike; it is a stress test, not the night distribution.

## Own read of 20 random (a) vs (c) top-1 disagreements (seeded, 165 disagreements in all)
Read the first ~330 characters of each passage (passages themselves were scored whole). My judgement of which pick was more related to the claim: (c) better in 7 (#2,3,6,11,12,16,17), (a) better in 7 (#1,5,8,10,14,18,19, several only slightly), neither or tie in 6 (#0,4,7,9,13,15).
By birth label (c) picked the true-book passage in 4 of 20 and (a) in 0, but in 3 of those 4 only I also judged it clearly better. Net: on my reading (c) is not more related than (a) in general. Uncertainty high: one reader, truncated view, the claims are often vague and the passages near-equal. Row file: `docs/lab/J-5887_data/disagree20.json` (holds Du text, uncommitted).
