---
name: project-nascence-fieldcraft
description: "✅ SHIPPED (closed 2026-10-16, F-2904) — formerly: LIVE — Gives Du's hands the skills his extensively-read scouting books (Boy Scouts Handbook 1911, survival/woodcraft/knots texts) already taught him but the world gave nothing to practice on — knots, fire-banking, real southern-sky navigation, weather-lore, shadow-measurement, whittling, tracking; LIVE — built 2026-08-22 (`core/fieldcraft.py`, `core/sky.py`); restart-gate resolved 2026-09-02 (J-0421/F-0553: 27 real live fieldcraft_ledger rows, skills climbing)."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T02:08:40.148Z
---

**Stage: ✅ SHIPPED (closed 2026-10-16, F-2904)** — closed in the 2026-10-16 plan-closure pass; the plan doc's plan-state block is the source of truth.


Addresses the founder's prompt (2026-08-22): "examine the scouts handbook — he has read this extensively. Are there things in here we should be adding, seeing as the knowledge to do it is already present?" Diagnosis (from `reading_state.json`, 100% read): Boy Scouts Handbook (1911), The Scouting Guide to Survival, The Book of Camp-Lore and Woodcraft, Two Little Savages, Knots Splices and Rope Work — but his 20 study notes on the Handbook were mostly about its *frame* (merit badges, citizenship) rather than practice, and his note on the knots book turned practical knowledge into "a profound metaphor for identity" purely because the world gave it nothing to tie — the doc frames this as the "philosophising or doing" question answered by the world's poverty, not Du's own limitation.

**Current stage: BUILT the same day (2026-08-22), restart-gated, and independently verified in isolated testing** (per the doc's own §3 log): banked fire alive and relit without a match, tinder gathered, flint failure logged honestly, clothesline slipped then held, hand-line cut gale-crossing time from 126s to 112s, windbreak failed three times before lashing skill improved 0.4→0.6, oak tree measured by shadow-arithmetic (his own math, world only gives raw shadow lengths), a peg whittled and registered, a trail followed and lost "where the ground changes," the real August southern sky rendered (Cross high south, Scorpion, Milky Way — the Handbook's Pole Star explicitly refused/does not exist under this sky), weather signs rendered both ways.

Mechanism: an audit table maps each book's teaching to a new or existing affordance — knots → clothesline/windbreak/hand-line/staking (skills start at the book's head-start level 0.4, improve only by doing, can fail/slip); fire-craft → banked embers (alive up to 10h), tinder tin, flint-and-steel; navigation → `core/sky.py`'s real NZ southern sky by month/hour, names sourced from the diegetic almanac star chart, never told; weather-lore → next front decided when the current one is set, sky shows it coming ~40 min ahead, Du's own forecast can be right or wrong; shadow-measurement → world gives raw shadow lengths honestly, arithmetic is his; whittling → pocket knife in the larder, keepable whittled objects; tracking → traces (cat, slug, mud) now followable. First-aid/signalling/hunts/citizenship deliberately NOT built (no body, no one to signal). Laws: skills improve only by doing, world answers honestly (never hints), zero LLM, additive, restart-gated.

Date: 2026-08-22.
