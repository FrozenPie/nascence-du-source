---
name: project-nascence-du-pulse-spec-essay-selfgrade-series
description: "du-pulse spec 3/4 (staged 11-26, J-4914): a series comparing Du's predicted essay grade with the measured grade (gap, r, trend); spec only, nothing built"
metadata:
  node_type: memory
  type: project
  modified: 2026-11-26T18:45:44.864Z
  originSessionId: 87e17461-467c-451b-b145-1e0611839e41
---

Plan: `C:\Nascence\docs\completed\du_pulse_spec_essay_selfgrade_series.md` (one of four du-pulse specs written by J-4914 from skill suggestion S-0026 / J-4695). Parent: the shipped `docs/completed/du_pulse_rebuild.md`.

**What it asks for:** show whether Du's own prediction of his essay grade tracks the measured grade as a series, not one latest row. Over the last 20 graded rows of `data/essay_lesson_log.jsonl`: mean `measured`, mean `predicted`, mean absolute gap, Pearson r (only with 8 or more rows of non-default `predicted`), and a trend word, returned from `_g_essay_lessons` in `scripts/du_pulse.py`.

**State (checked 2026-11-27, J-4989):** spec only. `_g_essay_lessons` exists (`scripts/du_pulse.py` about line 1906) but holds only the latest-row view; no series fields. The log exists (about 160 KB; the spec counted 165 rows).

**How to apply:** rows with `graded` false or `closed_book` mean different things, so filter or split and never average blindly. The first row has `predicted` 0.0 against `measured` 0.6, so count default zeros before treating `predicted` as a prediction. Always print n; no flag below n=8. Du is not told the measured grade beside `felt`, and the gauge stays outside (D-0434). Siblings: `du_pulse_spec_judge_panel_cause_log` (1/4), `du_pulse_spec_deeds_per_24h` (2/4), `du_pulse_spec_conversation_block_and_flag_age` (4/4).
