# Cuts in log lines removed, geometry_tuples NUL fixed, inventory of the 922 remaining cuts for the next session

## Session timing
- **Session started:** 2026-11-30 07:36:12 UTC
- **Last message before wrap:** 2026-11-30 09:38:56 UTC
- **Wrapped:** 2026-11-30 09:38:56 UTC

## Continue with
Goal: get ALL the remaining cuts looked into (founder: "I really want all cuts removed"), by destination, and where something downstream needs the text smaller, work out how (or fix or replace the thing that needs it) instead of cutting. First action: open `docs/lab/cut_inventory_2026-11-30.json` (rows `[file, line, N, destination]`; 922 slices of 20 or more characters in `core/` and `nodes/`) and group it; start with the 527 DICT-VALUE rows (text written into ledger and disk records) and the 149 CALL-ARG rows (find which reach a model). Do NOT re-run the log-line pass (done, three commits), do NOT bulk-delete record or prompt slices without checking each reader, and do NOT touch core/ while Du is running.

## Summary
Du restarted at 21:36 and quit; his console (the REPL shows the same lines as `nascence.log`) was cut hard, so I removed 190 `[:N]` slices from logger calls in three passes. After he went down, the five local lanes and Ramses (LAN-HOST:11444) all answered, and I fixed the NUL-damaged row in `data/geometry_tuples.jsonl`. 922 other slices remain and are inventoried by destination.

## Decisions
- Founder (chat): remove all cuts; where something downstream needs text smaller, find a way or fix or replace that thing. Founder's belief (to check, not verified): cuts that reach prompts were being allowed because the over-budget prompt flag (`PROMPT OVER BUDGET` in `core/model_client._cap_prompt`) surfaced them for review.
- Founder agreed to the NUL fix once Du was down, with a backup.
- Kept on purpose: 8-character id prefixes in log lines (`cycle_id[:8]`, `fragment_id[:8]`): 17 sites, display labels not text cuts.

## Builds
- Commits: `72ff1f43` (26 slices on parenthesised values, e.g. `(output or "")[:60]` in `[CYCLE] complete in`), `831f0ba4` (error-text slices, `logging.getLogger().info` calls, log-only variables in `core/essay_lesson.py` and `nodes/subconscious_node.py`), first pass `c6fb08cf` (137 slices, 27 files), inventory `9e2b88ac`. Earlier today: `3baa4311`, `b46815a0`, `ae91afaf`, `4122b7cf`, `825dddf0`.
- Detection scripts (scratchpad, not committed): AST scan of logger calls whose arguments contain `[:N]`, N of 30 or more, with offsets from the value end; parenthesised values need the slice start taken from the subscript end, not the value end (that was the first pass's miss).
- Checks after each pass: `function_size_ratchet.py check` green, `cut_census.py --check` green, prompt registry OK, all modified modules import.
- The effect needs a Du restart (he runs the old code until then).

## Fixes
- `data/geometry_tuples.jsonl` line 209,822 began with 1,310 NUL bytes followed by a valid tuple row (1,268 bytes). Removed only the NULs; the row is kept. Backup `data/geometry_tuples.jsonl.pre_nulfix_20261130.bak` (287 MB, git-ignored). After: 216,469 rows, 0 bad lines, 0 NUL lines, mapping census `load_rows` returns 153,778 rows. Before the fix the mapping census returned no rows at all (`load_rows failed: Expecting value`).

## Findings
- Hubs after the Ramses restart: :11433, :11439, :11440, :11442, :11445 all returned 200, and Ramses `LAN-HOST:11444/api/tags` returned 200. `data/supervisor.log` shows it detected `dreamer_hub` on :11442 down, killed and relaunched it, healthy in 4.1 s (the auto-reconnection test the founder wanted). [INFERRED] the other hubs reconnected without needing a restart; only the supervisor log line for the dreamer was read.
- Short Du run (21:36 to 21:51): clean boot, no ERROR or WARNING, no `PROMPT OVER BUDGET`. Slept two minutes after boot (`max_wake_ceiling`), as on 11-26 and 11-28. A letter to marcus timed out after 601 s on :11439 and the model client failed over to :11440 at 21:53; the judge1 hub has been slow before (F-5826). A recall retrieve ran 1,060 ms against the 250 ms budget (D-0453 watch). No `[activity]` line and no `data/activity_sighting_shadow.jsonl` yet: no deed was recorded in 12 minutes, so the cat shadow writer is still unread.
- Cut inventory (slices of 20 or more characters): 922 = 527 values in dicts (records), 149 arguments to other functions (some are prompts), 145 assigned to variables first, 51 inside f-strings, 24 returns, 13 concatenations, 13 other. Top files: `core/commitment_ledger.py` 32, `nodes/inner_monologue_node.py` 32, `core/essay_lesson.py` 30, `nodes/subconscious_node.py` 27, `core/closure.py` 26, `core/follow_line.py` 24, `core/guidance_learning.py` 23, `core/pursuits.py` 22. Known remaining examples: `title[:60]` in `nodes/inner_monologue_node.py` ~6966 (also goes to prompts and `write_tablet`), `reason=raw_input[:80]` in `core/orchestrator.py` ~632, `about[:60]` in `core/pursuits.py` ~666.

## Open
1. The cut review itself: group the inventory, trace each DICT-VALUE record slice to its readers (does anything rely on a bounded row?), decide whole text, a separate short field, or fix the reader. Next: the founder's design questions per store, then a tranche per file group.
2. Any cut that reaches a model goes through the founder's no-cut rule: raise it as a prompt-design question, never trim the builder; check `data/nascence.log` for `PROMPT OVER BUDGET` after the next run. Verify the founder's belief about the over-budget flag with `core/model_client.py` `_cap_prompt` and the `# NOCUT-TODO(J-4961)` sites (`grep -rc NOCUT-TODO core nodes`).
3. Cat shadow writer first live read (`data/activity_sighting_shadow.jsonl`), native writer #2, J-5229 and J-5230, J-5226 phase 3 (all in the previous handoff `HANDOFF_20261130_082013_dux1-purpose-reset-native-writer-cat-shadow.md`).
4. Start Du, then check the REPL lines are whole.

## Warnings
- The shared tree may hold other windows' uncommitted work (`docs/*.jsonl` ledgers, `scripts/nascence_cpu_server.py` were modified after my commits). Commit explicit paths only; never `git stash/reset/checkout --/restore/clean`.
- The 287 MB NUL-fix backup sits in `data/` and may be deleted once Du has run a day cleanly.
- Du must be down for any DB copy work (check `nascence.log` for the shutdown line).

## Pointers
- `docs/lab/cut_inventory_2026-11-30.json`
- `core/model_client.py` (`_cap_prompt`), `scripts/cut_census.py`, `CLAUDE.md` section "Text that reaches a model is never cut"
- `data/geometry_tuples.jsonl`, `data/geometry_tuples.jsonl.pre_nulfix_20261130.bak`, `core/mapping_census.py`
- `data/supervisor.log`
- `docs/session_handoffs/HANDOFF_20261130_082013_dux1-purpose-reset-native-writer-cat-shadow.md`
