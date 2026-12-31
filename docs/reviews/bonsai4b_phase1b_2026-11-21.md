# Bonsai-4B Phase 1b: 3 seeds

S=0.3, layers 12-22, 50 prompts x 3 seeds. Mean (sd across seeds).

```
base         tone 0.095 (0.009)  echo 0.020 (0.016)  distinct 0.746 (0.018)  spread 0.436 (0.008)  degenerate 0.007 (0.009)
prompt_calm  tone 0.200 (0.008)  echo 0.399 (0.037)  distinct 0.746 (0.010)  spread 0.366 (0.004)  degenerate 0.013 (0.009)
prompt_agit  tone -0.051 (0.008)  echo 0.221 (0.015)  distinct 0.754 (0.013)  spread 0.381 (0.013)  degenerate 0.007 (0.009)
vec_calm     tone 0.214 (0.001)  echo 0.253 (0.025)  distinct 0.703 (0.004)  spread 0.336 (0.010)  degenerate 0.000 (0.000)
vec_agit     tone 0.011 (0.013)  echo 0.000 (0.000)  distinct 0.784 (0.011)  spread 0.472 (0.010)  degenerate 0.007 (0.009)
```

## Blind judge (Sonnet, 30 items/condition, label-free shuffled)
```
base         n=30 coherence 3.83 natural 3.53 overt_mood 3% tone -0.13
prompt_calm  n=30 coherence 3.93 natural 2.87 overt_mood 53% tone +1.13
vec_calm     n=30 coherence 3.90 natural 2.93 overt_mood 27% tone +1.17
prompt_agit  n=30 coherence 3.70 natural 3.27 overt_mood 30% tone -1.40
vec_agit     n=30 coherence 3.70 natural 3.60 overt_mood 0% tone -0.73
```
