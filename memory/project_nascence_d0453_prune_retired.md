---
name: nascence-d0453-prune-retired
description: "2026-10-17 D-0453 (travis) retired the origin-protected per-kind prune; row cap replaced by a 250 ms retrieve latency budget; merged to master e4880e4f, restart-gated"
metadata:
  node_type: memory
  type: project
  originSessionId: 699c2dd8-5bc5-4bca-b2f3-b3ec42d77624
  modified: 2026-10-16T21:11:27.207Z
---

**D-0453 (travis, 2026-10-17, ruled (a), gated):** the origin-protected per-kind `prune_episodic`
(D-0116/D-0124/D-0173/D-0183 lineage) is RETIRED. `memory_levels.commit_gist` is the sole demotion
path. The 3,500 row cap (`EPISODIC_PRUNE_THRESHOLD`, gone) became `RETRIEVE_LATENCY_BUDGET_MS = 250`
in `core/memory/store.py`, met by loading less (covering partial index + in-process float32 embedding
matrix), not by demoting. Merged to master as e4880e4f (J-2274 gate 0246ed45, J-2275 d5b10de7).
**Not live until Du restarts** (the index is built by init_db at boot).

**Why:** F-2963/F-2964 — 63,962 active rows, 98.4% origin-protected (inner_thought 45%, reading 35%;
Travis's words only 2.6%); every protected origin was added because an active-only CONSUMER starved
when rows went cold (07-06, 08-15, 08-22), never because recall lost anything. The prune demoted ~1
row per run; its only live cost was retrieve() loading every cold=0 row (~41k, ~0.6 s).

**How to apply:** the PROTECTED-SATURATED log line should be gone after the restart; if it reappears
the merge did not land. Gate findings F-2965..F-2970 list which consumers read by window and which two
shadows (euclidean_recall, emotion_construction) still read cold=0 on purpose. Headroom is finite: the
membership scan is O(pool), ~5 ms/day growth, crosses 250 ms after ~2-3 weeks continuous uptime
(defeater (ii)); a structural follow-up job was queued by J-2275. The plan doc is `docs/memory_levels_plan.md`
(root docs/, so plan-state cannot reach it: S-0294). See [[feedback-erosion-of-foundations]] for why the
callers were kept importable as no-ops rather than deleted.
