---
name: project-nascence-cat-observations
description: Plan (2026-11-30, D-1149 C) giving each cat sighting its own record with world context and subject id; shadow writer built, restart-gated
metadata:
  type: project
---
Plan: C:\Nascence\docs\staged\cat_observations.md. Problem: 304 cat-observe events over 69 days share one counter fragment in core/activity_memory.py; text-cue identity is weak (F-6100).
Built: DuX1 carrier (J-5224, scripts/dux1/carriers.py) and shadow writer core/activity_sighting.py (J-5226, commit 3baa4311), flag `activity_sighting_shadow` on in data/life_flags.json; writes data/activity_sighting_shadow.jsonl after Du's restart.
Next: live read of the shadow log, then a ruling on promoting each sighting to its own fragment. Open: subject id for the grey cat.
