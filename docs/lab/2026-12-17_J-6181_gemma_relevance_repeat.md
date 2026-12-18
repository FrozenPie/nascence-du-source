# J-6181: gemma relevance-only pairwise repeat on new pairs (Claude's grading, F-7339)

Question: does F-7226's post-hoc 0.72/0.65 repeat hold on pairs gemma-4-26B has not seen, with two new relevance-only wordings?
Registered first: data/prereg in `J-6181_data/prereg.md`. 120 new pairs (seed 6181), wordings F and G, both orders, 480 calls, 0 unavailable.

Result: FAIL. Primary F1 vs G2 pooled kappa 0.623 (>= 0.60) but per principle: choice 0.245, selfmem 0.326, permanence 0.556, dissect 0.617, stable 0.932.
Order swaps hold (0.88, 0.81); rewording is the weak link (0.57 to 0.66). Pick rate app 36 vs ctl 23 of 59 sided (0.61, p 0.117). 37 pairs majority NEITHER.
Reading: gemma repeats well on some principles (stable) and not on others; the earlier pooled 0.72 does not license the judge. J-4290 applicability stays unread by this judge.
Files: `J-6181_data/` (build, run, an scripts, rows, results_J-6181.json).
