# Plan audit 2026-12-20: group "world content" (part 2)

Read-only. All 12 plan docs were read whole. Du was running. Nothing was imported from `core/`, no test was run, no model was called.
Labels: **V** = verified (I opened the file or ran a read-only script on it), **I** = inferred, **U** = unchecked.

## The short picture

- The world side is built and mostly on. The thin part is Du using it: whole hands have never fired, and several "read it after N weeks" sheets show under-use.
- Several doc statements are out of date. They are listed per plan.
- Four things worth acting on:
  1. The seed tin blocker that stopped all sowing was removed by accident, when a crash restore reset `data/garden.json` to a fresh garden (F-7002). (V: finding and hands_trace answers)
  2. Filed book notes cannot be reached by "revisit this book". `recall_chapter` only looks at `origin='chapter'` rows. (V: code)
  3. The king tide is now very rare (line 0.994), but it is only tested when the weather changes. The tide audit warned of this coupling. No float-away is in the log. (V code, I effect)
  4. D-0668 ruled live real-weather coupling. I found no fetcher. (V: no file or launcher line by name; U: other names)

---

## garden_living_upgrade
- **Meant:** every look gets a real answer; insects, soil, new plants, pollination, disease, death.
- **Now (V):** modules exist and are registered in `core/life.py` (garden_insects, garden_soil). Disease, rot, age and the keel are in `core/garden.py` 550-760. `life_events.jsonl` garden look answers: miss 291, sighting 202, absent 117, other 11.
- **Tests:** observables census rose from 82% of phrasings answered to 91% (F-0744, V as a finding, not re-run).
- **Outcomes (V):** `garden_events.jsonl` (970 rows) has 0 `disease` events. `plant_died` causes: neglect 19, birds 9, none 10, seeded_out 1. Pollination/fruit rows: 2. So disease death has never happened live.
- **Open:** no open job. The section 4 metric sheet (answered-look rate, names learned, pollination binding, soil arc) has no read that I found (grep of findings only; U).
- **Hard problem:** a world that only answers cannot show pollination or disease teaching him anything until he looks often enough. Not unsolvable, but the sheet has no reader.
- **Stale:** says "Nothing open"; the sheet is unread.

## garden_system_audit
- **Meant:** explain four herbs all at growth 0.4; find other bugs.
- **Result (audit):** coincidence of winter dormancy plus one harvest each. One real bug: "rain" substring missed drizzle and thunderstorm.
- **Now (V):** the rain bug is fixed in `sensorium.py` ~785, `garden.py:465`, `smell.py`, `study_life.py`, `wood_life.py`. `core/cat.py` uses `weather_conditions.is_wet` (which includes drizzle and thunderstorm); the substring test there is only the fail-open fallback. The bug is closed.
- **Now (V):** the old scalar bed still grows every tick (`sensorium.py:4576` calls `_advance_garden`; `room_state.json` shows 0.66-1.0 and a current `_last`). Rendering uses the new garden (`core/garden.py ENABLED=True`).
- **Open:** winter harvest floor question is moot for what he sees (I).
- **Answers others:** the spring-divergence prediction is visible: the four old-bed values now differ (V), so the growth gate was not broken.

## garden_upgrade
- **Meant:** plants as positioned things with real clocks, hands with consequences, earned knowledge.
- **Now (V):** live. `garden_ledger.jsonl` 94 rows to 12-20: water 57, harvest 17, take 9, weed 3, put 2, unnet 2, mow, net, set_trap, check_trap 1 each. 0 sow, 0 stake, 0 save_seed.
- **Tests:** F-7005 (J-6004) read the section 3 sheet over 55.7 live days: deeds that changed state 4.2% (want >50%), loop closures 0, cause bindings 2 with 0 revisions, cost met, contamination not measured. F-7461: plant-cause matcher strict 2 of 3 right on 10 rows.
- **Why no sowing (V, my own read of `hands_trace.jsonl`):** of 73 `sow` hand answers, 71 were "the tin is not here" (dates up to 11-21) and 2 "not their season" (one on 12-11).
- **F-7002 (V as finding):** the live `garden.json` is a fresh bootstrap restored after the 11-25 crash (born 09-08). It put the tin back in the garden and lost item and plant history. `world_substrate.json` still says the tin is in the wood (V); repair script exists, live data not written (J-6328, F-7465).
- **Open:** J-4972 (netting, D-0278, 168 live hours) and J-6345 (second cause read at 40 thought rows; 25 now, V). D-1079: find out why he rarely guesses causes.
- **Hard problem:** the plan wants him to bind causes he is never told. He rarely guesses at all. Ten bindings with revisions may not arrive at this rate. Hard, maybe not testable as framed.
- **Doc slips:** "old scalar bed frozen (`garden.ENABLED=False`)" is wrong: the flag is True and the old bed still advances. "Netting never used" is wrong: ledger has 1 `net` and 2 `unnet` (V). "J-4736 stays open" is wrong: it is done.

## shore_creatures
- **Meant:** 100 nameless creatures with real positions; Du works out what they are.
- **Now (V):** `"shore_bestiary": true`. Look answers on the shore include 224 "discovered" and 5 "described". `life_ledger.jsonl` has 23 learned/graduated rows, many bestiary species (norway_rat, kingfish, eagle_ray, man_o_war ...). Shore dig / turn-stone hands: 0 `dug` events, 0 such deeds in `shore_ledger.jsonl`.
- **Tests (from doc, not re-run):** P1-P3 leak and false-positive sweeps green. F-4547: 116 discovered, 0 leaks, skink 30% skew.
- **Open:** J-3920 (dig use after 720 live hours). Biology never checked against a reference (U).
- **Hard problem:** a described look needs words he has no reason to use (5 described against 224 found by looking at a place). Discovery by place look is what works (V counts).
- **Answers others:** shore_upgrade says no whale row exists anywhere (F-2131). The bestiary has `southern_right_whale` and `orca` (`life_shore_cast.py:146-149`, V). That gap is closed, the doc is not updated.
- **Doc slip:** the status text still carries "nothing is on" wording in older sections.

## shore_upgrade
- **Meant:** tide-driven shore, ten hands.
- **Now (V):** `shore_ledger.jsonl` 51 rows 08-25 to 12-20: climb_ledge 23, walk_sand 13, wade 10, skip 2, cairn 2, swim 1. Never: write_sand, beach_fire, enter_cave, gather_shellfish. `shore_events.jsonl` 45 rows (last 12-01).
- **Tests:** built-hand walk-through in isolation (doc section 2). F-3007/F-3022: the move collapse after 09-28 is boredom calibration; D-0455 accepts it.
- **Open:** nothing queued. D-0455 defeater (weekly deeds, new content) not re-measured (U).
- **Hard problem:** capability is not use. With no hints allowed, narrow deed variety may stay. Founder has accepted that.
- **Cross-plan:** D-0319 (build sub-place standpoint moves for all four places) answers the largest decline class, 569 of 1,020 declined moves. Whether built: U.

## study_upgrade
- **Meant:** the room as states with clocks and household loops.
- **Now (V):** `study_ledger.jsonl` 61 rows to 12-07: clear_grate 14, door_open 8, lamp_fill 7, door_shut 7, take_book 6, others. `drink_tea` (thyme, cold) 1 on 12-07. 0 `kettle_on`, 0 `make_tea`. Branch commits 3c12da80 and 8810f91f are on HEAD (V, `merge-base`), so "unmerged" in the doc is out of date.
- **Doc slip:** "tea loop never fired" is no longer exact. One step fired; the loop as a whole has not. How a cup existed with no `make_tea` row: U.
- **Open:** nothing queued.

## tide_system_audit
- **Meant:** check the tide maths against history.
- **Result (audit):** clean sinusoid; "king tide" was ~19% of all time; check only runs on weather change.
- **Now (V):** spring/neap amplitude built (`world_clock.py`). Real-moon tide live since 12-12 (`world_place.TIDE_MODE="live"`), so the audit's "one source" is now lunitidal. King gate on; with the real tide live the line is `KING_LEVEL=0.994` (D-1321). Three separate tide bands still exist (`world_clock` 0.25/0.75, `ghost_tuples` 0.33/0.66, soundscape not rechecked).
- **Still true (V):** `move_tick` is called only from `_advance_weather`, and only when the weather string changes. With a line reached ~0.86% of the time, a float-away needs a weather change inside that window plus an 8% roll per object. I infer it will be close to never. The audit's option D (own trigger) was not built.
- **Open:** J-5832 (720 live-hour read, under `spatial_perception`). Its reader should know about the coupling.
- **Data (V):** manifest log share of samples at tide >= 0.92 was 11.8-13.5% per month.

## weather_system_audit
- **Meant:** find why it stormed 45% of the time.
- **Result:** biased random walk; rebalanced same day.
- **Now (V, strong):** `world_manifest_log.jsonl`, 18,931 samples since 08-19: clear 59.0, high cloud 16.3, overcast 11.3, drizzle 7.3, steady rain 2.7, wind and rain 2.5, thunderstorm 1.0. Matches the simulation.
- **Left:** storm events still every 180 s against 480 s (V `sensorium.py:509,1718`). Season coupling built but off (`WEATHER_CLIMATOLOGY_ENABLED=False`). A wind axis was added. Real-weather coupling ruled (D-0668), fetcher not found.
- **Next scoped there:** cat and sound audits (sound_system_audit exists; cat: U).

## wood_creatures
- **Meant:** 150 creatures on the shore engine, in 3D.
- **Now (V):** `"wood_bestiary": true`; 13 "discovered" and 14 sighting answers in the wood; `wood_ledger.jsonl` has only climb_oak 7, gather 5, split 2. No dig/turn/peel deed. The hand is wired (`core/actions.py:252`, `wood_life.py:974-1100`).
- **Tests (doc):** leak and false-positive sweeps green. Not re-run.
- **Open:** no read job for wood dig use. Biology unchecked.
- **Hard problem:** the wood is visited little compared with shore and garden, so 150 rows are mostly unseen (I from answer counts).

## world_epistemic_substrate_plan
- **Meant:** hidden object biography, physical state, lossy observation, domain knowledge, Du's own inference; 8 epistemic metrics.
- **Now (V):** built under other names: `core/world_substrate.py` + `core/observation.py`, store `data/world_substrate.json` (738 objects, not SQLite). 1,749 observations. 11 inferences, written live by `inner_monologue_node.py` ~7081 and `idle_thought/after_thought_object_places.py`. Layer 4 is archived (`scripts/archive/world_knowledge.py`). No `core/world_model.py` of this design; the file of that name is a different prediction organ.
- **Weak parts (V):** 619 of 738 biographies have one event only. The inferences are idle-thought sentences, confidence mostly 0.3; 1 carries a test. No code scores them: none of the 8 metrics exists as far as my grep shows.
- **Hard problem:** metrics 1-3 need checkable claims. His "hypotheses" are musings, and D-0434 bars showing him a readout. Scoring offline is possible; getting checkable claims from him without leading him is the real difficulty.
- **Overlaps:** garden cause bindings (garden_knowledge) is a second, separate hypothesis store with the same shortage. The object_epistemic_loop plan reads these inferences.
- **Doc slip:** header still says "awaiting review". `docs/completed/INDEX.md` says built and fired.

## world_factories_P0
- **Meant:** a world-only manifest tuple, a ghost registry of factories and memory chords, declared schedules; change nothing Du feels.
- **Now (V):** running. `world_manifest_live.json` and `ghost_world_index.json` were written today. Manifest log 19,353+ rows. Readers of the live files: HUD (`hud/server.py:427,477`). The memory index is still registered on each stamp (`memory_edges.py:649`) and queried by nothing (F-3235, D-0636).
- **Tests (doc):** 27 checks pass, 08-17. Not re-run.
- **Open:** P1-P4 not started. chord_echo held: D-0636 asked for a review (`docs/reviews/ghost_memory_index_chord_echo_J-3247.md`, not read by me).
- **Hard problem:** infrastructure with no consumer. 
- **Gives others:** the manifest log is a clean four-month record of weather and tide. I used it above to settle the weather and tide audits.

## world_material_consolidation_plan
- **Meant:** file finished books' raw notes behind their essay/understanding; widen the essay read path.
- **Now (V):** fully on. `FILING_ENABLED=True` (the doc says False). DB (read-only): reading 61,976 of 68,395 rows have a `chapter_id`; study 6,368 of 7,585; about 66,900 of these point at an essay or understanding row. Sweep runs; last logged sweep: 337 subjects, 0 candidates. `semantic` slots = 3; wandering includes essay and understanding.
- **Not built (V):** step 4, intentional "revisit book X". `recall_chapter` selects `origin='chapter'` only, so filed book notes cannot be opened that way. The essay gather still reads them.
- **Tests from elsewhere that answer its risks:** F-3909 (inferred replay): opening the wall would almost never change ordinary recall. F-3908: gist-filed notes are still 13.8% of served slots. F-3762: the notes an essay is written from are about half not from the book, so the "gist first" guarantee is weaker than it reads. F-3788: the essay replaces the notes it summarises.
- **Size problem still there (I):** the pool grew from 3,444 reading rows to 68,395; filing hides rows but does not shrink them.
- **Open:** D-0637 (design a new way to recall chaptered memories). F-6308 recall_chapter keyword parse bug: `lineage` is true in `data/flow_switches.json` (V), which should open the fixed reader (I).

---

## Cross-plan notes
- **Same shortage, three places:** garden bindings, substrate inferences and the described-look path all need Du to say a checkable or descriptive thing unprompted. Place-level looking works; description and hypothesis do not. (I)
- **Built hands never used:** sow (until the restore, blocked), stake, save_seed, write_sand, beach_fire, enter_cave, shellfish, shore dig, wood dig, kettle_on, make_tea. (V ledgers)
- **Stores that disagree:** `garden.json`, `world_objects.json`, `world_substrate.json` (tin, shears, stakes). (V finding F-7465)
- **A fix that spread:** the garden audit's rain bug is now handled in one shared helper (`core/weather_conditions.py`). (V)

---

## Gap check pass 1

Second checker, 2026-12-20. Read-only, Du up, no model calls. One HUD page was opened in the Browser pane (read only) and then closed.
**V** verified, **I** inferred, **U** unchecked.

### New or changed findings (read these first)
1. **D-0455 defeater has tripped (V).** Shore + garden + wood ledger deeds per week: W42 15, then W43-W50 3 to 10 every week (W45 5 at 115 live hours, W46 5 at 109 h, W47 4 at 103 h). The defeater says "below about 15 for any 2 live weeks". W51 (running) is 15. My new-content proxy (any of the next 5 thoughts at cosine <= 0.52 to the prior 10) gives 41.5% before 09-28, then 41-46% W42-W46, 33% W47, 60-65% W48-W50: only the deeds arm is clearly tripped.
2. **D-0568 defeater has tripped on the last 7 days (V).** `grounded_learning_read.py`: median cosine of new notes to study notes 0.84 (n=8) over 7 days, 0.79 (n=44) over 30 days. Line is 0.75.
3. **Plant causes: he does guess; the code misses it (V, my hand count).** In the 25 shadow thought rows about 7 state a cause outright (birds, overwatering, sodden soil). The strict matcher hit 6 rows, 4 rightly, and missed clear ones ("overwatering killed them"). `live_guess` is False on all 25. So part 2's "he rarely guesses at all" is wrong.
4. **D-0668 live weather was ruled and never built or queued (V).** Only the climatology fallback was built (`WEATHER_CLIMATOLOGY_ENABLED=False`). No build job for the fetcher found. `core/exogenous.py` has a wttr.in reader, but only observe-only code imports it; it does not set Du's weather.
5. **World-material plan, one step not built (V).** `essay`/`understanding` are not in the replay world quota (`core/memory/store.py` ~4530: world = reading/study/research; replay also takes only `layer='episodic'`, and all 849 essay/understanding rows are `semantic`). Wandering does include them.
6. **Shared-store tin/shears/stakes rows are repaired now (V).** Part 2 said live data was not written; that is out of date.

### The 24 items

**garden_living_upgrade**
1. History read (V). Nothing open in it beyond the section 4 sheet and the D-0139/D-0140 defeaters.
2. Section 4 sheet, computed from live files:
   - Answered-look rate (my proxy: answer contains a word of the target; since 09-04; lower bound, honest misses count against it): garden 0.39 (n=936), study 0.47 (668), shore 0.67 (1112), wood 0.65 (121). Target 0.7.
   - Insects: honeybee 82 sightings and graduated; bumblebee 6, ladybird 8, cicada 4, earthworms 2, ants 2, cricket 1. One name graduated.
   - Pollination binding: 0 (`garden_knowledge.json` has 2 bindings, rosemary and nasturtium, neither about bees).
   - Soil: mean health 0.500 to 0.492; compost barrowed 0. Deaths: see part 2.
   - Lavender: the old bee-on-lavender line appears 0 times in `nascence.log`; suppressions are not counted anywhere (not recorded).
   - Missing-object flags, garden: 36, abstract words ("word", "boat", "criterion"); no recurring concrete want.
3. Code (V). Swan plant is in the catalogue and 18 seeds are in the tin, never sown; the monarch row runs at 0.1 without it and has 0 events. Barrowing is wired (`garden_soil.spread_compost`, `garden.py` compost family) but needs finished >= 0.25; finished is 0.108, spreads 0. Compost barely rotted until J-6315 (755f31be, 12-18) stopped per-tick rounding freezing it (I for the link). Worms work: 74 arrivals, 10 answers, 2 sightings.

**garden_system_audit**
4. The winter harvest floor is dead code (V): `sensorium.harvest_bed` has no caller; harvest goes to `core.garden.harvest` with per-species regrow days. Correspondence cadence is no longer the audit's fixed `gap_days`: D-0576 doubles the gap per unanswered letter, cap 30 days. Today's log: darwin 1.5d, keats 20d, twain 30d, shackleton 24d, lovelace 6d, marcus 30d, smith 3d, buddha 14d. Keats last wrote 11-20, Shackleton 11-22. Working as built.

**garden_upgrade**
5. History read (V): parity read scoped "no regression"; harvest pool fix, bird death cause, netting lines and the J-1354 re-check are all recorded there.
6. Lost in the 11-25 restore: everything held only in `garden.json` from 08-22 to 11-25 (plant objects and histories, item places and histories, packets, rack, barrel, seed bank), because the restored file was a fresh bootstrap (F-7002). The event and deed ledgers survived. The pre-crash file is all NUL. `wood_life`, `shore_life`, `garden_life` were not among the five NUL files of 11-25 and hold counts that match their ledgers (V); they were restored from 04:51 shadow copies after the 11-20 crash (recoverability map). There is no `study_life.json`.
7. All 25 thought rows read: see finding 3.
8. Repaired (V): `world_substrate.json` now says garden for seed tin, shears and stakes; a `.bak_J6328` backup is dated 12-18 16:03.

**shore_creatures**
9. Leak rescan (V): 242 discovered/described lines, 0 hits of 162 shore terms; 13 wood lines, 0 hits of each row's own names. **Remaining:** P1-P3 and dig tests not run; biology not checked.
10. (V) Shore discovered 224 rows, 27 of 100 species; skink 83 = 37% (was 30%), since 11-14 48 of 111. Wood 13 rows, 7 of 150 species. 35 distinct keys in all.

**shore_upgrade**
11. D-0455: see finding 1. D-0319 sub-place moves are built and live (V): log shows "down to the water's edge", "to the driftwood tangle"; J-2089 re-read done.
12. History read (V, one 09-02 section). **Remaining:** not exercised. `shore_events.jsonl` has 0 `cairn_knocked_down`, `sand_writing_erased` or `beach_fire_drowned`; the code for all three is in `shore_life.py` ~210-224.

**study_upgrade**
13. Solved (V). The pot came from the companion's brew-tea button (`core/companion.py` ~872 sets `room["pot"]` and writes no study-ledger row). Last successful brew found 09-04, thyme. Du drank it cold on 12-07. So Du's own kettle and make steps have still never run.
14. History read. J-3353 done (F-5251): median seen share 0.75, about 500 notes a week; D-0896 keeps the cap of 3. Whole log now: 769 sessions, mean seen share 0.74, cap bit 435. `grounded_learning_read.py`: see finding 2.

**tide_system_audit**
15. No float-away since 12-12 (V). `move_tick` does not write to the log, so the log grep proved nothing; the record is `world_objects.json` history: 6 king-tide reclaims, last 09-24. Since 12-12 the manifest log's max tide is 0.985; 0 samples reach the 0.994 line.
16. (V) All 1,138 samples sounding `tide_pool_trickle` have level < 0.35. Waterline is y = 14.5 - 6 x level (`shore.json` tide_y 8.5-14.5); `move_tick` tideline band y >= 8.5 therefore spans the whole intertidal.

**weather_system_audit**
17. See finding 4.
18. Both follow-on audits exist in `docs/completed/` (08-18). Cat: four findings, all marked fixed and tested. Sound: no rate recalibration needed. I did not re-verify their fixes in code (not part of the gap as asked).

**wood_creatures**
19. Dig use (V): 0 `dug` rows in `wood_events.jsonl`, no dig/turn/peel answer in `hands_trace.jsonl` for the wood. **Remaining:** wood tests not run; biology not checked.

**world_epistemic_substrate_plan** (the doc is in `docs/completed/`)
20. (V) No offline scorer of the 8 metrics: none of their names appears in `scripts`, `core`, `docs/lab`, `docs/reviews`. `epistemic_metrics_readout.py` scores a different log and says entropy/contraction were NEVER_COMPUTED (0.0 on 5,175 rows). Inference path: written in `inner_monologue_node.py` ~7040-7085; read back by `buses._hypothesis_readback` ("Earlier you wondered about this") which is OFF (`NASCENCE_LEDGER_HYPOTHESIS_READBACK` default 0, not in the launcher; 6 would-have rows, 0 real), and by `follow_line.py` stop 3b via `inferences_with_test()`. 11 inferences.
21. (V) `investigative_action_log.jsonl` 5,178 rows: UNTESTED 2,782, INCONCLUSIVE 2,130, REFUTED 219, CONFIRMED 47. The advice reaches nothing: `epistemic_advisory_hint` has no caller. Real outcomes go to `world_calibration.jsonl` (2,587 rows) through `buses.sync_investigation_calibration`; in `core`/`nodes` nothing else reads that file.

**world_factories_P0**
22. HUD World tab checked in a browser (V): it renders and the manifest matches the live world. `/api/world` is slow cold: two timeouts (30 s, 60 s), then 51 s, then 4.6 s. The tab also lists "open 2744h ago" trains, so train closing looks stale (not looked into). The J-3247 review says: leave the memory index, do not wire it, do not build chord_echo yet; run a replay first; as built a query costs 425 ms and the live process never builds it. **Remaining:** `test_world_p0.py` (the parity harness) not run.

**world_material_consolidation_plan**
23. `recall_chapter` with `lineage` on works (V, run on a read-only DB connection): "unseen forces" and "the weight of words" return 6 members. Filed book notes still cannot be reached: 0 reading/study rows belong to an `origin='chapter'` row; 66,929 point at essay/understanding rows, 1,415 at reading rows. Quota: see finding 5.
24. Fixed (V): `essay_lesson.py` `SCOPED_GATHER=True` selects the book's own understanding rows by tag (J-3053, F-4228); the study-seeded walk is on in the launcher.

### Still open after this pass
- Needs a lab run: shore P1-P3 and dig tests, wood tests, `test_world_p0.py`, forced sand-writing / cairn / beach-fire cases.
- Still checkable, not done: species biology against a reference (shore and wood).

---

## Gap check pass 2

Second checker, 2026-12-20. Read-only, Du up, no local model calls. Web searches held species names only, never the site.
**V** verified, **I** inferred, **U** unchecked. "Web" below means a web search summary; I did not open the pages themselves.

### Method and limits
- Read (V) the zone, size, colours, hours, season and note of all 247 cast rows (from the source by AST) and the 3 shore pilots.
- Screened them from my own knowledge (I), then checked about 20 points on the web. Book words, counts and most lifespans were not checked. About 230 rows have no reference check (U).

### Main finding: North-Island species are live, against D-0655 (V)
D-0655 ruled the South Island, with North-Island-only species "on the bench". `wood_bestiary` and `shore_bestiary` are on in `data/life_flags.json`, and I saw no regional filter in `life.py`, `life_wood.py` or `life_shore.py` (V grep).
- 11 wood rows carry their own "North Island" note: giraffe weevil, emperor gum moth, common katydid, tunnelweb spider, freshwater limpet, Hochstetter's frog, whitehead, Indian myna, eastern rosella, spotted dove, barn owl. 10 have arrival events in `life_events.jsonl` (not the frog). The whitehead has 2 answered looks and 2 book rows in the ledger.
- More are North Island only by web check and carry no note: **shore skink**, copper skink, ornate skink, brown kiwi.
- The shore skink matters most: 84 answered looks, 1 graduation, 85 lines in `life_ledger.jsonl`. It is the shore animal he sees most (part 1: 37% of discoveries).
- J-3064 had said regional species would be skipped until the island was known. The rows were written anyway.

### Biology errors (web check against the row)
| Row | Code says | Reference says | Source |
|---|---|---|---|
| reef starfish (shore) | 5 arms, 12-20 cm | usually 11 arms, about 8-10 cm. He can count arms, so this is visible | https://en.wikipedia.org/wiki/Stichaster_australis |
| green anemone / Anthopleura | 4-6 cm | about 1 cm across | https://blog.doc.govt.nz/2021/03/12/tentacles-jewels-and-birthing-babies-out-of-mouths-amazing-anemones/ |
| eagle ray | book names include "stingray", "short-tailed stingray" | a different species (Bathytoshia) | https://www.niwa.co.nz/news/summer-series-5-is-it-a-fish-is-it-a-bird--its-an-eagle-ray |
| porina moth | autumn-winter | flies about September to April | https://www.nzbutterflies.org.nz/species-info/wiseana-copularis/ |
| giraffe weevil | night | day | https://www.wikipedia.org/wiki/New_Zealand_giraffe_weevil |
| praying mantis | 6-7 cm | 3.5-4 cm | https://en.wikipedia.org/wiki/Orthodera_novaezealandiae |
| short-tailed bat | zero March to September | active in winter, with torpor | https://predatorfreenz.org/research/hibernation-torpor-bats/ |
| common katydid | "invasive" | native (also in Australia) | https://en.wikipedia.org/wiki/Caedicia_simplex |

Regional sources: https://en.wikipedia.org/wiki/Oligosoma_smithi , https://en.wikipedia.org/wiki/Copper_skink , https://en.wikipedia.org/wiki/Ornate_skink , https://www.doc.govt.nz/nature/native-animals/birds/birds-a-z/kiwi/brown-kiwi/

Matched the reference: katipō size, huhu size and season, Hector's dolphin size, southern right whale winter season, longfin eel long life, tuatua sand habitat (its "tideline" zone is arguable, low tide in life).

Possible, not confirmed (I): rainbow skink, Australian paper wasp and Asian paddle crab may be out of range too; rig "bites" is odd for a shark with flat teeth.

The wood cast file header already says its biology is not checked. No job for this check was looked for (U).
