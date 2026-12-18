---
name: project-nascence-arousal-carried-affect-build
description: "Arousal into carried affect (11-26) — shadow-first build plan under D-1021 A; step 1 shadow value with 40-cycle ceiling built (J-5029), restart-gated; flag AFFECT_SOURCE_AROUSAL stays False"
metadata:
  node_type: memory
  type: project
  modified: 2026-11-26T18:45:47.608Z
  originSessionId: 87e17461-467c-451b-b145-1e0611839e41
---

Plan: `C:\Nascence\docs\staged\arousal_carried_affect_build.md` (small, 2.5 KB; child of `regulatory_loop_closure`).
Read via `estate.py get arousal_carried_affect_build`.

**What it is:** feed human-turn arousal (`core/arousal.py` `level()`) into Du's carried affect, shadow first, with a
ceiling on how long a held value may persist. Ruled D-1021 option A; the read was job J-4942, finding F-5737.

**What the read found (F-5737, Claude's read):** human-turn con_arousal vs llm_arousal r=+0.081 (N=108, CI -0.11 to
+0.27); the earlier +0.207 (F-1841) did not replicate. On human turns `level()` averages 0.81 against the LLM value
0.50, so the flag would lift carried arousal about 0.3 on every human turn and hold it. Stale streaks: median 9,
p90 35, max 98 cycles. D-1021's defeater 2 (weak correlation, no behaviour gain) is effectively met, which is why
the plan does not go straight to the flag.

**State (checked 2026-11-27):** step 1 BUILT as shadow only (J-5029, commit 855b1900, merged to master):
`core/arousal.carried_shadow_tick` (core/arousal.py:244), called from `regime_shadow_tick(affect=...)`, writes
`data/arousal_carried_shadow.jsonl` (real, would_be, delta, held_cycles, reverted). 40-cycle ceiling, just above
p90. The log file did not exist on 2026-11-27: it starts at the next restart.

**Not done:** step 2 (centre `level()` or accept the +0.3 step: Travis's call), step 3 (measure what the would-be
value changes at the light-event gate, F-4010), step 4 (flip `AFFECT_SOURCE_AROUSAL`, only on a new founder ruling).

**How to apply:** do not flip the flag or treat the shadow log as evidence before it has rows from a real boot.
