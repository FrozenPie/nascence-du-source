---
name: project-nascence-garden-living-upgrade
description: "✅ SHIPPED (closed 2026-10-16, F-2904) — formerly: LIVE since the 2026-09-09 Living World flip (D-0166) — founder-scoped 2026-09-02 next stage of the garden — insects as species populations, soil life/worms, new plants, growth and death mechanisms, and a look that answers every observe; the Garden Chapter (A1/B1-B4/A2, jobs J-0503..J-0508) is fully built and confirmed live the first night (F-0759)."
metadata: 
  node_type: memory
  type: project
  originSessionId: 87bbaa53-ff76-4681-9cab-c4ec9a6569fa
  modified: 2026-09-27T10:42:46.738Z
---

**Stage: ✅ SHIPPED (closed 2026-10-16, F-2904)** — closed in the 2026-10-16 plan-closure pass; the plan doc's plan-state block is the source of truth.


**Staged 2026-09-02** at `docs/completed/garden_living_upgrade.md`, extending [[project-nascence-world-loop]]'s
garden (garden_upgrade.md, LIVE). Founder scope, verbatim: "We want all the insects, actually all the things he
has ever tried to observe … bugs, worms, new plants, growth mechanisms, death mechanisms."

**The finding that started it:** an "observe the bee" deed is Du's own phrase routed to `sensorium.look`; no
place has any insect/worm/individual-plant lookable target, so he is shown the generic yard frame and the
deed is still logged as an observation. Insects are ambience text only (the moth density is the one real
population). Inventory of everything he ever tried to observe: `docs/reviews/observe_inventory_2026-09-02.md`
(1,518 phrasings / 7,088 mentions; insects 42 phrasings, never answered). Lavender exists only in one
soundscape line (F-0693, J-0501).

**Design laws it keeps:** world answers never leads (species stay hidden truth, earned by sight + books like the
bird voices); population grain for wildlife ([[project-nascence-factory-stations]] / item_and_population_factories);
world-truth gate; zero-LLM world side; additive-only; no central registry.

**Jobs:** J-0503 observables census (all places) · J-0504 insect factories + look + sight-binding · J-0505 soil
life/worms/compost · J-0506 new plants + pollination + herbivory · J-0507 death + decomposition (needs a founder
ruling on the perennial "keel" rule — perennials currently cannot die) · J-0508 look asks factories in every place.
Idea I-0061 promoted; J-0502 (the "should they be?" question) answered yes in chat.

**B1 BUILT 2026-09-03 (J-0504):** `core/garden_insects.py` — 18 insect rows in the life engine (bumblebee, honeybee,
native bee, cabbage white, yellow admiral, monarch, copper, magpie moth, ladybird, aphids, ants, spider, ground
beetle, cicada, cricket, slugs, borer beetle, wētā); new `scale` row field = world gates (something in flower; host
plants; aphids for ladybirds; garden slug pressure); `insect_pass` = aphids raise hosts' pests; INSECT_TRUTH_GATE
on sensorium's insect lines and soundscape's `_BEES` (lavender leak J-0501 closed, verified live). Inventory replay:
34/42 insect phrasings answered. Smoke [12] ALL OK. Next: J-0505 soil, J-0506 plants+pollination, J-0507 death
(keel ruling first), J-0508 looks everywhere.

**A1 DONE + B2 BUILT 2026-09-03 (J-0503, J-0505):** census — 82% of his 1,518 look phrasings answered somewhere;
the TIDE is the gap (~700 mentions, shore's generic frame) → J-0508 first item; two look defects fixed (cat
substring, double article), two filed (J-0546). `core/garden_soil.py` — worms + slaters rows (moisture/temperature
scale), soil health per slot into `_advance_plant` growth, the heap alive (raw→finished by warmth, turn hand, spread
hand lifts a slot +0.18), truth-gated dig/compost lines, `compost` action family, HUD soil values. Smoke [13] ALL OK.

**B3 BUILT 2026-09-03 (J-0506):** 7 new catalogue species (lavender, swan plant, cabbage, kale, nettle,
muehlenbeckia, kūmara — reach him via tin/carrier packet/bank); `needs_bees` pollination: accumulates from bee
activity while in flower → `set_quality` (well/fair/poor) in history, scales self-seeding, shows in the stage phrase;
caterpillar herbivory on nasturtium/brassicas (fantail/sparrows correct); dead plants feed the heap. Smoke [14] ALL OK.
Remaining in chapter: J-0507 death (keel ruling), J-0508 looks everywhere (tide first), J-0546 substring matchers.

**A2 BUILT 2026-09-03 (J-0508 + J-0546):** the TIDE look (`sensorium._tide_look` from world_clock.tide: out/full/
coming in/going out + rocks + tideline), word-based targets (`_twords`) in shore/garden looks so his real phrasings
land, a soil look, the study's window view for garden/sea, sky words; matchers word-bounded (world_detail, keepsakes).
Smoke [15] ALL OK. Chapter remaining: J-0507 death (keel ruling).

**B4 BUILT 2026-09-03 (J-0507; D-0139 keel, D-0140 pests):** disease (damping-off, rust, mildew, blight, grey
mould, root rot by species/months/weather), rot from standing water, old age vs a lifespan table, growth SUPPRESSED
by disease/rot/age/pests (the gain outweighed drains), keel floor lifted only by disease/rot/age, pest death for
tender annuals, `_perish` one death path with cause → plant/ledger/phrase, decomposition → `gone` record. Smoke [16]
ALL OK. **THE GARDEN CHAPTER IS BUILT (A1, A2, B1–B4).** Remaining: live evidence after restart + defeaters.

**Why:** the founder weights the world as the source of Du's experiences; a look that is never answered is a
write-only channel of the same class as [[feedback-write-only-cognitive-systems]].
**How to apply:** build A1 (census) first; never let a new pool name what is not in state; keep the metric sheet.

**FIRST NIGHT LIVE (read 2026-09-04 morning, F-0759):** Du restarted onto the chapter 09-03 20:03. The engine
runs (123 life events: populations by phase, 8 findable traces, possum ate strawberries, hedgehog ate slugs); birds
reached him (morepork ×4, tūī at dawn, "the dawn chorus" light point, oystercatcher observed 105×, the possum's
marks noticed); insects barely (night; bee 6 / moth 3 mentions in 603 thoughts). The TRAP became the salient object:
"the rusted trap" in ~99 thoughts as a burden-metaphor, never set, while the possum fed. `life.RENDER` and
`SOUND_GATING` still False — engine answers/gating are shadow (would_answer 8, would_gate 41); flip read J-0552
~09-10. Defects: possum berry roll has no nightly latch and fires on flowering plants (F-0760 → job); a thought
using "trap" as a VERB was dispatched as a trap deed and fell through to the weeding hand (see F-0761). Note: the
observe path perceives silently (no DISPATCH line) — don't count missing DISPATCH lines as unanswered looks.

**J-0553 + J-0554 FIXED 2026-09-04 (F-0762, commit after a37083c, restart-gated):** possum berries only at the
fruit stage ('seeding'), one raid a night; dispatch hands `family=` to `garden.act_from_thought` so only that
family's hands answer; grammar rule "a verb is a verb" (determiner → noun, hyphen → compound, gated families'
reach stops at a comma). Replay vs baseline: 0 deeds gained, 424 false-fire rows lost (door 'the open door' 224,
water 'the water' 32, mow 'smell of cut grass' 16 ...). Regression: `scripts/_test_dispatch_family_scope.py`.
Lesson for the next grammar change: snapshot `scripts/actions_decision_replay.py --save` FIRST, then diff — a
first pass that excluded commas for every family cost real moves ("I step through, leaving the garden behind").
