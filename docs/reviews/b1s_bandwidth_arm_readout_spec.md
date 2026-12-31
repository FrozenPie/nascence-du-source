# B1s read-out spec: AST_CONTROL bandwidth arm (shadow only) - J-4421

Status: shadow. AST_CONTROL stays False. Nothing is applied and nothing reaches Du (D-0434). Restart-gated.

## What is logged
`data/ast_loop_shadow.jsonl`, rows with `kind="control"`, now carry `arms.bandwidth` and `arms.fixation`
(each arm's own would-be delta, or null) plus `bandwidth_at_decision`. `adjustment` is still the merged,
clamped result. Rows written before this change have no `arms` key and cannot be split; skip them.
`attention_schema_loop.status()` adds `controls_bandwidth_arm` and `controls_fixation_arm`.

## What would count as the bandwidth arm helping
Read after at least 200 bandwidth-arm rows, using the existing `predict` rows as the outcome series.
Compare cycles where the arm fired (narrowed: bw<0.4 asks for lower w_episodic/w_identity; open: bw>0.8 asks for +0.10 w_episodic)
against matched cycles where it did not fire, at the same bandwidth band.
1. Narrowed arm helps if bandwidth 3 cycles later is closer to the 0.4-0.8 band than in non-fired matched cycles (would-be effect: recovery, not collapse).
2. Open arm helps if it does not push the next-cycle fixation rate above the base rate.
3. The arm must be more than the bandwidth mean-reversion predictor already gives for free: compare against the
   naive persistence and mean-reversion baselines (08-29 redesign), not against zero.

## Defeater
Drop the arm (do not flip AST_CONTROL for it) if the fired cycles show no recovery advantage over matched
non-fired cycles at 200 rows, or if the effect disappears once mean reversion is controlled for, or if the
arm fires on fewer than 5% of cycles (too rare to test). Any flip to live is a founder call (decide.py).
