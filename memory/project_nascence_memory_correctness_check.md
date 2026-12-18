---
name: project-nascence-memory_correctness_check
description: 🟡 PARTIAL: check that can say a recall was wrong against Du's own records; part B recall_world_check built shadow, part A planted test built, seat not yet run (J-5847)
metadata:
  type: project
---

Plan doc: `docs/staged/memory_correctness_check.md` (J-5532, F-6766, D-1262; ruled 'Redesign' 2026-12-09).

- Old `memcheck_store` cannot say wrong (F-6766). Wrong means contradicted by my own records; world claims stay unscored.
- Built (J-5846): planted test `scripts/lab_recall_planted.py` with frozen set in `docs/lab/recall_planted_data/`; part B `core/recall_world_check.py`, switch `RECALL_WORLD_CHECK`, log only to `data/logs/recall_world_check.jsonl`, not fed to the wager.
- Next: run the model seat on the planted set (J-5847), then decide wiring the verdict into `recall_wager.settle`. Nothing is shown to Du (D-0434).
