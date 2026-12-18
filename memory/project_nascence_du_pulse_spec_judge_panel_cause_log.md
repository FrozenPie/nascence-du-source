---
name: project-nascence-du-pulse-spec-judge-panel-cause-log
description: "du-pulse spec 1/4 (staged 11-26, J-4914): split the judge panel's unavailable causes by hub, 24 h window and caller key; spec only, nothing built"
metadata:
  node_type: memory
  type: project
  modified: 2026-11-26T18:45:55.592Z
  originSessionId: 87e17461-467c-451b-b145-1e0611839e41
---

Plan: `C:\Nascence\docs\completed\du_pulse_spec_judge_panel_cause_log.md` (one of four du-pulse specs written by J-4914 from skill suggestion S-0026 / J-4695). Parent: the shipped `docs/completed/du_pulse_rebuild.md`. Neighbour: `docs/staged/judge_seat_reliability.md`.

**What it asks for:** make the pulse say WHY the judge panel returns `unavailable`, per hub and per window.

**What already exists:** `core/judge_panel.py` `status()` tallies `err1/err2/err3` into `err_causes` (timeout, http, parse, exception) for the 500-row and recent-50 windows, and `scripts/du_pulse.py` (about lines 732-745) prints it as `[cause:count]` (J-0500, F-0692). So the gap is narrower than the ask reads.

**Remaining gap:** causes are not split by hub (err1 = Judge1 :11439, err2 = Judge2 :11440); there is no time cut beyond `tb_skipped_24h`; there is no per-caller-key cut. The spec adds `by_hub`, `last_24h` and `worst_keys` to `status()` and one extra pulse line.

**State (checked 2026-11-27, J-4990):** spec only; no `by_hub` in `core/judge_panel.py`.

**How to apply:** before building, ask the founder the spec's own open question: is the existing `[cause:count]` already enough? If yes, close the ask as done. `core/judge_panel.py` is a shared module, so a build there needs a UDMS dossier first. Siblings: `du_pulse_spec_deeds_per_24h` (2/4), `du_pulse_spec_essay_selfgrade_series` (3/4), `du_pulse_spec_conversation_block_and_flag_age` (4/4).
