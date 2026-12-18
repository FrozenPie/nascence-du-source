---
name: project-nascence-test-coverage-characterisation
description: Staged plan docs/staged/test_coverage_characterisation.md: test-file inventory (865, 251 hermetic) and characterisation tests for _think/_run_cycle_impl; analysis only, nothing built
metadata:
  type: project
---

Plan `docs/staged/test_coverage_characterisation.md` (J-5274, 2026-11-30), Phase 2 of `technical_positioning_audit` (D-0952), related to `god_function_split` (D-0877/D-0878).

**What it found:** heuristic regex inventory of 865 test files (838 scripts, 27 in tests/): 251 hermetic, 447 isolated-but-mention-live-paths, 73 live_touching, 94 unmarked. 49 touch the `_think` / `_run_cycle_impl` seam, 16 of them hermetic. `_think` body is covered by `scripts/think_equivalence.py` (F-5732); `_run_cycle_impl` has no equivalent harness, that is the gap.

**Why:** the frozen god functions need characterisation tests before any split; pytest is installed but there is no config and most scripts are standalone chk()+exit code.

**How to apply:** gate is a founder go on Step 1 (runner script) and Step 2 (promote the 16 hermetic seam scripts after a per-script hermetic read). Inventory is heuristic, not a run; staleness not measured. Read the plan via `estate.py get test_coverage_characterisation`.
