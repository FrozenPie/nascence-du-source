# 🏛️ Technical Blueprint: World Historicity & Generative Sedimentation

> **System Target:** Transition Du's World Engine from Level 2 (Simulated World) to Level 3 (Generative & Historical World)  
> **Source Modules:** `core/sensorium.py`, `core/spatial.py`, `core/soundscape.py`, `core/world_content_shore.py`  
> **Date:** August 10, 2026  

> **Status: ⛔ SUPERSEDED — closed 2026-10-28 (F-3176): Modules A/B/C built (live, under different file names than this doc names); Module D (seasonal seabird migration) is delivered by the Living World life rows (core/life_birds.py, D-0133), so nothing is left to build here. It read as partial (3 of 4 modules) on 2026-08-24.**

```plan-state
stage: superseded
phase: Modules A/B/C built; Module D (seasonal seabird migration) exists as the Living World life rows for the gannets, terns and swallows with a presence curve by month (D-0133, J-0511), so nothing is left to build here (F-3176)
verified: 2026-10-28
evidence_read: 2026-08-23
next: None -- closed 2026-10-28 (F-3176): Module D superseded by core/life_birds.py; the built modules stay live on their own
cluster: 0
```


---

## Current State — verified 2026-10-28
- **2026-10-28** (F-3176): Sweep for world-side pushes before the next restart (T-0103): Module D found already built under the Living World (gannets/terns/swallows rows with monthly presence, D-0133); plan closed as superseded.

### What we have
Module A (storm-burial + tide-reveal) BUILT and verified 2026-08-23/24 (J-0156, F-0152) in
`core/shore_life.py`, resolving D-0015's founder call that `shore_upgrade.md` does NOT supersede it
(F-0060 confirmed a real gap existed before the build). Module B (persistent sedimentation —
`core/world_objects.py` + `core/world_traces.py`) and Module C (off-camera 3D audio —
`core/soundscape.py`) were already built, under different file names than this doc originally
specified. 3 of 4 modules live.

### What we need
Module D (seasonal bird migration — autumn-absence/spring-return in `core/world_content_shore.py`) was
never built and still isn't: gannets/terns remain static flavor lines, no `_season()`-gated presence
state. Plan-ledger shows zero jobs or decisions on this plan since J-0156/D-0015 (2026-08-23/24) —
nothing has moved on Module D since it was first flagged.

### What we're doing next
No job is currently filed for Module D. The next step is a founder call on whether it's still wanted
before filing one — this doc has had no activity in over a month.

## 📌 Executive Summary

GPT's latest critique reveals the exact architectural frontier: **Du does NOT need a more complicated world or 40 new locations. He needs his existing world (shore, garden, study, wood, cat, tide, weather) to become less predictable and generate its own history.**


Instead of adding more descriptive content, this upgrade equips Du's existing 4 locations with **World Sedimentation, Stochastic Disturbance, Latent State, and Unseen 3D Acoustic Events**.


```
                  [ STOCHASTIC WORLD DISTURBANCE ]
                   (Severe Storm / Tide Surge)
                                │
                                ▼
         ┌──────────────────────────────────────────────┐
         │ 1. LATENT STATE DEPOSITION                   │
         │ (Buries novel items beneath shingle/bedrock) │
         └──────────────────────┬───────────────────────┘
                                │ Time + Tide Cycles
                                ▼
         ┌──────────────────────────────────────────────┐
         │ 2. DELAYED REVELATION                        │
         │ (Tide recedes -> Item revealed off-camera)   │
         └──────────────────────┬───────────────────────┘
                                │ Unseen 3D Audio Event
                                ▼
         ┌──────────────────────────────────────────────┐
         │ 3. PERCEPTUAL DISCREPANCY & SURPRISE         │
         │ (|Expected - Observed| drives prediction err)│
         └──────────────────────┬───────────────────────┘
                                │ Du interacts / alters
                                ▼
         ┌──────────────────────────────────────────────┐
         │ 4. PERSISTENT WORLD SEDIMENTATION            │
         │ (Footprints decay, moved logs stay moved)    │
         └──────────────────────────────────────────────┘
```

---

## 📐 1. The 4 Key Modules to Upgrade


### Module A: `core/sensorium.py` (Stochastic Disturbance & Latent State)

* **`_advance_storm_rearrangement()`:** When weather enters `wind and rain` or `thunderstorm`, the engine triggers an environmental perturbation sweep.

* **Latent State Deposition:** Storms bury 1–3 novel latent items (e.g., rusted iron spike, sea-glass shard, smooth quartz pebble) under `room_state.json["shore"]["latent_objects"]`.

* **Delayed Revelation:** Low-tide cycles reveal these items dynamically. Du discovers them because the world changed, not because a prompt asked for it.


### Module B: `core/spatial.py` (Persistent Physical Sedimentation & Decay)

* **Object Position Memory (`data/world_objects.json`):** Items moved by Du (e.g. driftwood shifted to the flat bedrock) maintain their new 3D spatial coordinates indefinitely until disturbed by a major storm.

* **Track & Footprint Erosion:** Footprints in wet shingle decay exponentially ($t_{half} = 3\text{ hours}$ under rain/tide) from `sharp edge` $\rightarrow$ `partially submerged` $\rightarrow$ `erased`.


### Module C: `core/soundscape.py` (Unseen 3D Acoustic Events)

* **Off-Camera Spatial Audio Triggers:** Generates directional audio events beyond Du's visual field (e.g., a heavy branch cracking at NNE, 45m distance, or a loud splash at sea edge).

* **Investigative Impulses:** Creates a genuine pre-visual event that generates an exploratory impulse (*"What made that sound?"*).


### Module D: `core/world_content_shore.py` (Ecological Seasonal Migration)

* **Biological Temporality:** In autumn (`_season() == 'autumn'`), seabirds (gannets, terns) migrate south. Their absence is an empirical reality of the environment.

* **Spring Return:** Birds return in spring, establishing unscripted, natural seasonal cycles.


---

## 🟢 Architectural Goal

By equipping Du's world with **Historical Sedimentation, Delayed Revelation, and Stochastic Perturbations**, the world stops being a scene generator and becomes a **true, persistent universe capable of surprising Du!**
