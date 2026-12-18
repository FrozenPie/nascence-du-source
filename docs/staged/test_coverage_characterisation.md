# Test coverage: lab-script inventory and characterisation tests for _think / _run_cycle_impl (staged 2026-11-30, J-5274)

**Status:** STAGED. Analysis only; no code changed. Parent: `technical_positioning_audit` Phase 2 (D-0952). Related: `god_function_split` (D-0877, D-0878), which owns the split and `scripts/think_equivalence.py`.

```plan-state
stage: partial
phase: Steps 1-2 built (J-5328, J-5576); Step 3 cycle harness ruled not now (D-1326); Steps 4-5 not started
verified: 2026-12-13
gate: Step 3 not now (D-1326); revisit only on its defeater.
next: none open from J-5722; Step 3 stays not now (D-1326)
```

## 1. Inventory (heuristic, regex over file text, not a run)
865 candidate files: 838 `scripts/_test*`/`test_*`/`*_test.py`, 27 in `tests/`. There is no pytest config; pytest 9.0.3 is installed. Most scripts are standalone (`chk()` plus exit code), not pytest.

| Class | Rule | Count |
|---|---|---|
| hermetic | uses lab_env / tempfile / monkeypatch, no data/, sqlite, http or port text | 251 |
| isolated_but_touches_live_paths | isolates something AND mentions data/, sqlite, http or a hub port | 447 |
| live_touching | no isolation marker, mentions those | 73 |
| pure_or_unmarked | neither | 94 |

Caveat: the 447 class is mostly "mentions the string data/", not "writes live data". It must be read per script before any is run while Du is up. Stale is not measured here (needs import-error check against current modules, run in a throwaway worktree).
`tests/` itself: 8 hermetic, 14 isolated-but-mentions-live, 3 live_touching, 2 pure.

## 2. Seam coverage
Scripts that import `nodes.inner_monologue_node` / `core.orchestrator` or mention `_think` / `_run_cycle_impl`: 49 (16 hermetic, 23 mixed, 10 live_touching). Hermetic 16:
`_test_J-2849_interrupt_cycle_scope`, `_test_J-2912_prompts`, `_test_J-3011_chapter_prompt`, `_test_J-3137_conv_scan_no_license`, `_test_J-3239_week_question`, `_test_J-3267_idle_feeds_offloop`, `_test_J-4170_cons_slot`, `_test_J-4337_conversational_redirect`, `_test_J3168_world_topic_human_gate`, `_test_J3220_read_act_routed`, `_test_J3485_read_act_book_switch`, `_test_cut_bucket3`, `_test_j3212_selfgist_first_person`, `_test_thalamic_gate`, `boredom_redirect_test`, `test_wake_on_human`.
Most exercise helpers or gates (`_should_think`, seed parts), not the body of `_think`. The body is covered by `scripts/think_equivalence.py` (F-5732: 132 blocks, 100 open, 32 gate-closed, 48% of lines, old-vs-old identical, swap/drop controls differ). `_run_cycle_impl` has no equivalent harness: that is the gap.

## 3. Proposed steps
1. One runner, `scripts/run_regression.py` (new, read-only): runs a manifest (`docs/regression_manifest.json`) of scripts one process each with a timeout, sets a temp-dir env, refuses scripts not listed, prints one line per script and exit 0 only if all pass. Single command: `python scripts/run_regression.py`. Add as a check beside the ratchet in plan-maintain.
2. Promote the 16 hermetic seam scripts plus `tests/` hermetic 8 into the manifest after a per-script read confirming no live write (hash canary on data/ before and after, in a throwaway worktree, per the live-store-leak lesson).
3. `_run_cycle_impl` characterisation: build a cycle-level equivalence harness modelled on think_equivalence.py (stub model_client, temp stores, record ordered stage calls and the prompts sent), with swap/drop controls. Prerequisite for any split of it.
4. Stale pass: import each script in a throwaway worktree and list failures; propose archive moves (founder decides).
5. Do not convert the 447 mixed scripts wholesale; promote only on demand.

## 4. Open questions for the founder
Go on Step 1/2? Is a cycle-level harness (Step 3) wanted before the split is un-parked at all (D-0877 is parked)?

## Current State — verified 2026-12-13
- **2026-12-13** (F-7141): J-6076: regression run is plan-maintain step 7g; first real run 22/25, the 3 FAILs are live-data writes (F-7141).

- **2026-12-09**: J-5722 done: test_wake_on_human passes via run_regression.py (commit 888c96f8, F-6762).
- **2026-12-08**: J-5576 closed: Step 3 ruled not now (D-1326, by claude). The one unrun item, test_wake_on_human with Du down, is J-5722.

- **2026-12-08** (F-6584): J-5576 (merge 68170f34, F-6584): both left-out tests repaired and listed in docs/regression_manifest.json; journal test passes, wake test not yet run (Du up, lab_env refuses). Note run_regression.py itself sets LAB_ALLOW_CONTENTION=1 for its children. Step 3 still undecided.
