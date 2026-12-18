---
name: project_nascence_session_handoff_20261126_065914_pc-bluescreens-memtest-dump-analysis
description: 11-26 PC blue-screens (4 bugchecks) while Du runs; Windows memtest clean, kernel-internal faults, BIOS reset to defaults as stress test
metadata:
  type: project
  originSessionId: 01475541-85a3-49ba-b109-02d14db204ee
  sessionStarted: 2026-11-25 18:09:36 UTC
  modified: 2026-11-26T06:59:35.362Z
---

The PC blue-screened four times 11-25 19:22 to 11-26 07:11 with Du running (0x0A, 0x1A x2, 0xF7); the two readable 11-24 dumps fault inside ntkrnlmp.exe with no third-party driver, pointing at RAM/CPU/PSU. Windows memtest passed, BIOS was reset to defaults, and Du was restarted as a stress test; next is MemTest86 if it recurs.

Handoff: `C:\Nascence\docs\session_handoffs\HANDOFF_20261126_065914_pc-bluescreens-memtest-dump-analysis.md`. Related: [[project_nascence_session_handoff_20261125_032133_crash-recovery-subconscious-guardian-quit-psych]].
