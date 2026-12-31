# DuX1 relation retest at up to 60 questions per cell (J-5219, lab, 2026-12-13)

Author of every truth rule, threshold and reading: Claude. No founder, human or GPT label. No model call. Du was down.
Order: `J-5219_data/PREREG.md` committed first, then questions, leakage, freeze (sha256 sidecar), run. Code: `scripts/dux1/j5219_*.py` plus the J-5211 leak, retest and analyse scripts unchanged.

## Data
New DB copy, 210,092 fragments, graph rebuilt (validator 0 errors, round trip 0 mismatches in every family). 655 questions, none shared with J-5211. 60 per cell except KP|L 36 and KP|DF 39 (all that are eligible). Canaries `guard_before.json` / `guard_after.json`: identical (before was taken after the DB copy and graph build, which only read).

## Result
- **No gain in any of the 17 cells.** Under the pre-registered rules none could be: leakage gave FLAG to 16 cells and PASS only to KP|DF, and KP and DR truth are not independent (J-5220). TI|DF, unflagged at n=12, is flagged here (embedding check).
- The intervals are now narrow, and most arms sit at zero.
- TI|CH is the one exploratory positive left: +0.067 [+0.017, +0.134], 5 better, 0 worse (was +0.25 on 3 of 12). The arm's R@10 (0.067) is about the same-origin random level (0.058), and plain word match (A, 0.112) and arm `a` E_hold (0.075) are higher.
- TI|SV with all ledger rows +0.056 [+0.006, +0.117]; without shadow and dream rows +0.039 [+0.000, +0.089]. Also at the random level.
- Relations that hurt, interval below zero: KP|DF -0.197 (the PASS cell), SRC|SV -0.104.
- DR|EN and DR|MO rise by 0.005 to 0.010 (truth not independent).
- Temporal-only control: 0.95 to 0.96 on KP, 0.26 to 0.46 on SRC, 0.03 to 0.08 on DR, 0.00 on TI.

## Both sets (D_hold R@10, arm minus base, 95% bootstrap; not pooled)
| cell | n old/new | verdict old/new | rT new | D_hold(a) new | D_hold arm new | T_time | null origin | arm minus a, old | arm minus a, new | E_hold minus a, new |
|---|---|---|---|---|---|---|---|---|---|---|
| DR|CH | 12/60 | FLAG/FLAG | 0.077 | 0.027 | 0.037 | 0.034 | 0.009 | +0.000 [+0.000, +0.000] | +0.010 [-0.013, +0.034] | -0.005 [-0.013, +0.000] |
| DR|DF | 12/60 | FLAG/FLAG | 0.101 | 0.047 | 0.053 | 0.047 | 0.004 | +0.017 [+0.000, +0.050] | +0.007 [-0.010, +0.027] | +0.001 [-0.011, +0.013] |
| DR|EN | 12/60 | FLAG/FLAG | 0.029 | 0.075 | 0.085 | 0.075 | 0.009 | +0.000 [+0.000, +0.000] | +0.010 [+0.000, +0.023] | +0.000 [+0.000, +0.000] |
| DR|L | 12/60 | FLAG/FLAG | 0.088 | 0.054 | 0.057 | 0.053 | 0.006 | +0.000 [+0.000, +0.000] | +0.003 [-0.021, +0.030] | -0.003 [-0.017, +0.010] |
| DR|MO | 12/60 | PASS/FLAG | 0.080 | 0.067 | 0.072 | 0.067 | 0.011 | +0.008 [+0.000, +0.023] | +0.005 [+0.001, +0.011] | -0.001 [-0.010, +0.007] |
| KP|CH | 12/60 | FLAG/FLAG | 0.071 | 0.942 | 0.912 | 0.953 | 0.000 | +0.083 [+0.000, +0.250] | -0.030 [-0.077, +0.011] | -0.028 [-0.050, -0.006] |
| KP|DF | 12/39 | PASS/PASS | 0.000 | 0.936 | 0.739 | 0.962 | 0.001 | -0.250 [-0.500, -0.056] | -0.197 [-0.333, -0.060] | -0.017 [-0.043, +0.000] |
| KP|L | 12/36 | FLAG/FLAG | 0.130 | 0.917 | 0.899 | 0.936 | 0.000 | -0.083 [-0.250, +0.000] | -0.019 [-0.056, +0.000] | -0.028 [-0.056, +0.000] |
| SRC|EN | 12/60 | FLAG/FLAG | 0.000 | 0.447 | 0.443 | 0.456 | 0.000 | +0.000 [+0.000, +0.000] | -0.004 [-0.013, +0.000] | +0.000 [+0.000, +0.000] |
| SRC|L | 12/60 | FLAG/FLAG | 0.078 | 0.257 | 0.253 | 0.257 | 0.000 | -0.021 [-0.062, +0.000] | -0.004 [-0.021, +0.008] | -0.017 [-0.033, -0.004] |
| SRC|SV (SVnsnd) | 12/60 | FLAG/FLAG | 0.029 | 0.394 | 0.290 | 0.415 | 0.000 | -0.132 [-0.243, -0.028] | -0.104 [-0.163, -0.050] | -0.021 [-0.042, -0.004] |
| TI|CH | 12/60 | FLAG/FLAG | 0.071 | 0.000 | 0.067 | 0.000 | 0.058 | +0.250 [+0.000, +0.500] | +0.067 [+0.017, +0.134] | +0.017 [-0.033, +0.069] |
| TI|DF | 12/60 | PASS/FLAG | 0.000 | 0.000 | 0.000 | 0.000 | 0.058 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| TI|EN | 12/60 | FLAG/FLAG | 0.000 | 0.000 | 0.000 | 0.000 | 0.058 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| TI|L | 12/60 | FLAG/FLAG | 0.000 | 0.000 | 0.000 | 0.000 | 0.058 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | -0.033 [-0.083, +0.000] |
| TI|MO | 12/60 | FLAG/FLAG | 0.000 | 0.000 | 0.000 | 0.000 | 0.057 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| TI|SV (SVnsnd) | 12/60 | FLAG/FLAG | 0.073 | 0.000 | 0.039 | 0.000 | 0.058 | +0.083 [+0.000, +0.250] | +0.039 [+0.000, +0.089] | -0.001 [-0.051, +0.049] |

## Limits
No multiple-arm correction. Truth is a rule over stored edges or columns, not human relevance. SRC counting is capped at the first 3,000 ranked queries. Query class i 470, ii 185.
Full tables: `J-5219_data/retest_tables.md`, `gain_rules.txt`, `retest_summary.json`, `retest_results.json.gz`.
