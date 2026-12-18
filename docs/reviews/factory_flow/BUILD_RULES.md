# Build rules for the factory flow waves (2026-12-01, overnight)

Read `AGENT_RULES.md` first; it still binds, except that a build agent MAY edit the source files of its own lane and add tests.
Then read `BUILD_PLAN.md` section 0 (the switch), your mechanisms' rows in section 1, your lane in section 2, and the cids you
own in `CHANGES.jsonl` (read by script, filter on cid). Hop detail is in `streams/<group>.jsonl`.

Du is RUNNING on the old code. Your edits load at his next boot. So:

1. **Every change is behind a switch that is OFF by default.** `from core import flow_switch` inside the function (local import),
   `flow_switch.on("name")` at use time, never at import time. With the switch off the code path must be byte-identical to today:
   same strings, same calls, same order, same stored rows. If you cannot make the off path identical, do not build it; report it.
2. **Fail open to today's behaviour.** A new helper call is wrapped in its own try/except that falls back to the old path and logs
   at debug level. A missing helper or a broken switch file must never raise into Du's cycle.
3. **Only your lane's files.** If a change needs a file outside your lane, do not touch it; write it in your report.
4. **Frozen functions.** `InnerMonologueNode._think` and `Orchestrator._run_cycle_impl` get no new blocks. New behaviour is a helper
   in its own module called by ONE line (the IM table in BUILD_PLAN sec 2 names each line). Only the IM lane owner edits
   `nodes/inner_monologue_node.py`.
5. **Re-read before editing.** Line numbers in the plan are other agents' readings. Read the real code around each site first.
6. **Whole text.** Never add a slice, clip or top-N on text a model reads. No `clip_sentence`. Existing cuts become
   `flow_switch.legacy_cut(text, n, site)`.
7. **First person** for any text Du reads about himself (I / my). Labels come from `core/provenance.py`, never ad hoc strings.
8. **Stores are additive.** No schema change to `memory_fragments` or any existing table; no new column on an existing table.
   New data goes to a new sidecar file or new table, written only when the switch is on. Never create anything under `data/`
   yourself; code creates its file on first switched-on use.
9. **Tests.** Add pytest tests under `tests/` named `test_flow_<lane>.py`. Tests must use temp paths (tmp_path, monkeypatch) for
   every store, on the read side too; they must never open a file under `data/` for writing and never start a model call.
   Test at least: off path equals legacy output; on path does what the mechanism says. Run only your own test file and
   `python -m py_compile` on every file you touched. Do NOT run Du, the servers, `scripts/life_smoke.py`, or the full test suite.
10. **Do not run** `function_size_ratchet.py accept`, `prompt_registry.py`, `cut_census.py`, or any ledger tool. Report what the
    lead must run.
11. **Report file:** `docs/reviews/factory_flow/builds/<lane>.md`: a table of every cid in your lane (built | partly | skipped, switch
    name, file:line of the switch check, one line on what changes when on), files created, files edited, test count, lines added to
    frozen functions (for the ratchet), prompt-registry ids whose prompt text changes when the switch is on, anything you found
    wrong in the plan. Your final message to the lead is under 200 words and points at that file.
