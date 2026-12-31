# Arousal into carried affect: shadow-first build plan (D-1021 A, J-4942, F-5737)

Status: step 1 BUILT as shadow only (J-5029, branch jobrun/J-5029): core/arousal.carried_shadow_tick, called from regime_shadow_tick(affect=...), writes data/arousal_carried_shadow.jsonl (real, would_be, delta, held_cycles, reverted); 40-cycle ceiling; held state in memory. Booted and writing rows since 2026-11-27. Steps 2-4 not started. Nothing flipped. AFFECT_SOURCE_AROUSAL stays False.

```plan-state
stage: shadow
phase: Step 4 done: AFFECT_SOURCE_AROUSAL on with the human-turn value capped at 0.90 (D-1723, J-6742 merged); no 40-turn hold (D-1733)
verified: 2026-12-31
evidence_read: 2026-12-31
gate: data/arousal_carried_shadow.jsonl >= 1 row from a real boot (MET: 112 rows 2026-11-30)
next: Nothing to build; D-1733 stands.
```


## The read D-0274 asked for (F-5737, Claude read)
- Human-turn con_arousal vs llm_arousal: r=+0.081, N=108, 95% CI -0.11 to +0.27. The earlier +0.207 (F-1841, N=148) does not replicate as a point estimate. Internal turns r=-0.031, N=1013.
- On human turns level() averages 0.81, the LLM value 0.50. The flag would lift carried arousal about 0.3 on every human turn, then hold it.
- Stale streaks: 59, mean 17.2, median 9, p90 35, p95 80, max 98 cycles. LLM arousal is near-stationary (sd 0.13), so a held value drifts little (0.16 at 1-5 cycles, 0.12 at 41+). Holding is not the main risk; the level offset and the weak link are.

## Ceiling (D-1021 asked for one)
Carried arousal may stay held at most 40 cycles (just above p90 of 35). Past 40 the next cycle reverts to the LLM-integrated value (integrate()), so no stale value outlives it. Observed max 98 is 2.5x the ceiling; about 7 percent of streaks exceed 40 (p95 is 80).

## D-1021 defeater status
Defeater 2 (correlation near +0.2 without behaviour gain on a larger sample) is effectively met: the larger sample gives +0.08 and no behaviour gain has been measured. So the plan below does NOT go straight to the flag.

## Build (small, shadow value first)
1. Shadow-only: in core/arousal.py add apply_to shadow that computes what carried arousal WOULD be (level() on human turns, hold otherwise, 40-cycle ceiling) and logs it next to the real value in a shadow jsonl. No effect on state.affect. Helper function, not a block in _run_cycle_impl (function_size_ratchet). Register nothing: no prompt changes.
2. Offset handling: decide before any flip whether to center level() on human turns (subtract the observed gap) or accept the +0.3 step. Founder call, not Claude's.
3. Behaviour read: the only reader of carried arousal named so far is the light-event gate (F-4010). Measure what the would-be value changes there in shadow.
4. Flip = one flag, AFFECT_SOURCE_AROUSAL, only on a new founder ruling after steps 1-3.

## Constraints
No arousal number is ever shown to Du (D-0434). Any label here is Claude's, not Travis's.

## Current State — verified 2026-12-31
- **2026-12-31** (F-8107): J-6759 first live read (F-8107): cap and gate behave as built; the one observed human-turn rise is gone after one internal cycle, as D-1733 (leave it fading) expects. Only 2 human turns since boot.

- **2026-12-28** (F-8050): J-6742 (D-1723): cap 0.90, gate reads real arousal, AFFECT_SOURCE_AROUSAL=True; commit c4fdedac on jobrun/J-6742, live after merge and restart. Follow-up J-6759; open D-1733 (hold vs fade).
- **2026-12-26**: J-6666 (D-1705 b): replay of 776 shadow rows recommends a 0.90 cap on the human-turn value (no row at 1.0, 95% of the rise kept, gate flips unchanged). Cap not built, flag off. Step-4 decision opened for Travis.

- **2026-12-12** (F-6954): Read at 24 human turns (F-6954): human would-be +0.31 over real; light-event gate pass 199 to 253 of 402 internal rows (54 up, 0 down), mostly holds of 10+ cycles; saturation stopped after first boot (1 of 24 human). Centering by the full 0.31 over-corrects. Step 2 raised as D-1485. No flag flipped.
- **2026-12-08**: Read 12-08 (F-6536): 16 of 20 human turns; gate pass 144 to 192 of 280 internal rows, none down. No flag flipped.

- **2026-11-30** (F-6230): Step 3 read done (F-6230): on 5 human turns would-be carried arousal averages +0.43 over real; on internal cycles it lifts the light-event gate pass rate from 51% to 64% (14 of 107 rows flip up, none down); the 40-cycle ceiling held (max 40, 1 revert); 41 of 112 would-be values saturate at 1.0. Only 5 human rows, so the gate effect is thin. No flag flipped.
