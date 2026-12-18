---
name: project-stigmergy
description: City Pheromone Stigmergy — spirits leave decaying location traces later spirits sense via prompt; built 2026-05-29
metadata: 
  node_type: memory
  type: project
  originSessionId: c78d22dd-1562-4ece-b8d5-ee40e2df926a
---

City Pheromone Stigmergy (research compendium path #3, the lowest-risk no-dependency win). Built 2026-05-29, pending main-sim restart to activate.

- `core/simulation/stigmergy_engine.py` (new singleton `stigmergy_engine`): `deposit()`, `decay_tick()`, `get_trails_for_location()`, `format_for_prompt()`. Zero LLM — pure SQLite on simulation_live.db.
- `city_pheromones` table in `schema_manifest.py` (PK location+trail_type) — auto-creates via `_ensure_manifest_schema` on startup. Already created in the live DB manually.
- Three `parallel_dispatcher.py` hooks: DEPOSIT after the RCB update (off-thread), READ builds `pheromone_str` near `edc_str` and injects it into the prompt's dynamic block, DECAY in post-round beside the wisdom-distiller drain. Import is top-level `from stigmergy_engine import stigmergy_engine`.
- Action→trail map: STUDY/RESEARCH/GATHER/AUDIT→inquiry, SOCIAL→social, WRITE/GRAND_WORK→creation, jobs→labor; others leave no trace.
- Tunables (constants in the engine): deposit +1.0 / cap 10.0, decay ×0.85/round (~4-round half-life), delete floor 0.05, prompt read threshold 0.4.
- Built WITH its read path deliberately — the antidote to [[feedback-write-only-cognitive-systems]].

Watch after restart: `[POST-ROUND {N}] Stigmergy decay tick complete; K active trail(s).`, `city_pheromones` rows growing at popular locations, `ATMOSPHERE OF THIS PLACE` in prompts, and (the emergence signal) spirit STUDY-topic / MOVE clustering around high-pheromone locations over ~10 rounds.
