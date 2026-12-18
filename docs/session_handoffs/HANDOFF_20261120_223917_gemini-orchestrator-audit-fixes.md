# Gemini orchestrator audit: verified, two bugs fixed, two speedups built

## Session timing
- **Session started:** 2026-11-20 22:20:25 UTC
- **Last message before wrap:** 2026-11-20 22:39:16 UTC
- **Wrapped:** 2026-11-20 22:39:17 UTC

## Summary
Travis pasted a Gemini audit of `core/orchestrator.py`. Each claim was checked against the code, two real bugs were fixed, the plausible speed ideas were benchmarked, and the two worthwhile ones were built. Everything is committed as 371b5c84; Du has not been restarted onto it.

## Findings
- F-5457 (recorded without `--session`, so absent from the rollup): Gemini claim A is real. `_retrieve_memory` set `state.memory_fragments = fragments + _added` from the pre-balance local list, discarding `_deep_recall_balance`'s additions whenever the associative trail added anything. Claim C is real (per-cycle tasks never leave `_background_tasks`). Claim D is wrong: `pipeline_stage_shadow._record` flushes automatically on the voice stage. Claim B (human cycle overlapping an internal one) is documented intent, not a new bug.
- F-5458: measured on a copy of `data/memory/nascence.db`. Worth it: `_load_recurring_patterns` full-scanned a 9.9 MB log every cycle because `THIN_ATTRACTOR` is False (91 ms vs 0.1 ms reversed), and the six observe-only recall shadows cost about 2.3 s per turn (m2 and lenses 1-3 about 0.56 s each) inside a `retrieve_memory` stage with live median 5.1 s of a ~65 s human wait. Not worth it: `_embed` is 15 ms per call (~75 ms per cycle), and `retrieve_affective`/`retrieve_epoch` total about 0.23 s.
- F-5459: implementation record, plus a test that running `store.retrieve` and the associative trail concurrently in threads gives no speedup (773 ms vs 778 ms, identical results 8/8). [INFERRED] a shared GIL or pool lock; not isolated.
- Lens 2 already shows a small real gain from extra recall (F-5451, +0.017, 59% of retrievals identical to greedy), so "more information" via wider recall is marginal so far.

## Fixes
- `core/orchestrator.py` `_retrieve_memory`: trail merge now extends `self.state.memory_fragments`.
- `core/orchestrator.py` `_track_task` (new method): finite per-cycle tasks (decomposed critic shadow, reentry shadow, symbol-evolution tablets) leave `_background_tasks` when done.
- `core/orchestrator.py`: the six shadows are now one tracked background task; `_load_recurring_patterns` uses the reverse reader.
- `core/recall_shadow_bg.py` (new): `run_recall_shadows` (same order, module lock so cycles never overlap) and `recent_jsonl_records` (newest-first, stops at the cutoff; output identical to the old scan on 5 windows x 2 chunk sizes).

## Open
1. Restart Du onto commit 371b5c84, then check one live cycle: shadow logs still fill, `retrieve_memory` stage time drops. Next action: founder restarts; read `data/pipeline_stage_shadow.jsonl`.
2. Further Gemini ideas not built: stage-hook registry (collides with the `_run_cycle_impl` freeze rule, needs helper modules), single-writer async log queue, regex phrase scans, `contextlib.suppress`. [OPEN] unmeasured.
3. Wider-recall test: log the union of live set, trail and lenses against what Du actually uses. Not started.
4. Parallel retrieval needs process-level or lock-level work before it can help; thread `gather` does not.

## Warnings
- My benchmarks wrote roughly 30 rows into the live `data/retrieve_latency_probe.jsonl` (`store.retrieve` writes it without the fence). Rows from ~22:25-22:35 UTC with `pool_rebuilt: false` are mine. Not edited.
- The size ratchet is green; `_think` and `_run_cycle_impl` were not grown.
- Other uncommitted ledger changes (findings, thoughts, session_events, skill_suggestions) were left for the ledger commit.

## Pointers
- `core/recall_shadow_bg.py`, `core/orchestrator.py` (`_retrieve_memory`, `_track_task`, `_load_recurring_patterns`)
- Benchmark script: `C:\Users\USER\AppData\Local\Temp\claude\ec905e32dfc14b49\47d25ad7-c025-41b2-9069-5054e0dab27c\scratchpad\bench\bench1.py` (may be cleared)
- Thought T-0169; findings F-5457, F-5458, F-5459
