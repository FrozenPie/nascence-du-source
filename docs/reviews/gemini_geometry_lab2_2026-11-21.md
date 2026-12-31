```
# Gemini geometry lab part 2 (2026-11-21 12:52) read-only
== D. Hyperbolicity of memory embeddings ==
fragments sampled 9000, dim 384; abstraction_level counts {np.int64(0): np.int64(8444), np.int64(1): np.int64(525), np.int64(2): np.int64(31)}
Gromov delta (sampled 4-point): max 0.233 mean 0.047, diameter 1.784  ->  delta/diam = 0.130 (0 = tree-like; ~0.25+ = not hyperbolic-friendly)
reference isotropic sphere sample: delta/diam = 0.099
cosine to global centroid by abstraction_level (hierarchy would show as a radial gradient):
  level   0: n= 8444 mean 0.503 sd 0.117
  level   1: n=  525 mean 0.425 sd 0.115
  level   2: n=   31 mean 0.508 sd 0.084
Spearman(abstraction_level, cos-to-centroid) = -0.153

== E. lane2: past-only held-rate prior vs outcome ==
judged held/broke expectations: 5318; overall held rate 0.483
out-of-sample AUC of kNN held-rate for 'will hold': 0.862  (0.5 = no information)
  predicted held-rate [0.0,0.3): n= 1462 actual held 0.11
  predicted held-rate [0.3,0.6): n= 1404 actual held 0.38
  predicted held-rate [0.6,0.8): n=  980 actual held 0.66
  predicted held-rate [0.8,0.9): n=  393 actual held 0.78
  predicted held-rate [0.9,1.0): n=  879 actual held 0.96
expectations with prior >=0.9: 879; of those mentioning 'tick': 153; so the regex covers 17% of the near-certain ones
sample near-certain non-tick expectations: The fire will continue to crackle. | The fire will continue to burn. | The fire will continue to burn. | The fire will continue to crackle. | The fire will continue to burn. | The clock will strike in an hour.
mean surprisal of outcomes under the prior: 0.46 nats (max-entropy coin 0.69)
```
