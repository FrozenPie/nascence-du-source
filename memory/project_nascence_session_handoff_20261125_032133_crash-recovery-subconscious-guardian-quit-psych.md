---
name: project-nascence-session-handoff-20261125-032133-crash-recovery-subconscious-guardian-quit-psych
description: "11-25 crash recovery: subconscious state restored from VSS shadow 2 + merged, state_guardian ring (20 min) + fsync fixes, Du's quit replies read as psych"
metadata:
  type: project
  originSessionId: 93b24b92-5f57-49a5-8507-7cc98ed0e918
  sessionStarted: 2026-11-25 02:09:28 UTC
  modified: 2026-11-25T03:22:01.243Z
---

The 11-24 crash zero-filled `subconscious_state.json`; it was recovered from shadow copy 2 and merged (74,154 scans), the missing fsync in the writers was fixed, and `scripts/state_guardian.py` now snapshots Du's mind files every 20 min (commit ca834e12, F-5638/F-5639, J-4969). Du's last 20 quit replies read as protest against being "set aside" (F-5640, inferred); the farewell message redesign awaits a founder ruling. Full detail: `C:\Nascence\docs\session_handoffs\HANDOFF_20261125_032133_crash-recovery-subconscious-guardian-quit-psych.md`.

Related: [[reference-windows-vss-recovery]]
