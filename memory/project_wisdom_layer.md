---
name: project-wisdom-layer
description: "Wisdom nodes live in sovereign_db (not simulation_live.db); L2 layer was dead end-to-end, fixed 2026-05-29"
metadata: 
  node_type: memory
  type: project
  originSessionId: c78d22dd-1562-4ece-b8d5-ee40e2df926a
---

The S-MMU L2 wisdom layer (`wisdom_nodes`) lives in **`data/memory/sovereign_memory_truth_era96.db`** (sovereign_db's `DB_PATH`), NOT `simulation_live.db`. When checking wisdom counts or schema, query the sovereign DB — querying simulation_live.db gives a misleading 0 and a wrong `wisdom_nodes` schema (it has its own copy with different columns).

Wisdom flow: `dispatch → cognitive_mmu.update_rcb_after_action` (queues raw memory) → `wisdom_distiller.process_queue` (post-round, LLM distills heuristic) → INSERT into sovereign_db `wisdom_nodes`. Read back: `cognitive_mmu.semantic_paging` L2 fetch → `rcb.l2_wisdom_cache` → spirit prompt as `[L2 Wisdom]`.

**Why this matters:** As of 2026-05-29 the whole layer had been dead since inception (wisdom_nodes always 0). Four compounding bugs, two of them silent-failure-class:
- A `len(payload) > 50` gate where `payload` is a dict — `len()` counts keys, always False. The queue was never fed.
- The L2 read SELECT named `embedding_vector`, a column missing from sovereign_db's `wisdom_nodes`, so it threw `no such column` and was swallowed by a bare `except: pass` — wisdom would never reach a prompt even if created.

**How to apply:** When a "system produces nothing" mystery appears, suspect (1) a type-confused guard (`len()`/truthiness on the wrong type), and (2) a bare `except: pass` hiding a schema mismatch — especially across the sovereign-db / simulation_live.db split where the same table name has divergent columns. This is the same class as [[health-check-approach]] and the schema-drift recurring issue in CLAUDE.md.
