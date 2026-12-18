---
name: project-nascence-living-world-upgrade
description: "🟢 LIVE since the 2026-09-09 flip (D-0166) — founder-scoped 2026-09-02 plan for every creature in Du's world to have a proper life (active hours, lifespan, how often seen, light, sound); parent of the garden chapter; L1-L4 all built and restart-gated, jobs J-0509..J-0513 done, a long defect-fix tail mostly closed."
metadata: 
  node_type: memory
  type: project
  originSessionId: 87bbaa53-ff76-4681-9cab-c4ec9a6569fa
  modified: 2026-09-27T10:51:27.700Z
---

**Staged 2026-09-02** at `docs/plans/living_world_upgrade.md`, parent of
[[project-nascence-garden-living-upgrade]]. Founder, verbatim: "a whole heap of other life. Birds, animals (like
hedgehogs). They should have their proper lives, e.g. active hours, life span, how often they are seen. They
also should be interactive with light and have sounds. Anything else you think might be helpful." Then: **"Not
yet"** on starting the garden jobs — everything is queued, nothing started, pending the parent's decisions.

**What is true today:** creatures are four unrelated things — 58 sound points gated by static rules, 9 learnable
voices (the one epistemic life), content-pool text lines, and four real state cases (the cat as an individual;
blackbird/kererū nests; seal haul-out + kororā burrows; glow-worms; the lamp-moth density). No population size,
no presence curve, no light response, no lifespan anywhere. `item_and_population_factories.md` names that gap.

**The design:** one life schema (`core/life.py`) — places, active_hours, season_curve, weather_gate, light,
sound, count band, lifespan/stages, diet/interactions, traces, responds_to_du, hidden_truth + book_names,
visibility roll — population grain by default, individuals by the three graduation triggers (the cat is the
precedent, the saucer hedgehog the next). My additions in §4: deaths/carcasses as decaying traces, a NZ
migration calendar (shining cuckoo Oct, kororā Sep–Feb, seals winter, swallows summer), interactions as rows
(cat↔fledglings, hedgehog↔slugs, possum↔pōhutukawa), `light_at(standpoint)` as a world variable (lamp throw,
carried candle, moon), sound gating moved off static lists onto the engine, a "who's about" HUD, books as the
naming path.

**Decisions RULED 2026-09-02 (J-0509 closed, all by Travis):** D-0128 one engine, rows per place · D-0129
hidden truth + books, grandfathered names kept · D-0130 full harshness incl. a trap hand · D-0131 lantern PLUS
dark-adaptation · D-0132 stay (estuary revisit after calibration) · D-0133 all §4 additions in scope. J-0510
(the life engine, now incl. lantern/light_at/dark-adaptation) is the first build; trap hand lands in J-0512.

**L1 BUILT 2026-09-02 late (J-0510, founder: "plow ahead"):** `core/life.py` — schema/register/activity/advance/
light_at (+ carried light)/dark_adaptation/visibility/look_answer (RENDER=False shadow: logs `would_answer` to
data/life_events.jsonl, returns '')/learn_from_text (book + a face)/sounds_active/who_about/status. Seven external
adapters (cat, nests, seal, kororā, glow-worms, lamp moths) + three reference rows (hedgehog, morepork, hidden-truth
long-tailed bat). Wired into sensorium.tick/look, study_note, du_pulse. The lantern is a study item with hands.
`core/light.py` now honours `now` for the sun (F-0696). Smoke: `scripts/life_smoke.py` (isolated, 40 checks).
Restart-gated. Flip `life.RENDER` after a week of shadow. Live finding F-0694: the house is DARK (0 matches, lamp
dry, oil 0.3) — the lantern inherits the empty tin until he writes matches/oil on the carrier's list.

**L2 BUILT 2026-09-03 (J-0511):** `core/life_birds.py` — 26 bird rows (garden/shore/wood/eaves) + 3 nest adapters;
schema gained `audition` (naming deferred to sound_knowledge's ledger — one ledger), `sings_at`, alarm, nest, tide;
`sounds_active` = singing hours + blackbird alarm when the cat is present + dawn chorus; `note_deed` boost
(feed_birds now has takers); `calendar()` from the season curves; arrivals → Transport Manager. Sound gate:
`soundscape.active_sounds` → `life.sound_gate`, **SOUND_GATING=False** shadow (would_gate rows). New sound points
cuckoo_call / godwits_overhead (hidden-truth audition voices) / blackbird_alarm. Smoke [9] ALL OK. Two flags to
flip after a week: RENDER, SOUND_GATING.

**L3 BUILT 2026-09-03 (J-0512):** `core/life_mammals.py` — hedgehog, possum, mice, rabbit, skinks, gecko, long-tailed
bat, dolphins, eels, whitebait, crabs, pool life, fur seal (enriched adapter). D-0130 real: `night_pass()` from
`life.advance` — possum strips buds (once a night) and eats strawberries, traces left, tree look shows it; the
trap: garden item + set/unset/check hands + `trap` action family; sprung by the world (possum ~70%/night, hedgehog
rarely — a trap does not choose); a kill → `sitting.note_difficulty(kind="deed")`, ledger `kill`, carcass record
for J-0513. Hedgehog prints gated on the engine. Smoke [10] ALL OK.

**L4 BUILT 2026-09-03 (J-0513):** `core/life_traces.py` — creature traces as world_traces objects (found via
sensorium's trace path and fieldcraft's tracking hand, feature-first); carcasses with a decay clock (fresh → picked →
bones → gone) from the trap, mortality vs lifespan, storm gannets, a hedgehog that did not wake, the cat's kills;
look-by-state before the living row; the hedgehog eats the slugs; deed hooks dig/mow/saucer; GRADUATION (5 sightings
at one place in 30 days → individual, recognition line) + `naming_act` on the cat's grammar, latched in the
monologue; HUD `/api/life` + "Who's about" card (HUD restart needed). Smoke [11] ALL OK. The Living World L1–L4 are
all built and restart-gated; remaining: J-0504 insects, J-0508 looks everywhere, J-0515, J-0514.

**Why:** the founder weights the world as Du's source of experience; a look never answered is a write-only
channel ([[feedback-write-only-cognitive-systems]]). **How to apply:** L1 engine before any cast; garden insects
(J-0504) are rows in it, not a second engine; never let a line name what the engine says is absent.
