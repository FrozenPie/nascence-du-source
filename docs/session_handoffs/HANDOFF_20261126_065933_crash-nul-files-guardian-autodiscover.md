# Crash check: NUL-filled state files, partial restore, state_guardian auto-discovery

## Session timing
- **Session started:** 2026-11-25 07:36:06 UTC
- **Last message before wrap:** 2026-11-26 06:59:32 UTC
- **Wrapped:** 2026-11-26 06:59:33 UTC

## Continue with
- Goal: confirm Du is healthy after the 11-25 20:41 crash and RAM change (founder lowered RAM to 2933), and close the NUL-file gap.
- First action: check whether Du and the supervisor were started (`netstat -ano | findstr 1143`, tail `data/nascence.log`). They were still DOWN when this session ended; the founder had not yet said go. Start via `scripts\start_supervisor_detached.ps1` (never plain PowerShell launches, F-0704).
- Do not redo: the NUL scan, the integrity check, or the restore; they are done. Do not restore `thermal_ledger`, `boredom_state` or `moment_state` from anywhere unless an admin shadow copy turns up.

## Summary
Du crashed again at 20:41 on 11-25 (log ends 20:41:00; machine rebooted 20:53 for a RAM change). Five state files were NUL-filled with no copy in the state ring or boot backups. Two were restored from stale lab copies, three quarantined, and `scripts/state_guardian.py` now snapshots every small top-level `data/*.json` so this class of gap closes. Committed as a738cd32.

## Decisions
- Founder chose to restore from stale copies where they exist and let Du default the rest ("if we do not have backups"). Founder asked for a backup mechanism for changed files; I chose extending the existing 20-minute ring over a per-change hook, because writing on every change during a crash adds its own risk. This is my design call, not a founder ruling.

## Fixes
- `data/garden.json` restored from `data/_lab/20261124_181002/garden.json` (15.8 KB; the NUL file was 31 KB, so the garden is about a day behind and may be smaller than the real one).
- `data/satisfaction_state.json` restored from `data/_lab/20261124_181021/satisfaction_state.json`.
- Quarantined (not deleted) to `data/_crash_recovery_20261125/*.nul`: `boredom_state.json`, `moment_state.json`, `thermal_ledger.json`, plus the NUL `garden.json` and `satisfaction_state.json`. Du recreates the three unrestored ones with defaults on first boot.
- `scripts/state_guardian.py`: new `_auto_files()` and `AUTO_MAX_BYTES` (2 MB); `snapshot()` now loops over `STATE_FILES + EXTRA + _auto_files()`. 98 extra files, about 10 MB. Skips names containing `.corrupt.`, `.tmp`, `.prev`, `.bak`, `.light.`. One manual snapshot: 122 copied, 8 linked, 0 skipped. `function_size_ratchet.py check` and `cut_census.py --check` green. Takes effect when the supervisor next starts.

## Findings
- First crash check (about 19:21 stop, restart 20:35): no damage. 31 ring files parse, DB `quick_check` ok. `world_traces.json` shrink is normal turnover; the `patterns.delta.jsonl` shrink looks like compaction into `patterns.json` [INFERRED, delta file not opened].
- Second crash: 5 live files all-NUL, mtimes 20:40-20:41, so the crash hit mid-write. Same mechanism as F-5128 (11-20). `telemetry_owner.stamp` is also NUL, trivial.
- Root cause of the gap: the ring and `backup_memory.STATE_FILES` are hand-kept lists, and these five were never on them.
- No shadow copy was reachable: `vssadmin list shadows` needs admin, `Win32_ShadowCopy` returned empty non-admin, GLOBALROOT probes for ShadowCopy1..399 all FileNotFound. [OPEN] whether admin-visible shadows exist; an admin `vssadmin list shadows` resolves it.
- `thermal_relationship.jsonl` might allow an approximate thermal-ledger rebuild [OPEN, not looked at]. `moment_state` is a row count Du resyncs from `moments.jsonl`.
- No findings-log entries or jobs were filed this session (rollup shows only the wrap event).

## Open
1. Du not started. Blocked on founder go-ahead. Next: run `scripts\start_supervisor_detached.ps1`, verify with `netstat -ano | findstr 1143` and `data\supervisor.log`, confirm the log shows boot without UNREADABLE lines for the quarantined files.
2. Possible admin shadow-copy recovery of thermal_ledger, boredom_state, moment_state and a fresher garden. Blocked on founder running `vssadmin list shadows` in an admin terminal. Next: if a copy predates 20:30 on 11-25, adapt `data/_crash_recovery_20261120/restore.py`.
3. Crash cause unknown. The founder changed RAM speed (to 2933) after this; watch whether crashes stop. Next: if they recur, check Windows event log for WHEA/memory errors.
4. Ring has not yet snapshotted the new files from the supervisor; first scheduled snapshot after supervisor start should list about 130 files (`python scripts/state_guardian.py list`).

## Warnings
- Shared tree: other uncommitted work exists (nodes/*.py, docs ledgers, `public_repo`); I committed only `scripts/state_guardian.py`. Never stash/reset here.
- After Du boots, `garden.json` is a day old and the world may disagree with `garden_life.json` or the ledgers [INFERRED].
- Ring and boot backups are not a substitute for fsync on writers; the five lost files' writers still lack fsync/`.prev` (F-5638 covered other writers). Worth a job if crashes continue.

## Pointers
- `scripts/state_guardian.py`
- `data/_crash_recovery_20261125/`
- `data/_crash_recovery_20261120/restore.py`
- `data/_state_ring/`
- `C:\Users\USER\.claude\projects\C--Nascence\memory\reference_windows_vss_recovery.md`
