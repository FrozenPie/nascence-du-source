# PC blue-screens while Du runs: file check, RAM test, dump analysis

## Session timing
- **Session started:** 2026-11-25 18:09:36 UTC
- **Last message before wrap:** 2026-11-26 06:59:13 UTC
- **Wrapped:** 2026-11-26 06:59:14 UTC

## Continue with
- Goal: find out why the PC blue-screens while Du runs, and confirm Du's state files are intact after each crash.
- First action: ask Travis whether the machine survived a few hours with Du running at optimised-default BIOS. If it crashed again, get the new bugcheck code from the System log (Kernel-Power 41 then WER event 1001), and run MemTest86 from USB for 2-4 passes.
- Do NOT redo: the Windows Memory Diagnostic (passed, weak test), the driver-suspect theory (asio3/cpuz/msio64 were only loaded, not on the faulting stack), or a state-file scan from scratch (see Findings).
- This session made no repo changes. The uncommitted files in `git status` belong to other sessions; none were committed from here.

## Summary
The PC bugchecked four times between 11-25 19:22 and 11-26 07:11 (local NZ time) while Du ran, including once 3 minutes after Travis restarted at stock RAM/CPU settings. Du's files looked intact in the partial scan done. The Windows memory test found no errors; dump analysis of two older dumps shows the Windows kernel faulting on corrupted data with no third-party driver implicated. Travis reset the BIOS to optimised defaults and restarted Du as a stress test.

## Decisions
- Travis chose to run the Windows Memory Diagnostic, then to allow a WinDbg download, then to reset the BIOS to optimised defaults and restart Du as a deliberate stress test. No ruling was recorded in the decision ledger.

## Findings
- Bugchecks (System log, local NZ time): 11-25 19:22 0x0A (IRQL_NOT_LESS_OR_EQUAL), 20:41 0x1A (MEMORY_MANAGEMENT), 22:54 0x1A (same parameters as 20:41), 11-26 07:11 0xF7 (DRIVER_OVERRAN_STACK_BUFFER). Minidumps in `C:\Windows\Minidump`, including 11-24 dumps 112426-15031-01 and 112426-15343-01, so crashes began before 11-25.
- Dump analysis with `cdb.exe` plus Microsoft symbols, only the two 11-24 dumps (the three newer ones need an elevated shell): 15031 is 0xF7 in `ntkrnlmp.exe` (`_report_gsfailure`, stack cookie reads as ASCII text), 15343 is 0x0A in `ntkrnlmp.exe` (`KiStartReadyQueueEnumeratorForRescheduleContext`). Both ran under python.exe, which is probably only the heaviest process on the box. No third-party driver on either stack. `asio3.sys`, `cpuz159_x64.sys` and `msio64.sys` were only present in the loaded-module list.
- Pattern: different bugcheck codes, kernel-internal faults on corrupt data, memory-related. This is consistent with unstable RAM, CPU/memory-controller, or PSU, not a single driver. [INFERRED]
- Windows Memory Diagnostic finished 11-26 09:10 with no errors (events 1101 and 1201). It is a weak test and does not clear the RAM.
- A WER event 1001 at 07:20 with no matching Kernel-Power 41 was seen and not read; it was the scheduled memory-test reboot message. [OPEN] Not a crash.
- Du file check (partial, my last scan call was cut off): no live zero-byte state files (only old logs and WAL backups), a state-ring snapshot was written at 07:09 (`data/_state_ring/20261126_070937`), Du's log stops at 22:54 on 11-25 matching that crash, and Du booted cleanly afterward. The JSON-validity scan found 70 bad files but all of the ones I read were under `_crash_recovery_20261120`, `_lab`, or `*.corrupt.*` names, which are old quarantined copies. The scan of live top-level state files was interrupted before it returned. [OPEN] Rerun that live-files-only scan if anything looks wrong.
- `data/night_stall_stack_probe.jsonl` had a torn last line (probe file, low importance).

## Fixes
- None to the repo. Installed WinDbg via `winget install Microsoft.WinDbg` (cdb at `C:\Program Files\WindowsApps\Microsoft.WinDbg_1.2611.4001.0_x64__8wekyb3d8bbwe\amd64\cdb.exe`).

## Open
1. Does the PC crash at optimised-default BIOS with Du running? Blocked on Travis. Next action: note time and bugcheck code of any new crash.
2. If crashes recur, MemTest86 from USB, 2-4 passes, then one-DIMM-at-a-time, then suspect PSU/CPU cooling and voltage. Blocked on Travis crash result.
3. Read the three newer minidumps (11-25 and 11-26). Blocked on admin access. Next action: Travis copies `C:\Windows\Minidump` to `C:\Nascence\scratch\dumps` from an elevated shell, then run `cdb -z <dump> -y srv*%TEMP%\sym*https://msdl.microsoft.com/download/symbols -c "!analyze -v; q"`.
4. After any crash, check Du's state files against the ring before trusting them. Next action: restore from `data/_state_ring`, do not hand-fix.

## Warnings
- Each crash risks a torn state write on Du's files. The state ring (every 20 min) and `.prev` copies are the recovery path. Do not restart Du blindly after a crash without checking.
- Do not commit the other sessions' uncommitted files (`nodes/curiosity_node.py`, `nodes/episodic_buffer_node.py`, `nodes/subconscious_node.py`, `scripts/state_guardian.py`, docs ledgers): they are other sessions' work.
- Du is currently running as a deliberate stress test, at Travis's choice.

## Pointers
- `C:\Nascence\data\_state_ring`
- `C:\Nascence\data\nascence.log`
- `C:\Windows\Minidump`
- `C:\Nascence\docs\session_handoffs\HANDOFF_20261125_005941_mixtral-reroute-wrist-naming-intent-action-census.md`
