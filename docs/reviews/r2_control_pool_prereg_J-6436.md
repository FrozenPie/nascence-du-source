# R2 control pool: pre-registration (J-6436)

Written 2026-12-26 22:03 local (epoch 1798275826), by Claude, BEFORE the instrument was changed or re-read. Not a ruling on D-0523.

## Choice
The **risk-set** pool is the one to read D-0523's defeater on: a train may be a control for a pair matched at step k
if it had not asked (any source) at or before its own step k. The coded pool (no train that ever asked) stays in the
output, reported beside it.

Reason: the coded pool picks controls by what they did later. A train that asks after step k is dropped, and long
trains have more chances to ask, so long trains leave the controls (221 of 1413 long post-10-29 trains left,
F-7635). That biases toward "asking helps".

## What this choice is not
It is not blind. The J-2615 numbers for both pools were seen first (risk-set 66 pairs, 0.439 vs 0.303, p 0.108;
coded 65 pairs, 0.431 vs 0.185, p 0.0015). So the cumulative re-read cannot confirm itself. The fresh read is the
part nobody has seen: G restricted to own-act asks with ts >= 1798275826.

## Reading rule
- Metric, matching and test unchanged: earned length (> 4), 1:1 TF-IDF topic match, +/-7 days, exact sign test.
- D-0523's count stays 40+ own-act pairs; its words are not changed here.
- Fresh read is reported as insufficient below 20 pairs (R2_MIN_N).
- If the two pools disagree, nothing is removed or kept on this document: it goes to Travis as a decide entry.
