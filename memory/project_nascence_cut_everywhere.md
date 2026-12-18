---
name: project-nascence-cut-everywhere
description: "cut_everywhere plan (staged 11-23): curiosity cuts fixed and cut census built; its clip_sentence design was retired 11-24 by the no-cut rule (J-4961)"
metadata:
  node_type: memory
  type: project
  modified: 2026-11-27T00:00:00.000Z
---
Plan: `C:\Nascence\docs/archive/cut_everywhere.md` (read via `estate.py get cut_everywhere --section N`).

- Founder ruling 2026-11-23 after F-5606 (half-sentence "Recent themes"): fix cuts in the curiosity node and everywhere else.
- Built: curiosity node cuts at sentence end (`core/text_clip.py`), census `scripts/cut_census.py` plus ratchet baseline `docs/cut_census_baseline.json`.
- Superseded in part: the 11-24 founder ruling (CLAUDE.md "Text that reaches a model is never cut", J-4961, F-5630) says prompt text is passed whole. `clip_sentence` is retired; `clip_field` is for text no model reads. The plan doc's Design section still describes the retired helper and has not been reconciled.
- Check before session end: `python scripts/cut_census.py --check`.
