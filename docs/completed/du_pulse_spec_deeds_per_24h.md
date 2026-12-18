# du-pulse spec 2/4: deeds per 24 h from hands_trace (J-4914, from S-0026 / J-4695)
Status: SHIPPED (J-5356, D-1169): scripts/du_pulse_deeds.py, wired into scripts/du_pulse.py. First real read 2026-12-08.

```plan-state
stage: shipped
phase: built and read once
verified: 2026-12-08
next: Closed 2026-12-08 (founder). Nothing owed.
cluster: 8
```


## Ask
A pulse line giving how many deeds (acts that actually fired) Du performed in the last 24 h, by kind, with the prior 24 h beside it.

## Inputs
`data/hands_trace.jsonl` (`core/hands.py:31` `_TRACE`; writer documented at hands.py:18). Row fields: `ts`, `cycle`, `thought`,
`intention`, `act_kind`, `act_object`, `acted` (list of hands that fired), `hands`, `unanswered_deed`.
Size today: 71,091 rows. A whole-file read is too heavy per pulse; read the tail (the `_tail_jsonl` pattern in `buses.py`,
or seek from the end until `ts` < now-48h).
Snapshot of kinds by first `acted`: none 55,363; observe 6,489; move 3,929; look 2,753; write 712.

## Definitions to fix before building
- deed = row with non-empty `acted`.
- intended-but-refused = `act_kind` set and `acted` empty (the "refused acts ~0.4% of deeds" census, J-4965..J-4967, used this split).
- `unanswered_deed` true rows are reported separately, not counted as deeds.

## Output shape
`deeds 24h: 118 (observe 40 · move 38 · look 30 · write 10) vs prior 24h 96 · intended-not-done 3 · unanswered 1`
Helper `_g_deeds_24h()` returns `{"now":{kind:n}, "prior":{kind:n}, "refused":n, "unanswered":n}` so the regression-alarm block
(du_pulse.py ~1678-1771) can reuse it.

## Cost
Tail read of 1-3 MB, tens of ms. No model call. About 40 lines in du_pulse.py, no core change.

## Risk
Low. `ts` is epoch seconds. A pulse run during a Du outage reads zeros; print "Du not running" (reuse the liveness line) so zero is not read as idle.
Outside gauge only: Du never sees it (D-0434).

## How it would read
Gives the "world acting fell ~35% to 3%" kind of drift (spark-and-loops plan) a daily number without a hand script.
