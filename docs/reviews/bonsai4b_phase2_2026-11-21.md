# Bonsai-4B Phase 2: Du gold banks

Bonsai-4B Q1_0, CPU, one run per case (vote5 = 5 samples at temp 0.7).

```
condition         Defeater (14)  Critic strict (9)   Pursuits (10)
greedy               0/14 (u14)           5/9 (u0)       2/10 (u4)
vote5                0/14 (u14)           5/9 (u0)       2/10 (u4)
careful+0.3          0/14 (u14)           5/9 (u0)       1/10 (u8)
careful-0.3          0/14 (u14)           5/9 (u0)       1/10 (u6)
constant guess            11/14                5/9            5/10
27B ref (11-18)  14/14 (T:3,F:11)    4/9 const veto    4/10 (bin 7/10)   [Ternary/1-bit Bonsai 27B]
```
