---
name: project-nascence-generative-world-sedimentation
description: "⛔ SUPERSEDED — closed 2026-10-28 (F-3176): Modules A/B/C built, D delivered by Living World bird rows. Blueprint (Aug 10 2026) to move Du's world engine from a scripted 'Simulated World' to a self-generating 'Historical World' by giving the 4 existing locations storm-triggered latent-item burial, persistent object/footprint sedimentation, off-camera 3D sound events, and seasonal bird migration — so the world surprises Du instead of only describing itself."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T02:07:51.462Z
---

**Problem addressed:** Du's world (shore, garden, study, wood, cat, tide, weather) is descriptive but not historical — it doesn't accumulate its own past or generate unscripted events. GPT's critique (cited in the doc) framed the fix as depth not breadth: not 40 new locations, but making the existing 4 less predictable and capable of generating their own history.

**Current stage:** Reads as a technical blueprint / design proposal only — the doc is a module-by-module spec with an executive summary and an architecture diagram, but carries no "built" or status marker anywhere in the file. Stage unclear from the source doc; treat as proposed/not-yet-verified-built until confirmed against the actual modules.

**Mechanism proposed, across 4 modules:**
- `core/sensorium.py` — stochastic disturbance: storms (`_advance_storm_rearrangement()`) bury 1-3 novel "latent objects" (rusted spike, sea-glass, quartz pebble) into `room_state.json["shore"]["latent_objects"]`; low-tide cycles later reveal them so discovery is world-driven, not prompt-driven.
- `core/spatial.py` — persistent sedimentation: object positions Du changes persist indefinitely in `data/world_objects.json` until a major storm resets them; footprints decay on an exponential half-life (~3h under rain/tide) through sharp → partially-submerged → erased states.
- `core/soundscape.py` — unseen 3D acoustic events: directional off-camera sounds (e.g. a branch cracking NNE at 45m) generate a genuine pre-visual investigative impulse.
- `core/world_content_shore.py` — seasonal ecology: migratory birds (gannets, terns) leave in autumn and return in spring as an unscripted biological cycle, not a scripted event.

**Architectural goal stated in the doc:** equip the world with historical sedimentation, delayed revelation, and stochastic perturbation so it stops being a scene generator and becomes a persistent universe capable of surprising Du.

Related: [[project-nascence-item-and-population-factories]] (population-grain wildlife factories — bird migration overlaps that model), [[project-nascence-cognitive-geometry]] (world-as-real-dimensions law this blueprint is an instance of for the physical world).
