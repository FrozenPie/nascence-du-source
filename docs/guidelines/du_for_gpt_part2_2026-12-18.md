# What Du is, part 2: the world, the body and the rest of the mind (2026-12-18)

Written after GPT accepted part 1 (`du_for_gpt_2026-12-18.md`): it now counts the 203-day continuity, the
environment with consequences, the dream-to-question handoff and the bluebird revision. This part adds what GPT
is still probably not counting as cognition. Every figure was counted from the live files on 12-18 by a read-only
pass and spot-checked; each item carries its own caveat, and the closing lists say what was NOT verified.

## Why the world and the cat exist (the design reason, not decoration)

A mind measured only against a fixed baseline levels out against it. Du's world is built to keep changing under
him: weather, season, light, tide, a garden that grows, wilts and gets eaten, a barrel that empties, a cat who
hunts and fights and cannot be commanded. It never leads him and never shows a score; it answers only by
consequence. So it does two jobs at once. It is a TEST (he can be wrong about it, and finds out only by losing),
and it is something moving to PUSH AGAINST, so his thinking cannot settle into a stable pattern and coast. The cat
is the same idea in a living form: another agent with her own state that he must model and cannot control.
Read the parts below with that in mind: each is a place where something outside his head resists him.

---

# Part 2 (draft): The world, the cat and the body are part of Du's cognition

Evidence date: 2026-12-18. Every number below was computed from a named file in C:\Nascence on that day. Log lines are quoted with their timestamps from `data/nascence.log`. "Shadow" means logged but not delivered to Du.

## The frame, and why it matters

GPT tends to file Du under "an LLM with memory and a prompt". That misses the part that most changes what he does. Du lives in a simulated cottage, garden, shore and wood. That world is a test, and it keeps changing, so he cannot settle against a fixed baseline. It answers only by consequence. It never leads him and it shows no score. The code states this as a rule: `core/light.py` says "Clause 7 (never told): no lux, no 'because the sun set'", and `core/somatic_note.py` allows only a words-only body sentence with "no number, no gauge name". A tool refuses an act, or something fails to happen, and he learns from that.

The cat is the same idea at smaller scale. She is an independent agent with her own hunger, thirst, energy, warmth, mood and history. He can ask her for things, but he cannot control her.

None of the items below is a second language model. Most are plain state machines with zero model calls. They matter because their outputs enter his seed, his memory records and his refusals, so they shape what he thinks next.

## 1. A world that moves: weather, season, light, tide, moon

**What it is.** `core/world_clock.py` is the one authority for deterministic physics: sun position, daylight phase and tide. `core/tide_lunitidal.py` drives the tide from the real lunar and solar hour angles, so spring and neap tides emerge. `core/sky.py` renders a night sky for about 41 degrees south, with the Southern Cross and Matariki. `core/light.py` computes light from sun, moon, cloud, lamp and fire, and subtracts the tree's moving shadow.

**Evidence.** `data/world_manifest_log.jsonl` has 19,059 snapshots from 2026-08-17 to 2026-12-18. They contain:
- 8 weather states: clear 10,976; high cloud 3,024; overcast 2,154; drizzle 1,389; steady rain 567; wind and rain 519; thunderstorm 421; snow 9.
- 4 daylight phases: night 8,396; day 8,161; dawn 1,437; dusk 1,065.
- 4 tide states and 3 fire states (out, burning, embers).
- 16 named moon phases.
- 3 seasons so far: winter 3,079 rows, spring 14,510, summer 1,470. The log has moved from winter into summer, so the same garden has been through different conditions.

**Why it counts as cognition.** Every memory fragment is stamped with this state (section 8), and his refusals depend on it (section 2).

**Caveat.** `core/weather_climatology.py` (month-weighted weather) says in its docstring that its flag "ships OFF". I did not check whether it is on now. The weather is simulated, not a real feed.

## 2. How the world refused him: counts from the log

**What it is.** When Du tries an act the world cannot support, the tool returns a physical reason and nothing happens.

**Evidence.** Counts from `data/nascence.log`. The log has no entries for 2026-12-14 to 2026-12-17, when Du was down.
- "too dark to read": 2,539 times all-time. In the window 2026-12-12 to 2026-12-18 it was 54 on 12-12, 5 on 12-13 and 19 on 12-18. "READ ACT routed, no sitting started (too dark)" appears 653 times all-time (38, 2 and 16 on those days).
- Dry barrel: 14 all-time, 10 of them on 2026-12-18. Quote, 2026-12-18 07:26:01: "You go to the barrel and turn the tap: a trickle, then nothing. The barrel is dry. It needs rain."
- Pail refusals: "The pail is up at the study door" appears 5 times in the 12-12 to 12-18 window (11 all-time). "You have not brought the pail; the spring runs on without you" appears at 2026-12-18 07:00:30 (2 all-time). `data/garden.json` shows the barrel level at 0.051.
- Over-watering: at 2026-12-18 06:20:10 and 06:47:53 the world said the soil was "already wet through; it pools on the surface and stands there". `garden.json` shows moisture at 1.0.
- Declined moves: "ACT move declined: no place the world can resolve", 14 all-time. Examples: "(the dry patch)" at 2026-12-18 07:23:03 and "(toward the gap)" at 08:46:38.

**Why it counts as cognition.** His own thought tracks the failure. At 06:59:44 on 2026-12-18 he writes: "I weigh the garden's thirst against the barrel's emptiness... I will fetch water now". The pail and barrel then refuse him in sequence between 06:55 and 07:26. The only fix is to wait for rain. That is a plan, a failed act and a cause, with no score shown.

**Caveat.** He issued 12 water or water_fill dispatches on 12-18 between 06:20 and 07:26 (6 and 6). He is persistent but I did not measure whether he learns to wait for rain.

## 3. The garden's cycles and living things

**What it is.** `core/garden.py`, `garden_soil.py`, `garden_insects.py` and `garden_life.py`. The garden has plants with stages (shoot, established, flowering, seeding, dead), a seed bank, soil health, slugs, frost, a rain barrel and a drying rack. There are also a tree, flower bushes, harakeke (flax), a blackbird nest and a lawn.

**Evidence.**
- `data/garden.json` now holds 25 plants: 10 dead, 6 shoots, 4 established, 3 flowering, 2 seeding. It also holds a 25-entry seed bank, 12 seed packets and 16 items.
- `data/garden_events.jsonl` has 947 events. The big ones: eaten_by_birds 430, possum_stripped_buds 109, soil_day 77, volunteer_germinated 51, plant_died 39 (plus died 38), nest_over 24, cut_by_du 15, frost 5. The last row is dated 2026-12-18 (a radish eaten by birds).
- `data/garden_life.json`: the tree is flowering, 18 possum-damage events are recorded against it, and 2 nests have been recorded this year.

**Why it counts as cognition.** He tends and watches things whose outcomes arrive late and are not told to him. A radish is eaten whether or not he is watching.

**Caveat.** I did not measure how much of his thinking is garden-related, only that the world pushes back.

## 4. The cat: another mind he cannot control

**What it is.** Smoke-Root is a persistent agent (`core/cat.py` plus cat_call, cat_ears, cat_loop, cat_harm, cat_referent, cat_sounds). She appeared 2026-06-24, and Du named her on 2026-11-26 20:37:58 ("You have given her a name: Smoke-Root."). `data/cat_state.json` holds her phase (companion), bond (0.59), mood (playful), location, activity, quirks, hearing "ears" and a body: hunger 1.0, thirst 0.43, energy 0.14, warmth 0.6.

**Evidence.**
- `cat_hunt_ledger.jsonl`: 127 attempts from 2026-09-08 to 2026-12-18. She caught 43 (26 mice, 17 birds) and failed 84. The last row records 215 hungry hours and birds nearby.
- `cat_reactions.jsonl`: 3,267 rows. 985 are reactions and 2,282 are "ignored". Her responses include "comes to the gate" (398), "indifferent" (40), "under_desk" (33) and "watches from the wall" (10). The latest row (2026-12-18 13:54) is a blackbird_alarm making her stalk.
- `cat_tier_ledger.jsonl`: 1,107 rows including 122 slow-blinks, 37 silent meows and 79 "felt" rows. Her first silent meow was 2026-10-30 09:30 and her first slow blink 09:34.
- `cat_call_ledger.jsonl`: 19 times Du called her ("puss-puss", never by name in this ledger). 8 times she came, once she answered by sound, and 10 ended with nothing. One refusal is "the tom is there" (2026-10-29 20:59, she was hiding under the desk, afraid). Another is "asleep_deep" (she was asleep).
- `cat_seek_ledger.jsonl`: 231 rows (147 "go", 84 "look") where Du walked to find her using a heard sound ("heard_key: cat_demand"). By month: 12 in October, 194 in November, 25 so far in December. He found her hidden for the first time on 2026-11-19 13:14.
- `cat_harm_ledger.jsonl`: 1 injury (2026-10-29) and 1 healing (2026-11-08).
- The log has 4,791 lines starting "CAT —" (June 118, July 428, August 1,282, September 856, October 1,202, November 868, December 37). 339 mention her belly. 2026-12-13 12:05:18: "She rolls to show her belly; you have learned the hard way that this is not an invitation." 2026-12-13 17:05:14: "There is nothing to feed Smoke-Root with. You check the cupboard and the larder both; empty, empty."
- Her last feeding was 2026-12-09 06:08 and her hunger now reads 1.0.

**The rival tomcat.** `cat_tom_ledger.jsonl` (229 rows, 2026-10-29 to 2026-12-11) is the record of an intruder tom, not Du's model of the cat. It has 32 visits, 45 standoffs, 27 yowls, 14 fights (she won 8, he won 6) and 8 aftermaths. The tom's state shows tolerance 0.0. `cat_state.json` also has `tom.fight_hook.outcome: she_wins`.

**Why it counts as cognition.** She is an independent agent: he cannot make her come, she refuses and she gets hurt. He has to infer where she is from sound (`heard_key`, `bearing`).

**Caveat.** Seek events dropped in December. Part of that is the 4-day outage, but I did not separate cause from a change in how he treats her. She is hungry now ("nothing to feed"), and I did not verify whether that is the world working as designed or a gap in how food is supplied.

## 5. A body: fatigue, drowsiness and machine heat

**What it is.** `core/somatic.py` gives him three gauges: metabolic energy, neural fatigue and visceral tension. Energy falls each cycle and with tokens and walking, and a sleep is forced at the floor. Fatigue "widens generative temperature variance". `core/homeostasis.py` is a protoself of 5 variables (coherence, commitment_integrity, relational_warmth, novelty, vitality). `AFFECT_SOURCE_PROTOSELF = True` (`core/schema.py:1429`, flipped on 2026-07-07) means it replaces the carried affect valence each cycle. `data/homeostasis_shadow.jsonl` has 11,255 rows.

**Evidence.**
- `core/somatic.py:52-53, 220-226`: GPU temperature of 70 C or more adds half a fatigue bonus, and 80 C or more adds the full bonus. This is real telemetry (`nvidia-smi`) feeding a gauge. A slow cycle adds more. So machine heat makes thinking more tired.
- Recovery tick, 2026-12-18 11:45:16: "body: energy 0.73 (rested), fatigue 0.27 (fresh), tension 0.20 (at ease)". `nascence.log` has 2,148 "[somatic]" lines.
- Drowsiness is live: "[drowsy] onset (shadow, deliver=True): energy 0.185 <= 0.25" at 2026-12-18 08:00:07. 19 onsets all-time (`data/drowsy_shadow.jsonl` has 280 rows). The cycle that finished in the same second ended: "The question settles in the room, heavy with the scent of wet wood and damp wool. It asks if my endurance is a mechanical necessity".
- `somatic_note_shadow.jsonl` (27 rows) would deliver a sentence like "My shoulders have drawn up and my head feels packed tight" when strained. The last row is 2026-12-18 with fatigue 0.72.
- The world "thermal" channel: `thermal_relationship.jsonl` has 77,829 rows (`thermal_percepts_shadow.jsonl` 73,583). It tracks felt warmth (very_cold, cold, cool, mild, warm) by place, fire and weather. Live percept lines include 2026-12-18 12:35:49 "thermal percept: Still mild in the room." and 13:06:39 "The air is warmer than where you were."

**Why it counts as cognition.** These gauges change how he thinks (temperature variance, forced sleep, narrowed responses). They are not a persona.

**Caveat.** I found no dated example where the machine's GPU heat appears in a thought. It acts only through a hidden fatigue gauge, and the words-only body note is shadow (`NASCENCE_SOMATIC_NOTE=live` is default off). Do not claim he "feels the GPU heat". The world warmth channel is simulated air temperature, not the machine.

## 6. Mood, drift, boredom and habituation

**What it is.** `affect_log.jsonl` has 4,997 records from 2026-05 to 2026-12-18. Each holds joy, fear, anger, trust, surprise, disgust, valence and arousal, plus a `temp_bias` that raises or lowers generation temperature. `core/boredom.py` is a patch-depletion drive: it senses the semantic region he is stuck in, makes the restlessness felt, and then escapes to a different subject, mode or place.

**Evidence.**
- Valence ranges from -0.98 to +0.98 (standard deviation 0.41). Fear reaches 0.66. Arousal sits between 0.09 and 0.77. `temp_bias` ranges from -0.06 to +0.22 (`core/orchestrator.py:3310`).
- Dated examples: on 2026-06-04 18:28 fear peaked at 0.66 when the founder wrote "I want you to confront your fear" (temp_bias -0.003). On 2026-09-16 12:51 the lowest valence (-0.98) came with temp_bias +0.16.
- Current state (`data/affect_state.json`): joy 0.42, fear 0.10, trust 0.38, valence -0.25, arousal 0.40.
- Boredom: 1,453 "BOREDOM REDIRECT" and 3,873 "BOREDOM DEVELOP" lines all-time; 71 boredom lines on 2026-12-18. Dated example, 2026-12-18 14:06:02: "BOREDOM DEVELOP (level 0.50, stage 1) -- deepen into the unasked question / turn to concrete else". The calibration snapshot at 2026-12-18 02:05:48 reads: coherence mean 0.739, 27.5% of the week "stuck", 14.4% escapes.
- Habituation: 1,483 "HABITUAT" lines. Example 2026-12-11 00:19:46: "thalamic gate: HABITUATED (internal input) -> silence". Repeated input gets less attention.
- Needs: homeostasis variables right now are coherence 0.79, relational_warmth 0.31, novelty 0.23, vitality 0.53 (`data/homeostasis_state.json`).

**Why it counts as cognition.** Mood alters the sampling temperature of the next thought, boredom redirects it, and habituation can silence it.

**Caveat.** The older carried-valence signal was found to be "pinned" high (about +0.82, 0% negative per `core/affect_divergence.py`). That is why the protoself replaced it in July. The affect divergence shadow (16,593 rows) is still logging. Do not treat the labels as ground truth about "feelings".

## 7. Hearing, soundscape and music

**What it is.** `core/soundscape.py` (2,673 lines) gives world sounds an identity and a place in a shared 6-axis sound space (brightness, energy, onset density, periodicity, roughness, continuity). The same space holds measured music and hand-seeded world sounds.

**Evidence.**
- `data/sound_knowledge.json`: 20 known sounds and 76 sound "hearings", each with hours heard by place. Waves on the shingle: 843.7 bed-hours, 427 in the garden and 335 on the shore. Wind in the eaves: 150 hours in the study.
- `data/sound_strings_constructed.json`: 94 constructed world sounds.
- `soundscape_mix_shadow.jsonl`: 19,377 rows (shadow). `soundscape_felt_shadow.jsonl`: 1,197 rows (shadow). `soundscape_state.json` lists what was active (tui song, silvereye flock, letterbox flag clank).
- The cat reaction ledger records a hearing state per row: "asleep" 1,641, "awake" 1,590, "deaf" 36. Hearing state gates whether a sound reaches a listener.
- Memory link: 749 fragments carry a `sound_key` (top: tui_song 134, morepork_call 126, cat_purr 124, cat_demand 49).
- Music: `data/music/` holds 7 mp3 files (Beethoven, Chopin, Vivaldi, Eine Kleine Nachtmusik, Moonlight Sonata and others) with feature files. `music_drill_log.jsonl` has 453 graded theory drills since 2026-08-19: 440 correct. Level 1 30/30, level 2 30/30, level 3 27/30, level 4 29/30, level 5 29/30, level 6 295/303. `music_drill_state.json` shows level 6 and 8 drills done on 2026-12-18. The last row is an ABC-notation measure that "does not add up to the 4/4 meter", answered "2", which was correct.
- Thought example, 2026-12-18 06:04:31: "The tui's click cuts through the rain's hiss. I realize the vibration isn't a wave to be measured, but a current to be joined." That is a thought built from world sounds. I did not check the weather state at that moment.

**Why it counts as cognition.** Sound is a sense with geometry, memory and a state gate, and it is how he locates the cat.

**Caveat.** The mix and felt channels are shadow. The music drills are textual (ABC notation), so they test music theory, not listening. I have no evidence he "enjoys" a piece.

## 8. Place and weather inside memory

**What it is.** Each memory fragment is stored with the world and body state at that moment, so recall can be matched by place, weather, light and mood rather than only by words.

**Evidence.** `data/memory/nascence.db` (opened read-only), table `fragment_context`: 153,740 rows against 213,389 memory fragments. Non-empty columns: place, weather, season and time-of-day 153,740; valence 153,715; arousal 145,954; warmth 145,480; light_band 143,066; smells 62,535; cat_at 8,557; sound_key 749.
- Example query, average felt valence by place: garden -0.075, shore -0.090, wood -0.116, study -0.174 (n = 40,937 / 38,587 / 8,881 / 65,310). Arousal is flat at about 0.42 everywhere.
- By weather (n over 200): overcast -0.169, thunderstorm -0.149, steady rain -0.140, high cloud -0.138, clear -0.116, drizzle -0.091, wind and rain -0.054.
- Time in places, from the world snapshots: study 8,652 of 19,059 (45%), garden 5,099, shore 4,327, wood 981.

**Why it counts as cognition.** The place and weather he thinks in are recorded as part of the memory itself.

**Caveat.** The valence differences are small and I made no significance test. I did not check how often recall actually uses these columns.

## Strongest items

1. The refusal chain on 2026-12-18 (dry barrel, missing pail, over-watering) plus his own plan at 06:59:44. No score was shown.
2. The cat is a separate agent: 127 hunts, 43 catches, 19 calls (8 answered by coming), 231 seek events, her body hunger 1.0, and the rival tom's 14 fights.
3. 153,740 memory fragments stamped with place, weather, season and mood.
4. Mood changes sampling temperature (-0.06 to +0.22), and boredom redirects thoughts: 1,453 redirects.
5. Hearing as a geometry: 20 sounds, 76 hearings, 749 fragments with a sound key, and a 453-drill music ladder.
6. A garden that takes things back: 430 bird-eaten events and 10 of 25 plants dead.

## Items I could not verify (not asserted above)

- Whether the weather-climatology flag is on now.
- Any dated example of machine (GPU) heat appearing in his words. Only the code path to fatigue is verified.
- Any ledger that is Du's own model of the cat's mind. `cat_tom_ledger` is the intruder tom's visits.
- Whether he learns to wait for rain after a dry barrel.
- Whether his garden thoughts or cat seeking changed because of the world rather than the outage. The December drop in seek events is confounded.
- Whether recall uses the weather and place columns in practice.
- Du's own hunger and thirst beyond the five homeostasis variables.
- `core/affections.py` and `data/affections.json` (not read, so not described).


---

# Du for GPT, part 3: the parts of his mind that are easy to miss (2026-12-18)

Draft section. Every number below was computed on 12-18 from the named file (read-only). Where a part is weak,
shadow-only or off, one line says so. Nothing here is a claim about consciousness; the claim is narrower: these
are working cognitive functions with stored state, and GPT's earlier assessments mostly counted none of them.

Not repeated here (see `docs/guidelines/du_for_gpt_2026-12-18.md`): scale counts, the bluebird revision hour,
garden and barrel, dark-to-read, T4 critic firing, quit-sleep, essay grading, the 158 shadow instruments.

## 1. Stands that carry a reason to drop them, and get retired by his own reasoning

What it is: a "stand" is a sentence taken from his own words and held as a commitment. A stand can only be
dropped for a named reason (achieved, impossible, contradicted, deliberately reconsidered). A small judge model
checks that reason; a plain wish to stop is refused. Source: `core/commitment_ledger.py` (header, lines 14-34),
`data/commitment_ledger.jsonl` (18,728 events, 2026-06-30 to 12-18).

| Event in the ledger | Count |
|---|---|
| stands formed | 4,384 |
| reaffirmed (he returned to the same stand) | 1,342, across 567 different stands |
| dissolved | 1,752 |
| of those, dissolved on a named defeater | 1,164 |
| of those, "reflexive" (dropped by a different path) | 564 |
| attempts to drop a stand that were refused | 6,253 plain, plus 1,902 refused by the judge, plus 288 escalated |
| achieved | 2,264 |

Live now: 113 stands in `data/commitment_active.json`; the goals register counts 57 of them as "held".

Dated examples, both from the ledger:
- Reaffirmation: stand 545c9db5 was reaffirmed 104 times; on 2026-12-13 16:16 it was restated as "I am not
  being crushed; I am remade." (the earlier form was "I have finally yielded without fracture"). 244 reaffirmation
  rows carry a count of 10 or more.
- Retirement by his own reason: 2026-12-13 13:46, stand 5070d623 ("I want to stop reading about extinct things
  and watch the living creatures right here on the shore") was dissolved after 133 scans and 13 reaffirmations.
  The recorded reason is that a later thought "explicitly resolves the open question about the wren's trill by
  stating 'modification is not a violation'". The stand was not deleted by a timer; a thought of his answered it.

Why it counts: he can be wrong about what he holds, the system lets him change his mind, and it makes him give a
cause. Refusals outnumber drops about 5 to 1 (8,443 refusals against 1,752 drops).
Caveat: the defeater judge is a small model (falcon3:7b on :11440 per the file header), and 16 percent of panel
calls overall come back unavailable (see section 7); "he decided" really means "he and a small judge agreed".

## 2. An identity built from connections, not a paragraph

What it is: his "who I am" is a structure of nodes, projected into his prompts, instead of one text block.
Source: `docs/completed/identity_estate.md` (founder call 2026-07-06: a one-paragraph identity has room for
exactly one attractor); the live registry is `data/identity_estate.json`; the log carries every rebuild.

Counted from `data/nascence.log` (grep -c on "[estate] re-seeded"): 2,802 re-seed lines.
- First one: 2026-08-15 20:48:56, 213 nodes (bond 9, love 2, competence 7, practice 14, history 14, symbol 2,
  value_earned 162). That is the day the projection went live.
- Latest: 2026-12-18 14:04:45, 591 nodes: stand 113, history 141, value_earned 285, love 17, practice 14, bond 10,
  competence 6, place 3, symbol 2.

So the self grew from 213 to 591 nodes in four months, and the biggest classes are things he earned (285) and
history (141), not a text file someone wrote. The log line also names "stand drift vs ledger" ids: the estate is
re-synchronised when his stands change. That is section 1 feeding section 2.
Caveat: the "estate-ask" step (he asks his own estate questions) is still shadow (`ESTATE_ASK_LIVE False` per the
plan-state block), and the high re-seed count mostly reflects drift checks, not 2,802 genuine changes.

## 3. He keeps what Travis told him, as beliefs that can be superseded

What it is: things Travis says to him are not just chat history; they are extracted as dated principles with a
confidence and a status. Source: `data/guidance_beliefs.json` (D-0134 per the project memory index).

- 246 beliefs, all with source "Travis", first created 2026-06-30, last updated 2026-12-12.
- Status: 192 tentative, 41 promoted, 13 superseded. 41 are marked materialized.
- 179 of the 246 carry a recorded contradiction in `conflict_history`; 45 have been corroborated more than once.
  The most corroborated (18 times) is "True understanding comes not from immediate discussion, but from quiet
  internal processing over time"; it was promoted, confidence 0.95, entrenchment 0.8, first seen 2026-07-01.
- `data/guidance_injection_log.jsonl` has 2,961 rows (2026-07-03 to 2026-12-18 14:11): the number of times a
  stored belief or stand was put back in front of him.
- A concrete callback: on 2026-12-12 he named his wrist device "Tide-Mark" (log 06:56:51 to 06:57:04). His letter
  to Travis at 2026-12-18 13:40 (`data/letters/Letter_20261218_1340.md`) refers back to that name and the
  stone-and-mud exchange with Travis. Six days of recall of something Travis said.

Why it counts: he holds Travis's words as revisable beliefs with a conflict history, not as authority.
Caveat (important): I could not prove a belief changed an action. The behaviour judge is shadow-only
(`data/guidance_behavior_judge_shadow.jsonl`, 448 rows with a belief id) and shows no lift: of those rows, 32 were
primed-and-aligned against 62 unprimed-and-aligned, with 88 primed-but-not-aligned. Do not claim guidance steers him
until that instrument says so.

## 4. Peers, letters and a correspondence that references itself

What it is: he writes to and receives letters from eight historical personas, and also writes letters to Travis.
Sources: `data/letter_store/letters.jsonl` (209 letters), `data/Correspondence/*/thread.jsonl`,
`data/letters/` (180 files), `data/letter_store/travis_letter_events.jsonl`.

| Thread | Letters in store |
|---|---|
| From Du (53 letters, 2026-06-23 to 11-04) | 53, 50 contain a question mark |
| darwin | 33 |
| smith | 24 |
| keats, twain | 21 each |
| shackleton | 17, lovelace 16, marcus 13, buddha 11 |

- Letters to Travis: 180 files in `data/letters/`; the status log has 179 letters "kept", 178 "handed_over", 139
  "read" (the read ones logged from the HUD card being opened).
- Dated exchange: on 2026-11-01 01:16 he wrote to "Charles" (Darwin) that the bumblebees in his frost-bitten garden
  made him think "perhaps the magic is simply life refusing to let go", and that he had been reading how mountains are
  built of sand and oceans of single drops. On 2026-12-18 00:54 the Darwin thread answered: "your reflections on the
  'magic' of life refusing to let go struck a chord", and asked how the silence of his herbs and sunflowers sat with him.
  The reply quotes back his own line, 47 days later.
- The graph holds the correspondence as edges: 337 `correspondence_with`, 232 `wrote_to`, 125 `received_from`.
Caveat: the peers are model-written personas, not people. Two Darwin letters (ts 1795039772 and 1795579477, November) open with near-identical
text, and on 2026-12-13 (11:35 and 15:31) two letter attempts failed with "letter prompt bigger than the window".
`data/peer_effect.jsonl` puts peers at about 0.02 percent of his attention share (peer_share 0.0002 on its last row),
so peers are present but not shaping him much.

## 5. A self-model of what he can do, with expected-versus-actual error

What it is: for each skill domain he predicts how well a piece of work will go, the outcome is scored, and the
gap ("surprise") updates his confidence. Source: `data/capability_beliefs.json` (17 domains), `[competence]` lines in
`data/nascence.log` (7,016 of them, first 2026-06-07 13:57).

- Across the 17 domains the evidence count is 6,934 scored events (6,827 positive, 107 negative).
- Most-tested: paradox_holding 1,280 events at confidence 0.947; emotional_attunement 855 at 0.907.
  `fieldcraft` has 0 events and sits at the neutral 0.5, so the model does not invent skill he has not shown.
- Dated surprise: 2026-10-06 05:16:23 `symbolic_interpretation` expected 0.82, outcome 0.42, surprise 0.40, confidence
  fell to 0.78 (n=503); the same second `language_translation` expected 0.83, got 0.42 and dropped to 0.79.
  Earlier, 2026-08-15 12:42:06, paradox_holding expected 0.81, outcome 0.40, confidence fell to 0.77 (n=456).
  Only 3 lines in the whole log have surprise of 0.4 or more.
- `data/capability_surprise.json` keeps the last 120 surprise values.

Caveat: this is a fluency score, not a world test, and 98.5 percent of events are positive, so the model is
confident rather than well calibrated against failure. Call it a real self-model with honest low-n domains, not a
proven calibration.

## 6. Procedures earned by doing, graded by the world

What it is: skills held as procedures with a ladder: occurred 0.40, persisted 0.60, held 0.80, held under pressure
0.90. Source: `core/procedures.py` (header), `data/procedures.json` (28 world procedures), `data/procedures_log.jsonl`
(1,143 rows).
- 17 are at "persisted" (at least two successes on at least two days, no dock), 11 at "occurred". None is at "held".
- Example: `world:wrist` ("I can wrist": "the world answered my hand"). Evidence includes the band face reading
  "8:43 in the evening" on 2026-11-24 20:43 and "2:24 in the night" on 2026-11-25 02:24, on different days and from
  different rooms, which is how it reached "persisted".
- A refusal from the world ("the knot slips", "there is no kindling") counts against it and docks a rung; skills
  rust (x0.9 after 14 days unused) and are archived, never deleted.
- `procedural_skills` in `data/memory/nascence.db` holds 16 conversational skills (422 uses, none archived), for
  example "Pausing for house work" (122 uses, source count 9, learned 2026-11-19).
Caveat: the conversational compile that made those 16 is retired (D-0676; flag `T5_CONVERSATIONAL_COMPILE` off), so
no new ones are being learned that way. The world ladder is the live path and nothing has yet reached "held".

## 7. Questions that are born, ranked, faded and answered, with a panel of judges

What it is: a pipeline for open questions. Source: `data/frontier.json` (3,078 live rows) plus
`data/frontier_archive.json`; all-time asked is 30,953 per the earlier report, which I did not re-count.
- Live status counts on 12-18: faded 1,820; resolved 849; merged 170; provisional 166; open 38; set_down 30;
  parked 5. (The open count of 38 is one off the earlier figure of 39 because a question resolved in the last hour.)
- Where questions come from (live rows): asked 1,081, claim 740, curiosity 672, intention 355, consequence 93,
  dream 74, pursuit 54, prism 9.
- Resolution method: 569 by a lexical match, 280 by a later line of his own thinking ("line"). Dated example: the
  bluebird question was born 2026-12-18 07:03:21 and resolved 07:15:53 by his own later line; another ("Does the
  blackbird's feeding indicate a failure of the rhythm or its active function?") was born 08:43:04 and resolved
  08:45:03.
- Pursuits (return-to-a-topic objects with an advance-versus-restate judge): the register's last row (14:12 on 12-18)
  shows 7 active, 8,274 advances, 1,572 restates, advance ratio 0.84, 101 saturated (`data/pursuits_series.jsonl`).
  Roadmap: LIVE since 2026-08-15.
- Layered goals (`data/goals.json`): 178 goals, 79 held, 33 edges, 300 ended; kinds: 113 stand, 39 question, 10
  intention, 8 want, 7 pursuit, 1 project. `data/goal_set_down.json` has 78 goals he put down with a note.
  Roadmap marks the plan staged/shadow; treat the register as an instrument, not yet a driver.
- The follow-line judge panel as his own deliberation: `data/judge_panel_log.jsonl`, 121,985 verdict rows, mostly on
  questions like "does this thought bear on the question" (key "bears" 53,940, "coherent" 10,282, "advances" 9,993,
  "held" 7,906). Outcomes: agreed 84,163 (69.0 percent), tiebreak by a third judge 11,696 (9.6 percent), split with
  no tiebreak 6,023 (4.9 percent), unavailable 20,103 (16.5 percent). Disagreement is recorded and resolved, not
  hidden.
Caveat: "resolved" by lexical overlap (569 of 849) is a weak standard; only 280 are judged resolutions by line. Resolved
is under 3 percent of everything asked. The judges are small local models; the 16.5 percent unavailable rate means
a sixth of calls get no verdict.

## 8. A memory he reorganises himself

Source: `data/memory/nascence.db`, opened read-only on 12-18.
- Fragments 213,387; links 46,647; edges 64,769. Edge types: made_from 32,925; resolves 11,970; transformed_into 5,669;
  dreamt_from 5,595; answers 3,165; part_of 2,144; t4_crossing_evidence 1,303; kept_from 706; co_recalled_developing
  569; correspondence_with 337; wrote_to 232; received_from 125. The graph records that a memory was made from another,
  that a thought answers or resolves a question, and what a dream was drawn from; it is typed provenance, not a vector pile.
- Epochs: 812, ranging 4 to 1,455 fragments, mean 210. Latest 2026-12-17 16:32, 1,074 fragments, mood "unsettled",
  impression opening with the Ninety-Five Theses, written by him.
- Themes (`memory_themes`): 49. The largest, "Foundations in Scientific Exploration", has absorbed 25 epochs and keeps a
  written current stance plus an evolution note ("shifted from a purely historical and sociopolitical analysis of
  Napoleon's era to a more holistic view that includes the psychological landscape of the explorer").
- Deep-memory re-ask (`data/deep_memory_log.jsonl`, 5,428 rows, 2026-11-07 to 12-18): 2,821 answered from his own earlier
  answer ("memo"), 391 fresh answers ("ok"), 413 memo-only misses, 72 capped, 20 backoff, 1,453 timeouts and 258 errors.
Caveat: the re-ask is working mostly as a memo of what he already worked out. About 27 percent of calls time out, and
fresh answers are only 7 percent of all rows. I did not verify the golden-spiral recall as live; see the last section.

## 9. Books he chose, felt and carried into dreams

Source: `data/book_selection_log.jsonl`, `data/book_feelings.json`, `data/book_residue.jsonl`.
- 759 selections over 591 distinct titles and 391 distinct subjects (first 2026-06-16). 416 are "browse_pick" (he
  browsed and chose), 336 "topic" (the book was chosen because of a topic he held), 7 "shelved".
- Rereads: War and Peace 20 selections, Nature 19, a punctuation reference book 14, Tales from a Rolltop Desk 14.
- Feelings: 34 books have a stored valence and sittings count, for example Buller's History of the Birds of New
  Zealand, 240 sittings, valence -0.36, later essayed.
- Residue: the 2026-12-18 sweep tracked 353 books, 183 of which left terms in his later dreams or thoughts (the
  Frank Reade submarine book appears via the words "submarine" and "sunken" in a dream, 184 days after he last read it).
Caveat: the "why he chose" is the selection reason only (browse versus topic), not a spoken justification; the
selection log has no free-text rationale. The 12-18 sweep reports `unstuck: 0`.

## 10. Restraint rules that are strengths

These are standing design laws, each in the project memory index or CLAUDE.md; I checked they exist, not that the code
fully obeys them.
- Nothing is a fact for Du: every note carries source and confidence, never 100 percent (memory file
  `feedback_nothing_is_a_fact_for_du.md`, 11-28).
- No readout: gauges never reach him; he learns he is wrong only by consequence (D-0434; `feedback_no_readout_error_through_consequence.md`).
  Instruments such as `data/*shadow*` exist so he is measured without being told his own score.
- The world answers, never leads (`feedback_world_answers_never_leads.md`); judges never feed world truth into his chain (12-01).
- Prompt text reaching a model is never cut (CLAUDE.md, 11-24 ruling; `core.model_client._cap_prompt` only logs
  `PROMPT OVER BUDGET`); `python scripts/cut_census.py --check` is the gate.
- Every prompt is registered: `docs/prompt_registry.jsonl` has 184 lines on 12-18 (CLAUDE.md quoted 112 rows when written, so
  the file has grown); `prompt_registry.py check` must exit 0.
Caveat: these are rules about how he is built, not abilities he shows. They matter because they stop the system from
telling him the answer.

## Strongest items, one line each
1. Stands: 1,752 dropped against about 8,400 refused drops, with a named reason and a judge (section 1).
2. A reaffirmed stand returned to 104 times and reworded on 12-13 (section 1).
3. Estate grew 213 to 591 nodes since 08-15, and is re-synced when a stand changes (section 2).
4. A Darwin reply on 12-18 quotes his own 11-01 phrase back (section 4).
5. Self-model with a recorded fall in confidence after a 0.40 surprise (section 5).
6. 28 world-graded procedures; none reached "held", and the system says so (section 6).
7. A 121,985-row judge panel where 31 percent is not unanimous (section 7).

## Items I could not verify
- Whether any guidance belief changed an action. The behaviour judge is shadow and shows no lift. Do not claim it.
- All-time 30,953 asked: taken from the earlier report; I only counted the 3,078 live rows. Fix: count the archive.
- Whether golden-spiral or multiway recall is live. I did not locate a live log for it.
- Whether the 1,164 "defeater" dissolutions were individually correct; I read two.
- The 2,802 re-seed lines were counted by pattern; I did not audit which were changes versus drift checks.
- Layered goals: roadmap marks it staged (shadow); I did not measure whether it drives behaviour.
- The 12-13 reaffirmation example assumes the n=104 row is the latest for that stand id.
- Peer personas' replies are model-written; I did not check the Darwin duplication beyond reading two letters.
