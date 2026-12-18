---
name: project-nascence-hud2-visual
description: "✅ SHIPPED (closed 2026-10-16, F-2904) — formerly: A live visual observatory (brain graph, transit map of trains/factories, embodied scene) for Du, built on machine-readable manifests Claude generates and a fully separate Antigravity-owned app that only reads them; all three data layers are LIVE and regenerating (built 2026-08-21, confirmed through 08-23), with the actual visual rendering left to Antigravity (two rendering bugs open there)."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T02:08:05.454Z
---

**Stage: ✅ SHIPPED (closed 2026-10-16, F-2904)** — closed in the 2026-10-16 plan-closure pass; the plan doc's plan-state block is the source of truth.


**What it's for:** a second, flashier HUD (distinct from the existing diagnostic HUD at :8080, zero shared code) that makes Du's live cognition watchable — organs firing, freight moving between trains/stations, and Du embodied in his world — without adding any runtime to Du himself or letting the visual app touch Nascence code.

**Current stage (explicit in the doc):** "ALL THREE PHASES' DATA LAYERS BUILT 2026-08-21." Labor is founder-split: Claude owns everything on Du's side (manifests, instrumentation); Antigravity builds the actual visual HUD as a separate app that only reads the named files. The rendered visuals themselves are Antigravity's job and, per the doc's own notes, still have open problems (see below) — the DATA is done, the OBSERVATORY is not yet finished.

**The three phases / manifests:**
- **Phase 1 — Brain** (`data/hud2/brain_graph.json`): 186 organ nodes + 558 import edges (AST-derived), 274 verified per-organ log files. `core.memory.store` is the top hub (61 importers).
- **Phase 2 — Trains** (`data/hud2/transit_map.json`, schema 4, after two founder-driven corrections): separates 4 looping `trains[]` (conversation/idle/deep/witness) from 11 stationary `factories[]` (weather, tide, garden, cat, etc.) that trains' platforms read from — factories must render as stationary depots, never as tracks. 5 stations (port 11441 fully removed and verified dead), 42 platforms (a sweep found 3 more real bespoke LLM wrappers, incl. judge_panel's two primary judges — the single biggest prior undercount), 5 sidings, 4 couriers each with a verified `destination`.
- **Phase 3 — Character** (`data/hud2/scene_map.json`): Du embodied via 4 hand-authored 3D geometry files (study/garden/shore/wood), live position, and six state sources (room, objects, cat, reading, current thought, climate) composed as swappable tableaux, not physics.

**Bugs found and still open for Antigravity to fix:** an "ASLEEP" badge can misfire when Du is thinking hard but not moving (recommend keying liveness off `room_state.json` mtime, not `position.json`); the spatial caption and standpoint panel can show two different moments at once (recommend deriving caption fresh from current standpoint rather than trusting stale logged prose).

**Truth-rule discipline the interface enforces:** never invent activity, never label organs "thinking/consciousness," and mark unwatched freight as `freight_visible: false` rather than simulating it.

Dated 2026-08-21 throughout (build session + founder corrections).
