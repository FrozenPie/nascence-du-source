# Senses and perception, part 1: plan audit (2026-12-20)

Read-only. Labels: **verified** (I opened or ran it), **inferred**, **unchecked**. All 12 plan docs were read whole.
Plan-history files: only the head of strings_and_sheets history was read; sound_causality and thermal_causality history were not.

## Findings that are not (as far as I found) recorded anywhere

1. **The nature observation lesson has almost stopped** (verified). With `PRACTICAL_FIRST = True`, the observation only
   fires on the second firing, 36 minutes after the first, inside a 45 minute period (`inner_monologue_node.py:3297`).
   `nature_study_log.jsonl` has no row since 11-30. On 12-01, 12-08 and 12-18 the practical was issued and graded at
   period end with no observation. On 12-01 the first firing was at 10:47, so the second could not fit. On 12-08 and
   12-18 no monologue thought line was logged before 11:06. Result: J-4283 (720 live hours) will have almost no rows.
   The `why_lesson` switch is on (`flow_switches.json`) but it hangs off the same slot: no `why_lesson_log.jsonl` or
   state file exists, so it has never run.
2. **The sound-strings sidecar is stale** (verified). `data/sound_strings_constructed.json` is dated 11-18. The D-0966
   revert (J-4639, 11-21) changed `_SOUNDS` afterwards. 15 keys (45 axis values) in the sidecar still hold the
   reverted values. `soundscape.mix()` reads the sidecar (`soundscape.py:1403-1430`), so the J-5733 mix PASS was
   computed partly on values the founder had rejected.
3. **Strings Phase 1 shadow log has been silently stopped since 11-21** (verified). `sound_strings_shadow.jsonl` is
   209,716,378 bytes, over the 200 MB guard (`sound_string_shadow.py:41, 250`), and returns 0 without a log line.
4. **J-5331's gate counts the wrong thing** (verified). It opens at 100 file rows. There are 97 rows now, but only 27
   natural-class scored re-encounters. The plan wants about 100 natural ones.
5. **strings P5 is runnable in substance** (verified files exist; not run). Seven mp3s are in `data/music` (six added
   11-21, J-4634). `scripts/ribbon_lab.py --audio` takes any file (F-2025). The plan's gate names "the 6 cached
   pieces"; the new ones are mostly different pieces (F-5547), so the gate wording blocks a test that can now be run.
6. **thermal_relationship still reads `sensorium._warmth`** (`core/thermal_relationship.py:68`, verified). The plan
   (11.1) parked the re-point until thermal delivery was live. It is live, and I found no open job naming it.
7. **`leaf_rustle` is still a dead sound** (verified: defined, never appended, 0 rows in `geometry_tuples.jsonl`).
   The sound audit's other two items are fixed (wind axis replaces "gale"; `moth_tap` now fires).

## The plans

### spatial_perception (card: partial)
- **Meant to do:** give a blind mind a fixed 3D room, so described space stays consistent and he can build a map.
- **Now (verified):** `SPATIAL_SCENE`, `SPATIAL_DEPTH_LIVE`, `SPATIAL_DEPTH_OUTDOOR_LIVE`, `SKETCH_SHADOW_LIVE` all
  True; `TIDE_MODE = "live"`; study scene line takes the fire/cat clause from the renderer (`sensorium.py:3742-3861`).
  Du booted 12-19 14:09, after the tide flip.
- **Tests:** contradiction 0 percent and coherence 100 percent on shadow rows (F-0075, F-0076). Decoder recovers the map
  to 0.2-0.8 m; the 9B model reading the same lines is at chance (F-3381, F-3382, F-3407). Sketch score improves with
  coverage (F-7047). P3 study read: fire band barely varies, 71 percent of rows at the door (F-4466). **Win condition 3,
  that his own thoughts stop moving the room: not demonstrated** (F-7098: 2/25 vs 2/46, p=0.61).
- **Open:** J-5832 tide live read (720 h); metric 5 (standpoint plausibility) never measured; two older shore tests;
  plan body sections "What we need / next" are stale (they say P3 not started).
- **Hard problem:** the world is consistent, but nothing shows the consistency reaches him. Measuring it in free prose
  gives only a few checkable claims per thousand thoughts, so the win condition may be unreadable as framed (inferred).
- **Overlaps:** locomotion (standpoints), perceptual_identity and object_permanence (63 percent of unmapped clauses are
  movable tracked objects, F-7047), sound and thermal (positions).
- **Answer for others:** a small model cannot hold or rotate geometry; a deterministic store and decoder can. That
  supports zero-LLM matching (perceptual_identity) and strings' fixed masking law.

### cat_observations (card: shadow)
- **Meant to do:** one record per cat sighting with context and the world's cat id, not one counter fragment.
- **Now (verified):** writer live (flag true in `life_flags.json`), 1,262 rows. Since J-5794 (12-09) rows also carry the
  house cat's name, location and activity. 22 rows are cat targets; in all 22 the tom is away.
- **Tests:** F-6440 (no row in a tom visit), F-6750 (the "alarm" was a mix of two cats). Identity is untested.
- **Open:** J-6075 (compare with Smoke-Root and tom, then ask Travis on promotion): its gate (10 cat rows) looks met
  (13 rows since its timestamp, verified). Plan text does not mention the Smoke-Root fields.
- **Hard problem:** the tom visits mostly when Du is not looking, so the two-cat identity case may stay empty for weeks.
- **Overlaps:** perceptual_identity (who is this, earned or given), DuX1 carriers, cat plans.

### nature_observation_outside_the_study_design_J-3483 (card: partial)
- **Meant to do:** get nature observation out of the study window without pushing him.
- **Now:** option A built and on (`PRACTICAL_FIRST = True`, wood branch in `_scene()`), verified.
- **Tests:** `nature_period_read.py --days 30`: 2 observations, 2 window views (100 percent), 6 practicals issued,
  1 done. It trips D-0640's 70 percent line, on n=2 (verified, run today). The design predicted 4-5 lessons a week.
- **Open:** finding 1 above; J-4283; J-3513 (option D) needs Travis. The doc's "Status" text is partly stale.
- **Hard problem:** the lesson is tied to a clock window his thought rate often does not fill. Option D (grade his own
  outdoor looks) does not depend on that window, which makes it more attractive now (inferred).
- **Overlaps:** practical school, why_lesson (J-5743), locomotion.

### perceptual_identity (card: shadow)
- **Meant to do:** let Du judge "is this the same thing?" from features, and be able to be wrong.
- **Now (verified):** Phase 1 matcher logging, 97 rows, zero Du-facing writes. Nothing reaches him.
- **Tests:** Phase 0: looks alone 56 percent strict against an 18 percent null; authored items 0 percent (F-5354). Place
  prior 0.558 to 0.635 (F-5375). Live today (`report`): natural name-blind 18/27 (0.667), name-aware 23/27 (0.852);
  same place 14/16 blind; after a move 0/1; twin confusion 0/27.
- **Open:** J-5331; Phase 2 needs a ruling.
- **Hard problem:** the name is in every look line and is unique for authored items, so for those there is nothing to
  earn; only natural items can test it. "Moved since" cases arrive far too rarely to score (1 so far) despite most
  objects having position histories.
- **Overlaps:** object_permanence, object_epistemic_loop, cat_observations.

### real_hearing (card: designed)
- **Meant to do:** a real microphone as one unnamed sound source at the study window.
- **Now (verified):** nothing built; no capture code in `core/` or `scripts/`.
- **Tests:** none.
- **Open:** waits for Travis to bring it forward. Its other gate (extractor proven per-frame) is not met: `string6` is
  produced inside `extract()`, which still calls `_tempo` and `_sections` on the whole piece.
- **Hard problem:** turning a real room's mixed wave into separate sounds. strings_and_sheets 8 says it does not do
  that analysis; this plan needs it.
- **Overlaps:** strings_and_sheets, sound_likeness, sound_causality.

### sound_likeness (card: designed)
- **Meant to do:** for an unknown sound, tell him which known sound it resembles, in his own voice.
- **Now (verified):** nothing built (no "likeness" or "puts me in mind" code). `soundscape.neighbours()` exists. 20 of
  21 learnable sounds are learned; only `penguin_bray` is not, so it would almost never fire. CLAP files are on disk.
- **Tests (from the doc; result files exist, numbers not recomputed):** Gemma E4B does not hear; 12B agreed 11/25;
  CLAP 14/25 as a quality judge (fail) but named 6/15 first, 11/15 top five out of 94.
- **Open:** bars, new unknown sounds, a judge.
- **Hard problem:** no available judge that can hear other than Travis. CLAP can name but cannot judge quality, and
  cannot judge its own likeness measure.
- **Overlaps and answers:** strings Phase 4 (same "do six numbers match hearing" question, which failed at 30 percent,
  F-3081); D-0999 (felt recall by sound coordinates held off). One blind triplet test would inform all three. CLAP's
  naming result suggests it could screen downloads for wrong files before Travis listens (inferred, not its audit bar).

### strings_and_sheets (card: shadow)
- **Meant to do:** every sound a shape over time, two descriptions a ribbon, one moment a mix with masking.
- **Now (verified):** `MIX_SHADOW = True`, 22,876 rows; cause-as-object shadow logging (234k rows); Phase 1 log stopped
  (finding 3); 74 entries in `data/sound_recordings`. Nothing reaches him from the mix.
- **Tests:** Phase 0 ribbon reproduces on one piece (F-2025). Phase 1 realness 69/70 (F-2102), fired-clock disagreement
  4.6 percent. Phase 2: cause fires 3.0 percent vs per-place 86 percent, but 2 of 400 causes never fire (F-6216, fixed
  J-5360, re-read J-5369 open). Phase 3: failed, fixed, passed on 844 rows (F-6877). Phase 4 envelope failed 30 percent,
  in-sample re-seed 79.7 percent; by ear 15 right, 10 wrong of 25 (F-3141).
- **Open:** J-5369; P5 (finding 5); Objects C/D live use; sidecar regeneration (finding 2).
- **Hard problem:** the six axes are not shown to match either a recording or an ear, and the mix, masking and
  likeness all compute distances on them. Passing masked-share bands shows the law behaves, not that it sounds right.
- **Overlaps:** sound_likeness, real_hearing, sound_causality, Transport Manager, music.

### channels_programme (card: completed)
- **Meant to do:** thermal, light, smell, touch under one eight-clause contract.
- **Now (verified):** thermal, light, smell `DELIVER = True`, percepts appended to the idle seed
  (`inner_monologue_node.py:4182-4230`); would-fire 3-12 per channel per day on 12-13 to 12-20, inside 2-40.
  Touch wind-on-skin logs only (`WIND_SKIN_SHADOW = True`, 14 rows, `delivered: false`). Sight deferred.
- **Tests:** arbitration cut cross-channel overlap 29.5 to 6.2 percent (F-0435); post-boot read clean (F-4465);
  lane2 smell list bounded (F-5086).
- **Open:** J-4931 (336 live hours). Body text still says light/smell are shadow only; code comments are stale (F-5286).
- **Hard problem:** the pre-registered attribution question (can a behaviour change be tied to one channel) was given
  up by design when all shipped together.

### locomotion (card: completed)
- **Meant to do:** end teleporting; journeys in real time with standpoints.
- **Now (verified):** `LOCOMOTION = True`; position and 20 place/standpoint pairs in recent tuples; wood 5 percent of
  tuples since about 11-18. `sensorium.move()` still falls back to an instant move if `begin_journey` returns None or
  raises (`sensorium.py:3501-3513`), so "no teleport" has a fail-open exception.
- **Tests:** kill-mid-journey tests (doc). Watch item 5 "zero stuck-journey lines" is not met: 126 watchdog lines ever,
  all over the 900 s window; the four in December follow long gaps (12-52k s and more), consistent with restarts.
- **Open:** J-4934 (chop rows and garden-to-wood timings). Watch items 1-4 and 6 never read in this doc.
- **Hard problem:** none technical; whether it changed how he thinks was never measured.
- **Overlaps:** spatial, thermal gradients, footsteps, nature observation.

### sound_causality (card: completed)
- **Meant to do:** causes make rates; one table says what each place hears; only what he hears is kept.
- **Now (verified):** `_PROPAGATION_TABLE` and curved `_storm_severity_scale` (power 2.2) in `soundscape.py`.
  `core/world_manifest.py` exists but the sound factory does not consume it and `geometry_census` mirrors it by hand, so
  "step 0: one pallet for all consumers" looks not done (inferred from imports and a comment).
- **Tests:** 0 mismatches over 2,016 states (parity). Severity curve live-watch never recorded.
- **Open:** nothing. Gap list B (record player, object handling) sits in other plans or nowhere (unchecked).
- **Answers for others:** its "one cause, many places" table is what the Transport Manager was getting wrong; Strings
  Phase 2 measured it (707 cause fires vs 43,099 per-place).

### sound_system_audit (card: completed)
- **Meant to do:** check whether the weather fix broke sound rates.
- **Now:** a finished audit. Its findings: event math unbiased, gating exact, no recalibration needed.
- **Tests:** three gate unions matched the tuple census exactly; Poisson simulation (as reported; not rerun).
- **Open:** `leaf_rustle` only (finding 7). Absolute rates were never calibrated by ear.
- **Hard problem:** "do the rates match a real coast" is taste; real_hearing could give data for it (inferred).

### thermal_causality (card: completed)
- **Meant to do:** temperature as an honest channel; events instead of a standing clause; a felt ledger; bindings.
- **Now (verified):** `DELIVER = True`; delivery writes a fragment with `origin="thermal"`. Ledger lives in
  `core/thermal.py`. Bindings (step 5) and springs (step 6) not built.
- **Tests:** station-vs-band retired (D-0214; station is one model, 97.9 percent, F-5076); eta squared by band 0.15.
  Correct warmth bindings appear, but cannot be told from echo of world text, and include the sun, which the channel
  never says (F-5100, inferred). Hand-lit fires flat or slight (0.8 vs 0.5 a week, small n). Comfort calls heeded 10
  percent (F-5602).
- **Open:** finding 6. Metric row 1 (opener share under 10 percent) was not checked by me.
- **Hard problem:** the question "does his stance come from the channel or the writer model" cannot be answered with one
  writer model, and ambient prose keeps supplying the causes the channel withholds. Both look unsolvable as framed.
- **Answers for others:** F-5100 applies to every channel's epistemic boundary and to sound's earned naming: a clean
  channel does not stop the same fact arriving through other world text.

## Across the group

- **One shared hard problem:** built senses are easy to verify mechanically and hard to verify at his end. Spatial
  win condition 3, thermal bindings, channel attribution and nature lessons all came out unreadable or confounded.
- **One shared blocker:** nothing here can judge sound except Travis (sound_likeness, strings Phase 4, real_hearing,
  D-0999).
- **Shadow logs need a liveness check:** one stopped silently at its size cap.

## Gap check pass 1

Read-only second check. Replays ran as throwaway python (`-B`), no model calls, no test scripts, no writes to data/.
All labels **verified** unless marked.

### New things the first pass did not have
- **The mix shadow read now fails.** `soundscape_mix_shadow_read.py --capped-only` today: 7,050 rows, masked_share
  **0.557** against a 0.10-0.50 band, verdict FAIL. The F-6877 PASS (0.28 on 844 rows) no longer holds: 0.56-0.59 on
  12-12, 12-13, 12-18, 12-19, 12-20. D-1044 (fix the mix, then a second in-band read) was judged on F-6877. I saw no
  finding with the new value (grep of findings.jsonl for masked_share 0.55: none).
- **Thermal metric row 1 is now below its floor.** `thermal_relationship.jsonl`: mentions_temp 31.8% (Aug), 24.2
  (Sep), 25.3 (Oct), 23.2 (Nov), **18.9 (Dec)**, 16.2 since 12-18. D-0110's floor is 25%. Opener share is 0.4%
  (met). The cause of the fall is not established.

### The 20 items
1. **Nature lessons, 12-08 and 12-18: he was asleep, not down.** Sleep entered 10:59:33 on 12-08 and 10:39:40 on
   12-18 (`nascence.log`). The observation needs a tick in about 11:06-11:15. 11-25: boot 10:59, practical at 11:01,
   no room for a second firing. Weekdays since 11-20 with no practical row: no log lines in 09:00-12:00 (11-23, 11-27,
   12-02..04, 12-09, 12-10, 12-14..17) or lines stop before 10:30 (11-20, 11-24, 12-07, 12-11).
2. `attempt_why_lesson` has one runtime call site, `inner_monologue_node.py:3304-3305`. The rest are tests and the
   offline ablation script.
3. **The two shore tests are already fixed:** `_test_shore_dig_d0652` and `_test_shore_bestiary_p3`, J-6038 done
   12-12 (commit 0a2601c3; they failed only where data/world_geometry was absent). Plan `next:` line is stale. Not rerun.
4. **Tide:** J-5832 is open and unread; gate 81.6 of 720 live hours. 4,197 recent tuple rows match
   `tide_lunitidal.level_repinned` with 0 mismatches. Shore tide lines appear in the 12-20 captured prompts. No
   tide error lines since 12-19, but `_tide`/`_tide_real` fail open silently, so that proves little.
5. **J-5309 is read:** F-7615, 5 covered nights, neither half of D-1108's defeater fires. Keep SKY_MODE live.
6. **Depth rows:** 10,385 outdoor rows (garden 7,149, shore 3,236): 14 standpoint/feature pairs, none with more than
   one distance; `nearest` never disagrees with the reach list. Wording contradiction was not graded. Metric 5 cannot
   be measured: no log records which act produced a standpoint (F-0078).
7. **Cats:** 1,262 rows; all fragment ids join `memory_fragments` (753 distinct). 33 tom visit windows: 9 rows fall
   inside, 0 of them cat rows. 22 cat rows. All 13 with Smoke-Root fields match the latest `cat_loop_ledger` location
   and activity (0-21 min old). Du's place is "garden" in all 13, but the cat is on the doorstep or under the desk in
   some, so "the cat" is not always a cat he could see (inferred).
8. **Perceptual identity rerun** (my reimplementation of Phase 0, no place prior, current store): 60 objects with 2+
   looks; strict 0.450, credit 0.556, null 0.160, natural 27/41 (was 0.558 / 0.664 / 0.181). Live report: 97 rows,
   natural blind 18/27, aware 23/27. **Features do change:** 1,583 of 1,663 consecutive look pairs identical; 22 of 60
   objects changed at least once (grain_visibility, overall_condition, state, stage, height_cm).
9. **string6 on a stream:** five of six axes are local (at most 2.5 s look-ahead). `onset` cannot as coded: its
   threshold needs whole-piece section bounds (`audio_features.py:157-181, 344-345`). My test on 120 s of one piece,
   9 s windows: mean differences brightness 1.5 Hz in 1065, energy 0.009 in 1.42, periodicity 0.005, roughness
   0.0004, continuity 0.008.
10. **Sound likeness:** recomputed from the result files: 12B agree 11/25 (caught 9/10 wrong, accepted only 2/15
    right); CLAP primary 14/25, caught 3/10, ordering 0.49. Naming 6/15 and 11/15 are printed only, not saved; not
    rerun. No judged likeness test between sounds exists; `audit_clap_results.json` holds a 25x25 audio matrix and the
    script printed nearest neighbours only.
11. **Stale sidecar:** replay over 7,050 rows with the 15 keys' peak points swapped for current registry values:
    masked_share unchanged (0.507 both), heard set changes in 722 rows (10%); 2,310 rows hold a stale key. Limit: peak
    points only, not onset/tail clocks (the replay gives 0.507 where the log has 0.557).
12. **New music has sections:** all six new pieces plus Heavyweight have 16-54 sections with string6, so
    `ribbon_lab.py` can use the caches. The other six feature files are empty shells. ribbon_lab not run.
13. J-5369: 123.5 of 168 live hours. Recordings: 68 of 94 keys have one; 26 do not.
14. **Percept lines do reach the prompt:** in `idle_prompt_capture/2026-12-20.jsonl` the logged smell, thermal and
    light lines appear inside `user_prompt` (71, 9, 3 hits).
15. lane2 still receives them: last 83 ticks all carry light_band and smells, with a smells percept line.
16. **Locomotion watch items** from `geometry_tuples.jsonl` by month. (1) wood entries per day 9.6 Aug, 42.5 Sep,
    7.3 Oct, 5.1 Nov, 3.1 Dec (predicted 8-12). (2) shore share 73% in July (4 days only), 43, 36, 18, 21, 16.
    (3) first wood thought in transit 08-16. (4) 18-21 standpoints a month lately, top three hold 61%. (6) "the path /
    on the way" per 1,000 thoughts 6.9 (Jul), 2.6, 4.3, 0.9, 1.7, 4.1: no clear rise, and world text uses those
    words. Watchdog: 82 lines at 900-1800 s are 79 across log silences over 5 min and 3 across boots; the 44 longer
    ones across boots. So item 5 has no unexplained stuck journey.
17. **List B:** record player start/end sounds built (needle_crackle, runout_hiss), no music-as-a-bed key; near vs
    distant thunder not split; drizzle_hiss built; no snow muffling found; no stone, shell, driftwood-knock or keepsake
    handling keys. Cat and own-act sounds built in sound_world_expansion. `soundscape.py` does not import or take
    `world_manifest`.
18. **Sound audit rerun:** Poisson rates 39.95, 25.19, 1.51, 0.78 per hour for targets 40, 25, 1.5, 0.8. Tuple
    cross-tabs before 08-18 (11,479 rows): thunder 45.18, eaves 67.31, roof 44.50, each equal to its gate union.
19. Row 1: see the top. J-1308 sweep finished (F-1864: 62 scripts classified, 7 guarded; J-1318 closed the last).
20. Both history files read (thermal 1-606, sound_causality whole). Nothing that reverses the first pass. Thermal
    history adds: D-0214 dormant defeater needs about 3 weeks of station rows (4.4 live days at 09-23; not rechecked).

## Gap check pass 2

**spatial_perception: wording in garden/shore depth lines. Graded (verified).** All 10,385 rows of
`data/spatial_depth_outdoor_shadow.jsonl` (9,438 live). I read the 149 clause templates and counted clause pairs that
share a line, by script. The wording judgement is mine.

- **One real contradiction:** 66 rows, all live, all November, at_the_tideline. The line says the swash leaves a wet
  line "at your feet", and also that the tide is going out with the water "far off". That is 66 of the 136 going-out
  tideline rows that carry a swash clause. Cause: `spatial_tideline.py` picks its "going out" wording from the tide
  word only, while the distance word in `spatial.py` comes from the tide level (at this standpoint, far off when level
  is 0.5 or lower; computed from `shore.json`). It is not fixed in code. December has no going-out tideline rows yet, so
  its absence there proves nothing. The fault is in the base scene line, not the depth overlay.
- **Depth overlay adds none:** in every changed scene/depth_line pair the only difference is the distance word added to
  the cat clause.
- **Weather and sky:** no line has rain or storm with sun, moon or stars, none has rain plus cloud still "coming in",
  and cloud and wind directions never disagree. Cloud coming in with low sun (176 rows) I do not count as a conflict.
- **Cat beside the garden door (32 rows):** "doorstep, behind you" and "garden door, to your right" are two different
  points in `garden.json`. Not a contradiction.
- **Possible mismatch, not inside one line (inferred):** 32 rows are at in_the_shallows with the tide out. The geometry
  puts that point about 1.7 m up the beach from low water, so he is not in water there. The line says only "the shore".
- **Grammar faults (not contradictions):** "the nasturtiums lies" / "the lettuces lies" 3,175 clauses; "a walking
  stick, whittled lies" and similar, missing the closing comma, 5,503; "the herbs thick in it is", 810.
- Not looked at: whether each line agrees with the deed text or thought around it.
