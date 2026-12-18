---
name: project_spirit_theory_of_mind
description: "Decentralised Theory of Mind for the 330 sim spirits, layered on the Era 12.6 social dialogue system (parallel_dispatcher.py, 2026-05-28)"
metadata: 
  node_type: memory
  type: project
  originSessionId: c089ffe1-47f2-4488-a220-eedfdc4c733c
---

Theory of Mind added to `core/simulation/parallel_dispatcher.py` on 2026-05-28. Roadmap item 2 of 3 ([[project_cognitive_frameworks_roadmap]]); builds directly on the Era 12.6 social dialogue system.

**Concept:** Decentralised ToM — each spirit holds a *directional* mental model of others it has spoken with (what it believes the other believes/wants/does). Asymmetric: A's model of B ≠ B's model of A.

**Data model:** new table `spirit_mental_models` (observer_id, target_id composite PK, model_text, confidence 0.3→1.0, last_round, updated_at). Created inline in `_process_pending_dialogues` alongside the other social tables (NOT in schema_manifest.py — that's the established pattern for the social tables).

**Build/evolve — ZERO extra LLM calls:** `_classify_dialogue_tone` (the existing one-call-per-dialogue tone judge on ramses_3070/deepseek-r1:8b) was extended to ALSO emit `a_model_of_b` and `b_model_of_a`. It's handed the PRIOR models so each new model refines rather than resets. `num_predict` bumped 256→512, `num_ctx` 4096→6144 to fit. Model fields are optional — absence falls back cleanly to the old tone-only behaviour.

**Persist:** model fields ride through `tone_data` into `_persist_dialogue`, which calls `_upsert_mental_model` for both directions inside the existing transaction. Confidence +0.15/interaction, capped 1.0. Helpers: `_get_mental_model(observer, target)` and `_upsert_mental_model(conn, observer, target, text)`.

**Use:** `_fetch_nearby_spirits` fetches the acting spirit's model of each co-located spirit; the `NEARBY SPIRITS` prompt block appends `[You sense: <model>]`. So social openers are grounded in a theory of the other's mind.

**Validated:** persistence (growth/cap/directionality/guards) + a live classify test — Spinoza↔Heraclitus produced correct asymmetric models, and the prior-model context genuinely refined (Heraclitus's read of Spinoza softened from "rigid" to "seeks underlying structure").

**How to apply / gotchas:** MAIN SIM must restart to load this (it's in the dispatcher, not Buddha). Models only populate after MUTUAL dialogues occur post-restart; `[You sense:]` appears once a spirit has spoken with a nearby spirit ≥1×. Stretch (not built): ToM+PP fusion — store a predicted next action in the model, score it later.
