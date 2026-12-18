---
name: reference-nascence-session-events-log
description: "session_events.jsonl live event log (built 2026-08-23) — every mutating action across the whole toolchain logs a real timestamp as it happens, so backfill jobs stop being the default outcome"
metadata: 
  node_type: memory
  type: reference
  originSessionId: c06d69f3-0995-4169-b1f3-7650b9d4d3cd
  modified: 2026-08-23T10:28:20.062Z
---

Built 2026-08-23 on a direct founder ask ("log times and as many other details as it can so backfills
are not needed"), retrofitted into every existing skill the same session rather than only the two new
ones ([[reference-nascence-idea-findings-logs]]) being built alongside it.

**The primitive**: `common.py`'s `log_event(tool, kind, ref=None, detail=None, session=None)` appends
one `{ts, tool, kind, ref, detail, session}` line to `C:\Nascence\docs\session_events.jsonl`. TRUE
OS-level append (`open(..., "a")`), deliberately NOT the read-all/rewrite-all pattern every other
store in this toolchain uses (`decisions.jsonl`, `job_queue.jsonl`, etc.) — this file is written by
every tool from every concurrent window on every mutating action; a full rewrite would race the way
every session handoff's own "multiple concurrent windows" warning describes. Confirmed live during
build: a concurrent window's own `plan-index` run appeared in the log mid-testing with no corruption.
`load_events(tool=, kind=, session=, since=)` reads it back filtered.

**Wired into (2026-08-23 retrofit, one session, ~13 files)**:
- `file_or_refresh_job()` in `common.py` itself — covers `plan-index`, `plan-maintain`,
  `plan-schema-audit`, `skill-manager` automatically (all 4 call this one shared function).
- `job_queue.py` — add/spawn/start/done.
- `decide.py` — open/rule/reopen.
- `plan_index.py`, `plan_files_audit.py`, `plan_liveness.py`, `build_edges.py` — one `run` event each
  at the end of `main()` (also fires for free when `plan-maintain` calls them).
- `plan_snapshot.py` — snapshot_taken, backfill_rebuilt.
- `gauge_check.py` — check_recorded (triage/board are read-only display, deliberately not logged).
- `plan_sync_check.py` — check_run.
- `plan_maintain.py` — one `pipeline_run` summary event for the whole 8-stage run.
- `session_handoff.py` — wrap_started (fires on `new-path`, the concrete signal a wrap is starting).
- `skill_manager.py`, `idea_log.py`, `findings_log.py` — built with logging from day one.

**Deliberately NOT logged**: pure read-only display commands (`list`, `show`, `triage`, `board`) —
logging every read would drown the signal; only state changes and report-writes are events.

**Not yet built**: nothing reads this log back into anything user-facing yet — `session-wrap`'s own
handoff generation could in principle pull a session's own events by `session=` to auto-draft "What
changed" instead of an agent reconstructing it from memory, but that's a natural v2, not built this
session (scope was the logging primitive + retrofit, not consuming it downstream).
