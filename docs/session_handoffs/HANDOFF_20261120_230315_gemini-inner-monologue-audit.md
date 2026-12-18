# Gemini audit of nodes/inner_monologue_node.py: six real defects fixed, perf claims measured and declined

## Session timing
- **Session started:** 2026-11-20 22:55:49 UTC
- **Last message before wrap:** 2026-11-20 23:03:13 UTC
- **Wrapped:** 2026-11-20 23:03:15 UTC

## Summary
A pasted Gemini audit of `nodes/inner_monologue_node.py` was checked claim by claim against the code. Four correctness bugs and one task-lifetime bug were real and fixed, a dead line was removed, and the speed claims were timed and declined. Committed as e9588325; Du has not been restarted on it.

## Builds
- Committed as `e9588325` (nodes/inner_monologue_node.py, docs/function_size_baseline.json, findings, thoughts and session_events ledgers). Evidence in F-5461 (first pass) and F-5463 (remainder). The first raw thought is T-0173.

## Fixes
- Rumination retry ran deeds before discarding (verified). The `for attempt in range(2)` loop in `_think` ran `_route_act`, dispatch, the cat and all latches, and only then did the similarity check. New helper `InnerMonologueNode._early_rumination_retry` runs the same check right after the thought is parsed on attempt 0 and `continue`s before any deed. The old post-act check remains as a fallback for an act-replaced thought.
- Hoisted `_sysp` ignored the wander flip (verified). Module constant `_WANDER_SYSP_LINE` is shared with `_build_system_prompt`; `_with_wander_line` inserts it into the already-built prompt at both flip sites. `_sysp` is still built once, so the consume-once feeders (J-3952) are not re-eaten.
- `_train_vecs` leak (verified). Cleared now in the thread-end and error branches of the train close, alongside the stalled/ceiling branch that already did.
- `_pool_thin` unbound in `_enter_sleep` (verified). Bound before the `try` at the `replay_strengthen` block; before, an early failure skipped `_sleep_callback` (no dream, no recovery).
- Unreferenced background tasks (verified). Module-level `_BG_TASKS` set and `_spawn_bg()` now hold `_si.interrogate`, commitment scan, self-implication scan and dwell-release tasks.
- Removed the dead `_lt = locals().get("thought")` line.
- `_think` size: 3602 to 3611 to 3610 lines, both moves recorded with `function_size_ratchet.py accept` (reasons cite F-5461).

## Findings
- The double geometry snapshot is the already documented F-4078 idle/inner_thought twin (header of core/geometry_census.py), not a new bug.
- Speed claims, timed in-process: `_dest_cues` 0.215 ms, `_resolve_hint_topic` 0.085 ms (Python's re cache already holds the patterns); `ORDER BY RANDOM()` query 6.7 ms including connect over 191,569 rows. Gemini's rowid-probe replacement would bias toward rows after id gaps. All declined.
- Left as harmless or cosmetic: doubled `intention` in the peer-question and library-question latches, `_author` docstring placed after code, `_deed_ledger_grounded` readlines (ledgers small).

## Open
1. [OPEN] `_embed` via `asyncio.to_thread` on the hot path: untested design change; needs its own measurement before anyone does it.
2. [OPEN] Du has not been restarted on these fixes; the early-rumination path has only had a helper-level smoke test, not a live run.

## Warnings
- A `core/cat.py`, `core/sensorium.py`, `core/soundscape.py` edit and two other sessions' handoff files were already uncommitted in the tree and were deliberately NOT included in e9588325.
- Gemini's proposed `_reset_train()` helper and the `_think` split were not done: the split is parked (D-0877) and the freeze rule (D-0878) governs new behaviour.

## Pointers
- nodes/inner_monologue_node.py (`_early_rumination_retry`, `_with_wander_line`, `_spawn_bg`, `_WANDER_SYSP_LINE`)
- docs/function_size_baseline.json, scripts/function_size_ratchet.py
