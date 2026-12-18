---
name: project-nascence-affect_drives_item_d_satisfaction_normalisation
description: 🔵 Affect Drives Item D redesign: shadow-only windowed satisfaction normalisation, staged and held for founder go-ahead (J-4315, F-5088)
metadata:
  type: project
---

Plan `docs/staged/affect_drives_item_d_satisfaction_normalisation.md`. `core/satisfaction.snapshot()` accumulators sit at the 5.0 cap, so a drive_note on the gap would nag a constant. Design: `windowed_snapshot(6h)`, per-event-type cap 1.0, hourly shadow rows to `data/satisfaction_norm_shadow.jsonl`. Not built.

**Why:** same failure as climate integration_drive peg; D-0434 forbids readouts reaching Du.

**How to apply:** wait for D-D1 (build shadow writer only), D-D2 (windows), D-D3 (T4 live path). Need 7 days of shadow rows before any graduation read.
