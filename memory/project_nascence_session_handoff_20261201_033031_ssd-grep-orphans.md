---
name: project_nascence_session_handoff_20261201_033031_ssd-grep-orphans
description: 12-01 SSD pinned at 100% by orphaned unscoped grep -r from job-run agents; killed, CLAUDE.md rule added
metadata:
  type: project
  originSessionId: a6a6df6e-fa16-423b-b1ac-ae39649a3af1
  sessionStarted: 2026-11-30 19:53:23 UTC
  modified: 2026-12-01T03:30:45.477Z
---

Job-run agents ran `grep -r ... .` from the repo root (walks `data/`; `| head` does not stop it) and left orphans that pinned the SSD; killed, rule added to CLAUDE.md (in HEAD via eb565a76). Still to do: put the same line in the job-run skill's agent briefing. See [[feedback_jobrun_parked_jobs_and_sweep_sizing]].
