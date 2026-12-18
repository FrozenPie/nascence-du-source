# FIX_R1: fixes for review R1 (2026-12-02)

Every claim below is verified (code read, compiled, tests run) unless marked inferred.
Tests: `tests/test_flow_wave0.py, 1B, 1C, 1D, 1E, 2A, 2B`: 166 passed. `py_compile` clean on every touched file.
Off path: no fix changes a string, call order or stored row with the switches off (the new deed keywords expand to `{}`).
`_think`: net 0 lines from this pass (19 lines edited in place). AST length now 3602, git HEAD 3601 (the +1 is the build's, defect 8).

| # | State | Where | What was done |
|---|---|---|---|
| 1 | fixed | `nodes/idle_thought/after_thought_bind.py:198` (`_hold_background`), call at `:285` | The reply scan is no longer awaited. The awaitable is scheduled with `asyncio.ensure_future`, held in `_bg_tasks`, and its done-callback drops the reference and logs an exception at debug. A coroutine that cannot be scheduled is closed. |
| 2 | fixed | `core/wandering.py:117, :195`; `nodes/inner_monologue_node.py` deed sites | `asked` is False unless the caller passes it (`asked_basis` = `default`); `_ASKED_MODULES` removed. 19 deed sites inside `_think` now pass `**self._flow_deed_meta(...)` on the same line (no line added): cat react 4733, listen 4771, keep 4782 and 4797, name 4811, the four moves 4853-4885, look 4954, fire 4986, tea 5007, water 5042, sow 5061, beachcomb 5094, gather 5117, fetch 5156, library browse 5475, librarian ask 5521. Left not asked on purpose (narration, a refusal, or my own memory, not a world answer): 5385 chapter excerpt, 5655 too dark, 7204 journal, 7235 cannot write, 7337 wrote it out, 7379 evidence recall, 7423 / 7445 / 7449 search of my own writings. The lead may want 7379 and 7445-7449 ruled the other way. |
| 3 | fixed | `core/percept_ledger.py:112` (`_one_row_per_percept`), used in `flush` at `:174` | Rows with the same non-empty text become one row at flush. The named family wins over `trail` / `hands`, then the row that says more; empty fields are filled from the other rows, `asked` is true if any said so, `ts` is the earliest. Rows with no text (fragment stamps) are untouched; the caller's rows are not changed, so the deed record still sees every row. `core/sensorium.py` was not edited. |
| 4 | fixed | `core/cycle_fragment.py:214-218`; `core/orchestrator.py:3323` | `NonLiveWriteError` from `_log_affect` is re-raised. `_persist_cycle` (not the frozen function) re-raises it too, otherwise its broad except would have run the legacy path and stored the turn a second time. |
| 5 | fixed | `nodes/inner_monologue_node.py:6813-6818` (`_flow_deed_fired`) | An `("intention", ...)` pair (let go, or a `deed_told` line) no longer counts as fired. `"intention"` is also taken out of `acted`, because `_think:4675` adds every dispatched family to `_acted`; without that the reviewer's one-line fix had no effect. |
| 6 | left | reflection and voice nodes | Lead's decision: the removed unused imports stay. |
| 7 | fixed | `nodes/inner_monologue_node.py:3092`, `:6784`, `:6797` | The mood vector is read inside `_flow_store_told` after the switch check; `_flow_after_bind` passes `mid=None` (the helper reads the moment itself, only under a ledger switch); `_flow_attempt_reset` returns before touching anything while `deed_once` is off. |
| 8 | not mine | `_think` | Lead runs `function_size_ratchet.py check` and `accept`. |
| 9 | not fixed | `core/guidance_learning.py:145-146, :341` | Mixed person in the capture prompt is a founder wording call. |
| 10 | no fix | `core/flow_switch.py:133` | Note only, as the review says. |
| 11 | fixed | `core/dispatch.py:385, :408` | The two stale docstring sentences now name the real caller. |
| 12 | left | `_flow_look_expected`, `moment.reserve_mid` | Dead code left for the lane that owns it. |
| 13 | no fix | sense modules, `cat.py`, `dispatch.py` | No lock added; harmless off, worst case a lost id on. |
| 14 | not fixed | `core/reply_commitment_scan.py` | Outside my files (another agent owns it). Still open: `coro.close()` in the except. |

## The held storm arrival (`core/sensorium.py:3006`), traced, no change

The wrack is written to `state["shore"]["washed_up"]` before the held check (`:2995`). It is not lost: the shore scene line
says it when he is there (`:1883-1886`, "Up the strand, ...") and so does a look at the tideline (`:2018-2019`). What is
dropped under `earned_only` is only the one-time sentence that tells him, from elsewhere, to go and look. That sentence is
worded from off the shore, so delivering it once he stands there would be wrong; nothing was changed.

## Tests changed

- `tests/test_flow_1C.py`: `test_asked_inferred_from_caller_module` became `test_asked_is_never_inferred_from_caller_module`;
  the merge test's monologue call passes `asked=True`; two new tests (one row per percept, reply scan not awaited).
- `tests/test_flow_2A.py:142`: the source-line assertion follows the new `_flow_store_told(msg)` call.

## For the lead

- `function_size_ratchet.py check` then `accept` for `_think` (+1 against HEAD, all from the builds).
- Not verified: the 19 new deed keywords were compiled and each name read in scope, but no test drives those `_think` lines.
- `core/orchestrator.py` gained two lines in `_persist_cycle`; the review did not name it for editing, the fix for 4 needs it.
