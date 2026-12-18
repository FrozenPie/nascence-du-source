# Overnight check on Du, supervisor restarted, launcher log bug fixed (second handoff of this session)

## Session timing
- **Session started:** 2026-11-23 05:26:53 UTC
- **Last message before wrap:** 2026-11-23 19:48:32 UTC
- **Wrapped:** 2026-11-23 19:48:32 UTC

## Summary
Continuation of `HANDOFF_20261123_091727_cuts-everywhere-blind-packs-rulings-panel-stop.md` (read that one first; this file only covers what happened after it). Du ran overnight from 22:18 local on 11-23 and looked healthy at 08:00 on 11-24; the supervisor had stopped silently, I restarted it, and found and fixed a bug that made a detached supervisor write no log.

## Fixes
- `scripts/start_supervisor_launcher.ps1` (commit c0e409a8): the launcher used a bare `$proc.WaitForExit()`, which blocks the pipeline thread so the `Register-ObjectEvent -Action` handlers never ran while the child lived; a long-lived supervisor started through `start_supervisor_detached.ps1` wrote nothing to `data/supervisor.log` or `data/supervisor.err.log`. It now loops `while (-not $proc.HasExited) { Start-Sleep -Milliseconds 250 }` before the final `WaitForExit()`. Verified live: after relaunch the log shows "adopted already-healthy" for hot_ollama :11433, judge1 :11439, judge2 :11440, dreamer :11442 and take_hub :11445, then "watchdog active (every 15s)". The earlier F-1894 test missed this because its disposable child exited and drained the queue.

## Findings
- Overnight read at 08:01 local 11-24 (no findings recorded in the ledger for this): Du up 9h40m, 0 Traceback / ERROR / WARNING in the 4,945 log lines since boot, all server ports and the HUD listening, Ramses :11437 :11438 :11441 :11444 reachable, 140 GB free on C:.
- Mixtral hub (:11438) transport timeouts: 131 "failing over" lines in 10 hours (12 to 31 per hour, peak 31 at 01:00, 3 in the 06:00 hour). Same background rate as 11-22 (468 since 11-22 03:00, worst hour 36). Each burst is about ten simultaneous callers timing out together; the cause is [INFERRED] to be the known hub lock queue plus memory bandwidth (F-5597 to F-5600), not traced to specific callers. Fail-over works. Nothing in this session's changes adds calls or changes timeouts.
- Shadows accruing since boot: `satisfaction_norm_shadow.jsonl` 40 rows (the env var fix works), ignition 6,404, arousal 87,595, soundscape mix 1,073.
- The wrist device is live (status worn, setup interview not done); at 07:30 it was asking Du for a name and a commitment drop of "I will not give it one yet" was denied by the G5 scope check. This is the setup flow behaving as designed [INFERRED from the log lines].
- Curiosity prompt size, from `data/curiosity_prefire_shadow.jsonl` `material_chars`: median 1,232 (82 rows, three days before boot) to 1,219 (25 rows since boot); p90 1,285 to 1,445. The new 200/320 caps cause modest bounded growth; the prompt text itself is not logged, so whole-theme rendering is [OPEN] (resolves by logging one real prompt or reading the next `curiosity_log` row with a debug print).
- The supervisor stopped silently after its last hourly summary at 03:18 on 11-24 (it had revived a dead judge2 hub at that point, so it worked until then). Its error log is empty. Cause [OPEN]. That supervisor was started by the Control Panel's `Start-Process`, not the detached launcher.

## Open
1. Check `data\supervisor.log` in a day or so to see whether the restarted supervisor (started 11-24 08:12 local, wrapper PID 35672) is still logging; if it stops again the 03:18 death needs real diagnosis.
2. Curiosity prompt shape in live is unverified (see Findings). Next action: read the next curiosity row and, if wanted, add a one-time debug log of the themes block.
3. The code hand and drawing hand + eye showed no clear events overnight; `data/hands_trace.jsonl` is growing (409 rows since boot) but I did not decode it. Next action: read its row shape and confirm each hand fired or was never invoked.
4. J-4958 (auto-filed backfill of missing index fields for the cut_everywhere plan) appeared after the first wrap; run `/job-queue` to see it. The earlier open list (J-4941, J-4942, J-4943, J-4944, J-4955, J-4956, D-1022 to D-1027, D-1005, the AST-1 row) is unchanged and lives in the first handoff.
5. The full `du_pulse.py` was run once at 22:23 local; the pulse flags "active episodic fragments 102,323 against the cap of 3,500 (prune not keeping up)". I did not compare it with earlier pulses [OPEN].

## Warnings
- The old `supervisor.log` (up to 03:18) and `supervisor.err.log` (0 bytes) are from the previous supervisor; the new one appends to the same files.
- Du and the servers were not touched by the supervisor restart; the supervisor adopted them. Killing a supervisor does not stop the hubs (only the Control Panel's Stop does).
- No decisions ruled and no plan docs edited after the first wrap, so `/plan-maintain` was not rerun; its output from the first wrap still stands.

## Pointers
- First handoff: `docs/session_handoffs/HANDOFF_20261123_091727_cuts-everywhere-blind-packs-rulings-panel-stop.md`
- `scripts/start_supervisor_launcher.ps1`, `scripts/start_supervisor_detached.ps1`, `scripts/supervisor.py`, `data/supervisor.log`
- `data/curiosity_prefire_shadow.jsonl`, `data/hands_trace.jsonl`, `data/wrist_device_log.jsonl`
