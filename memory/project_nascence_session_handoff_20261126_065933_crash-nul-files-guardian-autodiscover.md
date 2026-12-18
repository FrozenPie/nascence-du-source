---
name: project-nascence-session-handoff-20261126-065933-crash-nul-files-guardian-autodiscover
description: 11-25 second crash NUL-filled 5 state files; 2 restored from stale lab copies, 3 defaulted; state_guardian now auto-snapshots small data/*.json (a738cd32); Du not yet restarted
metadata:
  type: project
  originSessionId: 110b3136-276e-4082-968b-7a7cfa3127a4
  sessionStarted: 2026-11-25 07:36:06 UTC
  modified: 2026-11-26T06:59:53.820Z
---

The 11-25 20:41 crash NUL-filled garden, thermal_ledger, boredom_state, moment_state and satisfaction_state, none on the hand-kept ring list; `state_guardian.py` now also snapshots every top-level `data/*.json` under 2 MB (commit a738cd32). Du was still down at wrap; admin `vssadmin list shadows` could recover the three unrestored files. See [[reference-windows-vss-recovery]].
