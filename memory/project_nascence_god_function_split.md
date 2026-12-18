---
name: project-nascence-god-function-split
description: Plan on splitting Du's god functions _think and _run_cycle_impl; split PARKED 2026-11-20, active track is the freeze rule, size ratchet and bug-count read (D-0877, D-0878, F-5127)
metadata:
  type: project
---

Plan `docs/staged/god_function_split.md` (T-0153; findings F-5125 sizes, F-5126 UDMS baseline, F-5127 bug count). `InnerMonologueNode._think` is 3,598 lines and `Orchestrator._run_cycle_impl` 1,525, each growing about 6% per two weeks. D-0877 (split Phase 0) closed not-as-framed; D-0878 ruled go on the freeze: rule in C:\Nascence CLAUDE.md, `scripts/function_size_ratchet.py check` must exit 0 before a session ends, new behaviour goes in `nodes/idle_thought/` helpers.

F-5127: 9 of 69 classified defects were structure-caused (about 14 percent), all in `_think`, all silent; `_run_cycle_impl` had none. The split reopens only on evidence (bug-count read plus the standing equivalence harness used on real edits). Harness build is job J-4424, not built. Existing harness base: `scripts/test_idle_offloop_equivalence.py`.

**Why:** founder judged the full split a dangerous massive operation; the inner monologue is a protected base system.
**How to apply:** never add a block to `_think`; write a helper and call it in one line.
