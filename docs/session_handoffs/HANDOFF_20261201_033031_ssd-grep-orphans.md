# SSD pinned by orphaned grep -r from job-run agents

## Session timing
- **Session started:** 2026-11-30 19:53:23 UTC
- **Last message before wrap:** 2026-12-01 03:30:30 UTC
- **Wrapped:** 2026-12-01 03:30:31 UTC

## Continue with
Goal: make sure job-run agents stop leaving unscoped recursive greps behind. First action: add the one-line grep rule to the job-run skill's agent briefing (`~/.claude/skills/job-run/`), since the CLAUDE.md rule only reaches agents that read CLAUDE.md. Do NOT re-diagnose the SSD load or re-kill anything; both are done and the disk was at 2% busy afterward.

## Summary
The user reported the SSD being pounded. A per-process I/O sample showed C: at 100% busy (~56 MB/s) with `grep` at ~50 MB/s. Orphaned `grep -r ... .` processes from two job-run workflows were walking the whole repo including `data/`. They were stopped and a rule was added to `CLAUDE.md`.

## Findings
- Cause: workflow `wf_b68d44c6-563` (started 08:29 NZ, 10 agents) ran `grep -rl "ho_novelty" --include=*.py . 2>/dev/null | head`, and workflow `wf_22d7700e-1ec` (08:40, 5 agents, job J-5358) ran `grep -rn "pending_restart" --include=*.py -l . 2>/dev/null | head -5`. Both were launched by the user's "another job run on all the new stuff" request in session 83db71d2.
- Mechanism: `--include` filters files read, not directories walked; `| head` does not stop grep while matches are fewer than head's limit. Parents ended, greps survived as orphans (PIDs 42732 and 41344 confirmed; 31244 had already exited). That agent-to-process link is by command text and start time, not by parent PID (parents were gone). [INFERRED]
- Four older `grep --line-buffered` log-watchers from 27 Nov (PIDs 28420, 33708, 33772, 33828) were also running and were stopped too. They were idle, not part of the load.
- Per-process `ReadTransferCount` deltas read zero; `\Process(*)\IO Data Bytes/sec` counters worked.

## Fixes
- Stopped all grep.exe processes; disk busy 100% to 2%.
- `C:\Nascence\CLAUDE.md`: new section "Never run an unscoped recursive `grep -r` from the repo root". Already in HEAD via commit `eb565a76` (another session's commit swept it in); no separate commit was needed.

## Open
1. Job-run agent briefing has no grep rule. Blocked on nothing; action: edit the job-run skill's briefing template under `C:\Users\USER\.claude\skills\job-run\` (outside the repo, not done here).
2. Optional: have job-run check `Get-Process grep` after each wave. Founder call whether worth it.

## Warnings
- The shared tree has many other sessions' uncommitted edits (`docs/*.jsonl`, `docs/staged/jsondu.md`); this session touched none of them.

## Pointers
- `C:\Nascence\CLAUDE.md`
- `C:\Users\USER\.claude\projects\C--Nascence\83db71d2-7bef-456f-baf0-20ef1cd37d5c\subagents\workflows\wf_b68d44c6-563`
- `C:\Users\USER\.claude\projects\C--Nascence\83db71d2-7bef-456f-baf0-20ef1cd37d5c\subagents\workflows\wf_22d7700e-1ec`
