---
name: project-nascence-affect-drives-item-g-va-steering
description: "Item G of affect/drives (valence-congruence term in retrieval): sub-path 2 PARKED by D-1555 (2026-12-14), flag off, rows kept; activation steering ruled NO (D-0862)."
metadata:
  node_type: memory
  type: project
---

Item G of `docs/plans/affect_drives.md`, staged as `docs/staged/affect_drives_item_g_va_steering.md` (J-4347, 2026-11-18). Text-embedding retrieval flattens valence; G2 adds a bounded additive term `|valence_query - valence_fragment|` (weight cap, negative-congruence cap, opposite-valence floor so incongruent items still surface). G1 (activation steering) conflicts with D-0434 and was ruled NO by D-0862.

**State (verified 2026-12-16):** deferred. `VALENCE_RANK_SHADOW = False` in `core/memory/store.py` (D-1555, J-6194, merged). `core/valence_rank_shadow.py` and `data/valence_rank_shadow.jsonl` kept. Reopen once a text-tone estimator reaches r 0.7 against hand labels, or a later read shows the term usefully changing top-5 membership. Related: [[nascence-affect-drives]].
