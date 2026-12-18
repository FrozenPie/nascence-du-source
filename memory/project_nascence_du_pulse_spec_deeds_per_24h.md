---
name: project-nascence-du-pulse-spec-deeds-per-24h
description: "du-pulse spec 2/4 (staged 11-26, J-4914): a pulse line counting Du's deeds per 24 h by kind from hands_trace; spec only, nothing built"
metadata:
  node_type: memory
  type: project
  modified: 2026-11-26T18:45:04.886Z
  originSessionId: 87e17461-467c-451b-b145-1e0611839e41
---

Plan: `C:\Nascence\docs\completed\du_pulse_spec_deeds_per_24h.md` (one of four du-pulse specs written by J-4914 from skill suggestion S-0026 / J-4695). Parent: the shipped `docs/completed/du_pulse_rebuild.md`.

**What it asks for:** one pulse line giving how many deeds (rows in `data/hands_trace.jsonl` with a non-empty `acted`) Du performed in the last 24 h, by kind, with the prior 24 h beside it; intended-but-not-done (`act_kind` set, `acted` empty) and `unanswered_deed` rows reported separately. A helper `_g_deeds_24h()` in `scripts/du_pulse.py` so the regression-alarm block can reuse it.

**State (checked 2026-11-27, J-4988):** spec only. No `_g_deeds_24h` exists in `scripts/du_pulse.py`. The input file exists (about 35 MB, so the spec says read the tail, never the whole file).

**How to apply:** it is an outside gauge, Du never sees it (D-0434). A pulse run while Du is down reads zeros, so the line must say Du is not running. The founder picks which of the four specs to build; none has a build job yet. Siblings: `du_pulse_spec_judge_panel_cause_log` (1/4), `du_pulse_spec_essay_selfgrade_series` (3/4), `du_pulse_spec_conversation_block_and_flag_age` (4/4).
