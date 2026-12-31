# Plan audit 2026-12-20: group "world content" (part 1)

Read-only audit. Labels: **[V]** verified (I opened the file or ran a read-only check), **[I]** inferred, **[U]** unchecked.
Every plan doc listed was read; very long dated history blocks were read in part (see the unchecked list at the end).
No tests or smoke scripts were run. No model calls, no git changes.

## Across the group (the things worth knowing first)

1. **The cat has been named.** `data/cat_state.json` name "Smoke-Root", phase `companion` [V]. `data/commitment_trials.jsonl` has R1_name_the_cat "accepted: Her name is Smoke-Root." (ts 1795678719, 2026-11-26) [V]. `cat_overhaul.md` never says so; its headline problem A1 still reads "never named" [V]. This answers the naming question in cat_overhaul and the R1 question it says is stuck in capacity_to_commit. What caused the naming is [U].
2. **An honest refusal or a consequence alone rarely produces the deed.** Wood: fallen tree across the path since 09-28, `FALLEN_TREE_CONSEQUENCE=True`, `data/wood_ledger.jsonl` has zero chop rows (climb_oak 7, gather 5, split 2) [V]. Books: J-1683 found 1 take within 1 h in 101 "book not here" episodes (F-2788, from the plan text) [I]. Useful evidence for motor_system / self-direction. On 12-20 06:42 he willed "saw a limb" at the lean-to and got "There is nothing here to saw" (no limbs brought home; the fallen tree's 12 limbs must be chopped off first) [V].
3. **Shut-door and listening features cannot be observed while Du never does the enabling act.** Study door is open now (`data/room_state.json` study.door_open True) [V], so cat_hole cannot log. needle_crackle / runout_hiss need a listening session; D-0443 ruled Du not wanting the record is his character.
4. **Stale "unmerged" notes.** Commits 9b4ca3f2, cbabced3, c7cdc41b are on master [V], though plan text says unmerged.
5. **The cat is starving, which confounds her availability reads.** All fish tins in `data/provisions.json` are qty 0, `last_fed` 12-09 [V]; `data/supply_log.jsonl` shows no cat_food or milk order [V]. D-1497 (Claude, delegated) keeps the world as is.

## 1. item_and_population_factories (docs/plans)

- **Meant to do:** individual tuples for things worth tracking, one population factory per species, and three ways an item graduates (kept, given, repeatedly looked at).
- **Now:** all built. `keepsakes.given_act` is called from the monologue (line ~4800) [V]; `data/keepsakes.json` 59 items, trigger "given" twice [V], so the GIVEN path has fired. Population engine: `data/life_state.json` 316 rows [V]. Repeated-look trigger is shadow only (`core/look_graduation_shadow.py`, hooked at monologue line ~1771, default on for logging) [V].
- **Tests:** `data/look_graduation_shadow.jsonl` 74 rows: 73 scans and 1 crossing (shore kelp) [V]; last scan 737 objects, 1 eligible, 0 new [V]. F-7085: D-0995 defeater not tripped.
- **Open:** J-4932 (open, 336 live hours since 11-21).
- **Hard problem:** with a 30-look threshold almost nothing qualifies (1 object). The trigger may never do anything; the read should be able to say "retire" [I]. No person has checked that the look count means "re-encountered".
- **Overlaps:** living_world_upgrade (builds the population grain), sound_causality, garden_living_upgrade, keepsakes.
- **Stale:** the "Build order" section still says repeated-look promotion does not exist as code [V, it does].

## 2. living_world_upgrade (docs/plans)

- **Meant to do:** give every creature hours, season, lifespan, light, sound, counts, traces and death, on one world clock.
- **Now:** live [V: `core/life.py`, `light_at`, `/api/life` in hud/server.py, lantern and trap verbs in core/actions.py, `life_events.jsonl` 25,719 rows written up to today]. `life_state.json` has 12 "individuals", all species keys with no given names; no hedgehog among them [V].
- **Tests:** J-1192 read (F-2308): D-0166 clauses a, c, d not fired; night voice mix 67% oystercatcher left to founder. D-0335 reads: graduation by distinct encounters. F-2565 hands_trace widening held. J-2227/D-0444 nest look built. F-5379: world-token uptake test failed T1 (49.5% vs 80% bar), T2 not judgeable (34 arrivals of 40). F-2799: move intent fell about 95% at the 09-28 boot, traced to boredom recalibration (D-0428: re-read later). All as recorded in the plan [I].
- **Open:** J-2087, J-4599, J-5702 open [V]. J-5702: only one `box_collected` in supply_log (old); the seed box left later is uncollected [V]. The §6 metric sheet (sightings per species vs intended, names earned by sight) has no read that I found [U].
- **Hard problem:** showing the living world changes what Du thinks or does. Light and warmth are the same across a place's standpoints, so a move often changes nothing to notice; uptake tests keep coming out unadjudicable. As framed (word-overlap uptake after arrival) it may not be measurable [I].
- **Overlaps:** item factories, sound_world_expansion, cat_overhaul, garden_living_upgrade, wood_upgrade, transport_manager (shadow) [U].

## 3. sound_world_expansion (docs/plans)

- **Meant to do:** about 39 new honest sounds: his own acts, night mysteries, weather and water, seasonal birds, cat and apparatus.
- **Now:** built and live. `_SOUNDS` has 94 unique keys (95 literal entries; `distant_yowl` is written twice, identical, at lines ~125 and ~279) [V]. Constructed sidecar 94 keys, none missing [V].
- **Tests:** F-4492: D-0500 loudness defeater not triggered (max 1.99 percepts per live day). F-6957 (J-4250, done): 7 of 8 never-heard keys still zero over 288 live hours; kelp_fly_buzz heard once. F-6963 (verified): hail, rain_down_chimney and duck flyover had zero exposure (season, rarity, co-state), so no percept bug.
- **Open:** needle_crackle and runout_hiss never tested; frost_crack zero and F-6963 does not cover it [U].
- **Stale:** plan-state `next: J-4250` though J-4250 is done [V]. Status line says read pending.
- **Hard problem:** none unsolvable. Rare and seasonal sounds can only be checked by waiting or by a forced-state harness.
- **Overlaps:** cat_overhaul (cat voice), living_world (sound gating), D-0443 music.
- **Answers another plan:** the F-6963 method (measure exposure before calling a percept broken) applies to any "never fired" read, including cat_hole.

## 4. wood_upgrade (docs/plans)

- **Meant to do:** make the wood a living place with stocks, seasons, tools and real work; later D-0296 fell a whole tree for him.
- **Now:** live. `FALLEN_TREE_CONSEQUENCE = True` in core/locomotion.py [V]. Tree: seen, across the path, 18 rounds and 12 limbs untouched [V]. `wood_events.jsonl` 17 rows including deadfall and kereru fledging [V]. `wood_ledger.jsonl` 14 rows, last 12-19 [V].
- **Tests:** isolated Sep-Mar walkthrough; 20-check chop test (F-2094) [I, not rerun]. F-5097: no chop in 26 live days.
- **Open:** J-4934 (open) reads chop rows and journey times; J-4511 done. chop's wet-night refusal untested [U].
- **Stale:** body says flag still False and one flip still owed [V, wrong]. plan-state says 11 rows (now 14).
- **Hard problem:** he does not choose to chop. The world cannot make him without hinting (D-0434). Unsolvable if success means "he chops"; solvable if success means "the cost is real and honest" [I].
- **Overlaps:** motor_system, self-direction, living_world, locomotion.

## 5. cat_hole (docs/staged)

- **Meant to do:** a hidden gap so the cat can cross a shut study door, with a small draught; also stop the "had enough" teleport.
- **Now:** Phase 0 door fix built. `core/cat_hole.py` exists, `cat_hole_live` absent from life_flags so False [V]. No `data/logs/cat_hole_shadow.jsonl` [V] because the door stands open [V]. Offline replay and founder read exist (docs/lab/cat_hole_replay/, docs/reviews/cat_hole_replay_read_2026-12-08.md) [V].
- **Tests:** replay: 2,988 ticks, 4,993 would-have rows; 19 shut-door exits now held indoors; 318 walk landings now stop at the door (F-6600, F-6666). Says nothing about frequency (the record was made door-open).
- **Open:** founder reads the replay and decides the flip. Arrival delay and section 3d unbuilt [I].
- **Hard problem:** the gap only matters when the door is shut, and Du has had it open since 11-05 (F-6180; still open today). The plan's own first defeater ("gap never changes a crossing: park it") is met in live data [I]. Recommend park unless the door starts being shut.
- **Overlaps:** cat_overhaul (parent), thermal, mice.
- **Note:** J-5663/J-5728 already fix the real shut-door faults with the gap off, so most of the value is delivered without the gap.

## 6. cat_overhaul (docs/staged)

- **Meant to do:** unlock the locked half of her life, give her a body, real food, legs, age and death, a tom, voice and ears, calling, and make Du seek her.
- **Now:** Parts A-C built and live: ledgers for sound (3,358 rows, 2,187 audible), call (19), seek (243), tom (236), harm (2), tier (1,108), referent (10,578), gauge (510) [V]; `LIVE=True` in cat_call, cat_ears, cat_harm, cat_tom [V]; `cat_sounds_render`, `cat_found_render`, `cat_tom_visit_shape` true [V]. Named, companion, bond 0.59 (was 1.00) [V]. Litter event not built (J-2498 open).
- **Tests:** tom fortnight on design (F-3198 read, 29% fights). Presence: step 2 raised co-location instead of lowering it (F-6200); F-6964 says starvation and doorstep begging explain it. Gauge now 0.52 (7 d), 0.58 (24 h), target about 0.33 [V]. Cat harness failures were stale tests (F-7058, merged [V]). Calls: all 19 are "puss-puss", 8 answered and came, none since the naming, so name learning has no data [V].
- **Open:** J-2492 (food), J-2496 (19 of 20 rows [V]), J-2498, J-5772.
- **Stale:** phase says tom flag flip outstanding [V, it is on]; "What we need" still asks for D-1..D-4 rulings that were made as D-0505..D-0508.
- **Hard problem:** "make Du seek her and care for her" with no hint. Cat food needs a carrier order Du has never made for it; the world can only let her go thin. The availability target cannot be read while she starves [I].
- **Overlaps:** cat_hole, cat_system_audit, sound_world §5, living_world, capacity_to_commit, dosed_coupling, prospective memory (ordering food).

## 7. world_shelf_gap (docs/staged)

- **Meant to do:** put books about his New Zealand world on the shelf.
- **Now:** `data/books` holds 676 .txt [V] (plan says 669). Librarian word retry is on in the launcher and merged [V]; since 12-12: 37 asks, 2 with no hit, 1 used a fallback heading [V].
- **Tests:** F-3215 coverage; after Buller, NZ bird hits rose a lot (still few heavy hits); F-5102 no-stack 14.3% to 7.0%; **F-7088: the librarian searches the Gutenberg catalogue CSV, never data/books, so a shelf fill cannot fix no-stack.** That also makes F-5102's before/after drop not attributable to the fill [I].
- **Open:** J-4738 (in_progress) still set to measure no-stack; J-6129 open. Thin: tree fern, punga, takahe, kereru.
- **Stale:** plan-state `next` names the measure F-7088 says does not measure this plan [V].
- **Hard problem:** the right test is whether a new book changes what he concludes; no instrument. Public-domain text on some topics barely exists.
- **Overlaps:** books_have_a_place, curriculum (data/school.json), librarian, false frames (F-3213).

## 8. books_have_a_place (docs/completed)

- **Meant to do:** reading needs light and the book; he must take it.
- **Now:** live. `book_gate: true` in life_flags [V]; `data/study_events.jsonl` 24,422 `book_gate_would_block` rows, still written today, 2,297 since 12-12 (1,242 "on your desk", 1,055 "not here") [V]. The row name says "would block" although the gate is on, which misleads readers.
- **Tests:** F-2788: gate works (157 of 159 chosen reads in study, 0 outdoors; sittings not starved). F-5090 (J-4265): healthy, take rate under 1%. D-0840: leave ink to him.
- **Open:** nothing owed. Lack-episode rate since 11-18 not re-read [U].
- **Stale:** top status says SHADOW and body says flag OFF [V, both wrong].
- **Hard problem:** he will go to the study but will not carry a book (D-0203 ruled that this is acceptable).
- **Gives evidence to:** motor_system / self-direction (see cross item 2).

## 9. cat_system_audit (docs/completed)

- **Meant to do:** fix four cat.py bugs and one name-counting bug.
- **Now:** all five fixes still in code [V by grep]: mtime reload (now ns + size), elapsed-hours bond decay, `r < 0.66` fallback, `GREETING_GAP`, word-boundary regex in commitment_trials.
- **Tests:** original simulations not rerun [U].
- **Open:** nothing. **Hard problem:** none. **Overlaps:** superseded in scope by cat_overhaul.

## 10. factory_candidates_from_history (docs/completed)

- **Meant to do:** mine Du's thoughts for subjects with no world factory.
- **Now:** lightning built (`_lightning_flash`, core/sensorium.py) and fired: 17 look-render rows, one storm on 12-01 [V]. `world_objects.reclaim()` exists [V].
- **Tests:** F-6614 (inferred): no D-0503 defeater; wind rate unjudged from one storm.
- **Open:** stars beyond the moon was a "minor gap" [U whether covered by core/sky.py]; population-to-sound-rate and tuple cross-reference "links" were never planned as jobs [U].
- **Overlaps:** factory_census, sound plans, item factories.

## 11. factory_census (docs/completed)

- **Meant to do:** list every product, script factory and destination, and the gaps.
- **Now:** a document. Data files exist in **docs/staged/**, not beside it: 212 + 98 + 44 rows (plus one extra line each) [V]. `factory_flow_plan.md` consumes it [V].
- **Tests:** none; agent-read, many fields inferred.
- **Open:** nothing owed by the doc. Its gap list (no commitment scan on replies; lost provenance; essay grades and pursuit close never fed back; symbolic reading, code hand write-only) was not re-checked [U]; some may be fixed by the 33 flow switches.
- **Gives evidence to:** commitment, provenance and write-only plans. `NASCENCE_ESSAY_SOURCE_LABELS=1` in the launcher addresses part of the unmarked-model-knowledge gap [V line exists].

## Unchecked

See the `unchecked` list returned to the orchestrator. In short: no test scripts run; dated history blocks and findings cited as [I] not re-derived; factory_census gap claims not re-checked; docs/plan_history files not read for cat_overhaul, living_world_upgrade or wood_upgrade.

## Gap check pass 1 (second checker, 2026-12-20)

Labels as above. Tests and replays were run in a throwaway `git archive HEAD` copy in the session scratchpad,
never in the shared tree. No model calls, no git changes. Where a test says "live files changed", that is Du
writing while the test ran.

### New things that matter
1. **A world line was inviting him to name the cat.** [V] `core/cat.py` appends "She has no name yet; that is still yours to give." to looks (40% chance while she is unnamed and the naming had been invited). `data/hands_trace.jsonl` has 144 such answers before the naming, the last at 19:52 on 11-26. He named her at 20:37. This sits badly with "world answers, never leads". That the line caused the naming is [I]; seed capture did not exist yet, so the prompt cannot be read back.
2. **The only two "given" keepsakes are figures of speech, not gifts.** [V] Both came from his own thoughts ("leaving a gift of thyme I must take gently", "a gift of salt and stone waiting for my hands to claim it"). `_GIVEN_RE` matches "a gift of X". The first is now a mantel object that look lines show back to him.
3. **Chop never fires because he has not willed it in words the hand takes.** [V] 38 rows (21 cycles) mention chop or axe since the tree fell; 0 meet the chop grammar, 0 are a woodwork DEED. Near misses: "it demands the axe and saw, not mere gathering hands", "fallen limbs lie waiting for my axe", "The damp green logs refuse my axe". The axe is carried; the bow-saw hangs in the lean-to.

### Item by item
1. item factories [V]: `report` run: 1 candidate (kelp, gone), 73 scans. The 30-look count is mostly real returns: driftwood_17 64 looks = 47 visits more than 10 min apart on 31 days; kelp 50 = 37 on 13 days. Given rows: see new thing 2 (live thoughts, not test writes).
2. living_world [V]: Current State (lines 210-287) read to the end. All 119 job ids in living_world and cat_overhaul history are `done`. The 181 KB history was searched, not read whole. Re-derived: F-2565 holds (1 thought at cap in 50,750 wide-code rows); F-2799 holds (move share 35% on 09-20..27, 1.5% on 09-29..10-06; now 6.6% on 12-13..20, about 46 moves/day, a rebound); F-5379 T1 re-run gives the same 49.5%; T2 re-run now has 37 tideline arrivals (gate 40) and still shows no uptake (p 0.85 and 0.77). F-2308's 67% night oystercatcher share is a modelled mix and was not re-derived.
3. living_world section 6, last 28 days [V]: 316 creature looks: 130 sighting, 52 glimpse, 116 miss, 15 absent. 34 species sighted (49 all time), top oystercatcher 28, honeybee 20. 12 graduations. 5 night sightings, all with dark adaptation 0.68 or more. Sounds from absent species: none by construction (`sound_gate` takes creature voices only from `sounds_active`). Possum: 7 bud strippings, traces present. Hedgehog: slug effects 14; saucer deed recorded once. Carcass: 2 gannet looks. Transport link works: `core/life.py` sends each arrival to `transport_manager.observe`, `life:` lines are in `data/transport_lines.json`. **"Sightings vs intended" and "rarities rare" cannot be judged: no target rates were ever set** (section 5 says "still to calibrate").
4. sounds [V]: frost_crack has 0 active ticks in 22,073 (11-23..12-20); the code gate is a clear, calm winter night, so zero is zero exposure. F-6963's own counts already included it. F-4492 and F-6957 numbers reproduce. Since 12-12: duck flyover heard once (8 active ticks), kelp flies 3. needle_crackle / runout_hiss: rails work (apparatus test 118/118 with `NASCENCE_HEARING_SAVE_S=0`; with the default it shows 4 fails, 3 of them because J-5158 now buffers the ledger 30 s, so the harness is stale). No listening session since 09-10, so they have never had a chance to sound.
5. wood [V]: see new thing 3. Path cost is +50% (garden to wood 70 s to 105 s, back 85 s to about 128 s), computed from code. The trunk line appears in the log only a few times; hands_trace has too few timed journeys to measure. That read stays with J-4934.
6. wood tests [V]: both scripts pass, including the wet-night chop refusal and "live wood_life.json unchanged".
7. cat_hole [V]: section 10 gap tests now exist (`_test_cat_hole_phase1_J-4877.py`, `_test_cat_hole_hooks_J-5663.py`), both pass. Arrival delay is unbuilt (`_gap_cross_ts` is written, never read). 3d readers left unchanged on purpose. Replay re-run on today's record: 5,799 would-have rows, all 20 shut-door hunting/gone exits still held indoors. No decision parks it: D-1164 chose only the replay; its revisit needs 20 live shadow rows or a door_shut deed. **The door has been shut often before** (08-24, 08-29, 09-11 for 13 days, 09-28 for 15 days, 10-13, 10-15, 11-04), so "the gap can never matter" is weaker than part 1 says.
8. cat_overhaul [V]: parts B, C, section 4, 5 and current state read; history searched. Section 4 and C3 still pose D-5/D-6 style questions that were later built. F-6200 reproduces (mean 24 h gauge 0.431 after the step-2 flip; 0.374 over the last 260 rows before). It is 0.498 for 12-13..20. Tom ledger: 14 fights in 46 stand-offs (30%), matching F-3198.
9. cat naming [V/I]: log around 11-26 20:37 shows no letter and no Travis turn. Before it: bond 1.0, companion tier already open unnamed (slow blink at bond 1.0), the referent ledger telling two cats apart, and the standing name line (new thing 1). The naming thought is logged under the topic "(the unnamed cat)". `capacity_to_commit.md` does **not** record R1 as done (line 87 still says "no genuine acceptance logged"); `commitment_trials.jsonl` shows it accepted and completed (143 name uses in 9.8 days).
10. cat litter / harm [V]: no litter or kitten code exists (J-2498 open; four hand lines drafted only). Gauge latest: 24 h 0.576, 7 d 0.519, transit 3.8%, doorstep 14.6%. Harm test in the copy: death, finding, burial and absence paths pass; one check ("lying-low line") failed once in four runs (a slow-blink line came out while she was ill; random pool). Tom test 125/126 (the one fail is the live-file check). Live: still only one injury and its healing.
11. world_shelf [V]: F-5102 reproduces exactly (14.3% before, 7.0% 10-30..11-18); 17.9% 11-21..12-12; 2 of 38 since 12-12. Coverage re-counted over 676 files: same picture, birds in many books but almost none heavy; tree fern 29 books, punga 6, takahe 4, harakeke 11. F-7088 confirmed: `search_by_subjects` reads only the Gutenberg CSV (`META`), never `data/books`. J-6129: flag is on (launcher line 428); its gate wants 3 retry rows and has 1, so it stays open for the read only. That one retry made junk plurals ("dampnesss", "qualitys").
12. books [V]: since 11-18 (14.2 live days): 120 lack episodes (10-min gaps), about 8.5 per day, **no take_book at all** (last one 11-05). F-5090 had about 15 per day. would_block rows: about 509 per live day, file 4.0 MB since 09-19, no rotation found. Slow growth, low concern.
13. cat_system_audit [V]: fair-day run repeated, 2000 trials each: unbonded cat reaches shore or wood 0 times; bonded reaches the wood. Ember word-boundary test: "remember" and "embers" rejected, "Ember" and "EMBER!" accepted.
14. factory candidates [V]: night stars are covered (`core/spatial.py` 3.45 heavens clause: moon, Southern Cross, Matariki; 7 log lines). Glass float holds: no such object or keepsake (F-0079). Design link 2 partly exists (geometry census stamps `cat_at`). Design link 1 (population sets sound rate) is not built; presence only gates who voices. I found no job for either.
15. factory census [V]: replies and commitments: now scanned, **shadow only** (`reply_stand_scan` on, 10 rows in `data/reply_stand_shadow.jsonl`, no stand formed). Voice provenance: still none in `nodes/voice_node.py`; Executive labels recalled fragments. Essay grades: **now fed back** (`teacher_grade` on; 4 marked pieces; labelled teacher lines are in `wandering_log` and `percepts_by_moment`). Pursuit close: judge **retired** 12-08 (D-1273); saturated pursuits go to the faded arm. Symbolic reading: still written (2,583 rows), no reader in core/nodes/hud. Code hand: `NASCENCE_CODE_HAND=live`, but no `data/Workshop` and no log file, so it has never run; still no reader.

### Still open
- Sighting targets per species were never set (not recorded anywhere).
- needle_crackle / runout_hiss need a live listening session.
- Measured garden-wood journey times with the fallen tree need more live time (J-4934).
- F-2308 night voice share, and a whole read of the living_world history, are still checkable.

## Gap check pass 2 (second checker, living_world_upgrade, 2026-12-20)

### F-2308's 67% night oystercatcher share: re-derived [V]
- The arithmetic holds. `core/soundscape.py` rates are unchanged: oystercatcher 12/h, gull 40/h, penguin takes the default 6/h. So 12 / (12 + 6) = 67%.
- `data/life_events.jsonl`, night shore `kind=gate` rows from 09-22 to 12-20 (230 rows): 195 hold exactly oystercatcher + penguin, and `oystercatcher_call` is in all 230. Gull cries appear only in 9 rows of the first window, none from 10-02 on.
- Counting every non-bed key at its rate gives oystercatcher 65% (10-02..10-31), 66% (November), 60% (December, only 6 rows). The small gap from 67% is footsteps and a rare yowl.
- It is still a model, not a measured mix. The measured 74/26 (23 events, 09-29/30) cannot be re-run: `data/sound_knowledge.json` now keeps only 11-19 onward, and those days hold just 0.8 night hours at the shore. Over the kept days the flat rates still fit: oystercatcher 415 heard vs 427 modelled at 12/h.
- **New, by season [I, from code]:** 67% is the summer figure. The korora season curve (`core/life_birds.py` KORORA_ASHORE) is 0.0 April to July and 0.1 in August, too low to count as present (floor 0.15). The gulls stay off at night. So from April to August the oystercatcher should be the only creature voice on the night shore: 100%, not 67%. No winter gate rows exist yet. The founder was shown 67% only.

### History file read whole [V]
`docs/plan_history/living_world_upgrade.md`, all 1,433 lines. It ends at 09-24. What it leaves "open", checked against the ledgers and data today:
- J-0592, J-0658, J-0845, J-0908, J-1154, J-1168, J-1192, J-1193, J-1208, J-1273, J-1281, J-1296 are all `done` (job queue plus `docs/archive/ledgers/`). D-0137, D-0174, D-0189 are ruled.
- The carrier box was collected 09-24 16:45 (`data/supply_log.jsonl`). Only the oil was credited; the matches had spoiled. No `sync_reconciled` or `emptied` row followed. So the delivery guard has been tried live for oil only, never for matches or other goods.
- **Still wrong in live data [V]:** 9 larder objects (6 match boxes, oil, paper, ink) still carry "used up by Du" stamped 09-05 18:57:17, the time of the test-script leak (F-1187, F-1587). Du did not do that at that moment. F-1587 spawned no fix job and I saw none.
- It has rendered live since the history was written: 12 `DISPATCH lamp` lines in `data/nascence.log`, the first 09-29 23:51. The history's 'never rendered live' (09-19) is out of date.
