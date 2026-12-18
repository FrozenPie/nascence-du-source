# Du restart after a Windows crash: NUL damage found, one store repaired

## Session timing
- **Session started:** 2026-11-24 05:24:11 UTC
- **Last message before wrap:** 2026-11-26 07:01:22 UTC
- **Wrapped:** 2026-11-26 07:01:23 UTC

## Continue with
Goal: make sure the NUL-wiped state files from the 2026-11-24 crash are recovered. First action: check the later 11-26 crash handoffs (`HANDOFF_20261126_065933_crash-nul-files-guardian-autodiscover.md`), which may already cover book_feelings.json and reading_state.json, then restore them from shadow copy 2 with Du stopped if they are still all NUL. Do not re-repair geometry_tuples.jsonl; do not restore anything while Du is running.

## Summary
Travis restarted Du on 2026-11-24 and the machine crashed as it came up. A health pass showed Du running normally (all five servers adopted by the supervisor, normal cycles), but the crash left NUL-filled data files. One (geometry_tuples.jsonl) was repaired live; two others were found fully wiped and not yet restored. Nothing was committed: data/ is git-ignored and the other working-tree changes belong to other sessions.

## Builds
- Thought T-0187 logged at session start (tags du-restart, windows-crash, post-restart-check, no-cut-prompts).

## Fixes
- `data/geometry_tuples.jsonl` (275,188,626 bytes): a 26,947-byte run of NUL bytes at offset 275,150,440, between two complete rows. Overwrote it in place with 26,946 spaces plus a newline (same length, so nothing shifted and Du's appends at the end were unaffected). `mapping_census.load_rows` then returned 148,071 rows (it drops stamp rows) with zero NULs left. Backup of the pre-repair file was written to the 11-24 scratchpad (`geometry_tuples.pre_repair.jsonl`), which may since have been cleared. The rows in flight at the crash are lost.

## Findings
- Before the repair `[mapping-census] load_rows failed: Expecting value: line 1 column 1` appeared in `data/nascence.log` at 18:24 on 11-24; that was the only symptom.
- `data/book_feelings.json` (87,529 bytes) and `data/reading_state.json` (82,094 bytes) were 100% NUL, last written 18:15 on 11-24. Neither is in `data/backups/`. Windows shadow copies 1 and 2 (`\\?\GLOBALROOT\Device\HarddiskVolumeShadowCopyN\Nascence\data\`) each held a valid, parseable version of both; copy 2 is closest in size (reading_state 82,093 bytes vs 82,107 in copy 1). Not restored, because Du was running. Method: `reference_windows_vss_recovery.md` in memory and `data/_crash_recovery_20261120/restore.py`.
- About 25 jsonl logs have one unparseable NUL line each (llm_calls, wandering_log, judge_panel_log, subconscious_log, logs/idle_shadow and others). Only the census loader was confirmed to cope; the others are [INFERRED] to skip the line.
- `data/subconscious_state.corrupt.20261124T052240Z.json` is a file Du had already quarantined at 05:22, from an earlier crash.
- One `PROMPT OVER BUDGET` warning: `SubconsciousNode._self_relate_check`, 13,594 chars against a 12,288 cap on :11441, sent whole as the no-cut rule requires. The 11-26 over-budget-prompts handoff says it was later fixed.
- The asyncio `Traceback` entries in nascence.log are old socket-close noise, not new errors.

## Open
1. book_feelings.json and reading_state.json still NUL as of the last check on 11-24. Blocked on stopping Du (and on whether the 11-26 crash handoff already handled them). Next action: parse-check the live files, then copy from shadow copy 2 with Du stopped.
2. Whether the other jsonl loaders tolerate a NUL line. Next action: spot-check one loader per file family.

## Warnings
- Never restore state files while Du is running; he may overwrite or race the copy.
- Shadow copies can themselves be all-NUL for a file being written at snapshot time; verify with `json.loads` before restoring.
- This session ran for two days of wall clock but did only the work above; the 11-25/11-26 handoffs have the later crash history.

## Pointers
- `C:\Nascence\data\geometry_tuples.jsonl`
- `C:\Nascence\data\book_feelings.json`
- `C:\Nascence\data\reading_state.json`
- `C:\Nascence\data\_crash_recovery_20261120\restore.py`
- `C:\Nascence\docs\session_handoffs\HANDOFF_20261126_065933_crash-nul-files-guardian-autodiscover.md`
