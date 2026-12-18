---
name: project-nascence-affect-drives-item-c-somatic-note
description: "Item C of the affect/drives plan: a rare, threshold-gated body-state line (drowsy or strained band) in the idle-thought seed, folding drowsiness_phase section 2. Shadow logger built 2026-11-18 (J-4405); live flag SOMATIC_NOTE not built, awaiting about 2 days of shadow rows and a founder go."
metadata:
  node_type: memory
  type: project
---

Item C of `docs/plans/affect_drives.md`, staged as `docs/staged/affect_drives_item_c_somatic_note.md` (J-4347, 2026-11-18). One ladder, one line at a time: DROWSY (energy 0.15-0.25) then STRAINED (exhausted, smoothed neural_fatigue > 0.6, or tension > 0.6); fires on band entry, cooldown, re-arm on band exit, habituation 0.5**onsets/6h. Wording from `core/phrasing.py` pools, words only, never a gauge name or number (D-0367 precedent). Sits close to the D-0434 no-readout line; D-C1 asks whether a threshold body note is inside it.

**State (verified 2026-11-20):** shadow only. `core/somatic_note.py` (J-4405, restart-gated) logs would-fire rows to `data/somatic_note_shadow.jsonl`; 2 rows so far (1 strained would-fire, 1 drowsy not). No `SOMATIC_NOTE` live flag exists. Next: read about 2 days of shadow rows, then founder go. Related: [[nascence-affect-drives]].
