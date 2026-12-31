# Bonsai-4B Phase 2: Du gold banks (with output-schema hint appended to the system prompt)

Bonsai-4B Q1_0, CPU, one run per case (vote5 = 5 samples at temp 0.7).

```
condition         Defeater (14)  Critic strict (9)   Pursuits (10)
greedy               13/14 (u0)           5/9 (u0)       2/10 (u0)
vote5                13/14 (u0)           5/9 (u0)       2/10 (u0)
careful+0.3          11/14 (u0)           5/9 (u0)       3/10 (u0)
careful-0.3          13/14 (u0)           5/9 (u0)       2/10 (u0)
constant guess            11/14                5/9            5/10
27B ref (11-18)  14/14 (T:3,F:11)    4/9 const veto    4/10 (bin 7/10)   [Ternary/1-bit Bonsai 27B]
```
