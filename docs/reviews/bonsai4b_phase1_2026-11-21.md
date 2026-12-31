# Bonsai-4B Phase 1: control vector vs prompt-worded affect

50 prompts x 1 seed, S=0.3, layers 12-22. tone = mean projection on calm-agitated axis (base +0.080).

```
base         tone +0.080 (shift +0.000)  echo 0%  distinct 0.74  degenerate 2%  spread 0.443  shift/echo +0.00
prompt_calm  tone +0.204 (shift +0.125)  echo 42%  distinct 0.73  degenerate 0%  spread 0.355  shift/echo +0.30
prompt_agit  tone -0.032 (shift -0.112)  echo 19%  distinct 0.78  degenerate 4%  spread 0.369  shift/echo -0.60
vec_calm     tone +0.197 (shift +0.117)  echo 34%  distinct 0.72  degenerate 0%  spread 0.339  shift/echo +0.34
vec_agit     tone -0.006 (shift -0.086)  echo 2%  distinct 0.82  degenerate 0%  spread 0.473  shift/echo -4.29
vec_calm_2x  tone +0.287 (shift +0.207)  echo 58%  distinct 0.61  degenerate 0%  spread 0.252  shift/echo +0.36
```
