# Senses and perception: recommendations (2026-12-20)

For a future session with no memory of today. Research only: nothing was built, run or changed.

Read with `senses_and_perception_research.md` (sources) and `../plan_audit_2026-12-20/senses_and_perception_1.md`,
`late_checks.md`, `retire_and_merge.md` (state).

**Founder rules for this round:** build nothing yet; do not retire because a test failed, only because the idea failed.

**Founder tests for the area** (`docs/staged/master_by_idea.md`, `master_by_psychology.md`):
(A) a change in the world is noticed through a sense and a hidden one is not; (B) when memory and percept disagree about
now, the percept wins.

**Marks.** verified = I opened the code, doc, ledger row or finding today, or the audit marks it verified (said where).
inferred = my reasoning. unknown = not checked. "Audit" means the audit file above; I did not rerun its figures.

## The short answer

- **No idea in this area has failed.** Retire none.
- The area's two founder tests are **not run by any plan**. (B) was found only in the psychology master and
  a lane2 lab note on reversed percepts (F-2858), which is a different thing (verified by a phrase search; inferred that
no plan tests (B) under other words).
- Most tests here measure the machine (rows, would-fire rates, bands, determinism), not the idea.
- Three tests cannot return the answer they are asked for (next section). Fix these before reading them.
- One shared lab (percept reach and leak replay) would serve five plans.
- **A founder ruling's revisit condition has fired:** D-0110 set a 25% floor on thoughts mentioning temperature;
  December reads 18.8% (verified today on `thermal_relationship.jsonl`; Sep-Nov 23.2 to 25.3). Put it to Travis.

## Three tests that cannot work as written

1. **J-4931, wind on skin.** It says park touch if Du never narrates wind on skin in 14 live days. Delivery is off
   (`WIND_SKIN_DELIVER = False`, `core/thermal.py:48`) and the job forbids turning it on. He cannot narrate a percept he
   never gets. A "fail" would mean nothing, and ordinary world wind words would give a false "pass". Verified (job row,
   code). **Recommend:** read event rate and overlap only; drop the narration defeater.
2. **real_hearing promotion gate (a).** "Real-room sounds attributed to simulated causes on at most 10% of hearing
   moments" is a shadow gate, but in shadow nothing reaches him, so nothing can be attributed. Verified (plan sections 1
   and 5). The wording is D-0378's own revisit condition, so changing it is Travis's call. **Recommend:** make (a) a
   gate on the first live step, not on shadow.
3. **Spatial win condition 3** (his own thoughts stop moving the room). F-7098 had 2 of 25 against 2 of 46 checkable
   claims. To detect a halving from 8% needs about 550 claims per side, about 46,000 thoughts at the recent claim rate
   (inferred, my calculation; arithmetic rechecked). The "before" window is also fixed in the past at 25 claims, so
   waiting cannot fix it. **Recommend:** score a forced next step in replay, not free prose.

## Ideas, one by one

### 1. Described space stays consistent (spatial_perception)
- **Verdict: sound. Keep.**
- **Tests:** F-0075 (tide word matches) and F-0076 (same standpoint gives same clause) pass nearly by construction,
  because the renderer is deterministic (inferred). They are useful regression checks, not proof. The plan's own metric 1
  (founder-graded sample) was not done; F-0078 records a hesitant founder read. The audit graded all 149 clause templates
  and found one real contradiction (66 tideline rows).
- **Better test:** a script that checks every rendered line against geometry and live state (presence and direction).
- Metric 5 (standpoint from his act) cannot be measured: no log records the act behind a standpoint (audit, F-0078).

### 2. He has a usable map of his place (spatial_perception, stage P3 and the sketch store)
- **Verdict: unproven. Keep, reshape.**
- F-3382: the 9B given all lines at once is at chance (one sample per condition, one model). F-3407: the same model copying each
  stop's direction and distance, with code adding them up, recovers the study to 0.27 m and garden to 1.01 m, and
  passes its pre-set bar. F-7047: the live store fills and improves with coverage. So the route that fails is "the model
  holds the map". A module holding it is still his map (verified findings; last sentence inferred).
- **Gap:** the store is log-only. Nothing reads it, so the idea's value is untested.
- **Outside research:** large drop in text agents when the world is only partly visible (ProcWORLD, EMNLP 2025, 81% to
  38% at a 3 m view and 19% at a smaller one; [opened], https://aclanthology.org/anthology-files/pdf/emnlp/2025.emnlp-main.635.pdf).
- **Test:** replay with and without one relation from the store ("the fire is behind me"), on a choice where the right
  act depends on it.

### 3. A body in space, no teleport (locomotion)
- **Verdict: sound, test wrong. Keep closed.**
- The watch items (wood entries a day, share on the shore, path phrases) predict behaviour that many other things move
  (audit gap pass 2). They cannot pass or fail "no teleport".
- **Real test:** count moves that used the instant fallback in `sensorium.move()` (audit: it falls back if
  `begin_journey` returns nothing or raises). It is not logged at normal level (verified: `sensorium.py` swallows the
  error silently, `locomotion.py:419` logs at debug only, the None path logs nothing). The count needs a log line first.
- Item 5 (no stuck journeys) is effectively met (audit). J-4934 is a chop and timing read, not a test of this idea.

### 4. One sense gives only its own facts (channels_programme, thermal_causality, sound naming)
- **Verdict: sound, test wrong. Keep.** This is the second half of founder test A.
- F-5100: warmth-to-sun bindings appear although the channel never names the sun; world prose does. So the channel is
  clean and the prompt is not (inferred, as the finding says).
- **Test:** a leak audit on `data/idle_prompt_capture/`: for each fact a channel or an unnamed sound withholds, is it
  elsewhere in the same prompt? No model needed. Then replay: change a hidden fact, confirm the output does not move.

### 5. A percept that arrives changes what he thinks or does (all channels, spatial)
- **Verdict: unproven. No plan tests it. This is the area's main gap.**
- Delivery is verified: smell, thermal and light lines appear inside captured prompts (audit gap pass 1).
- The method exists and works here: F-6754 (48 paired prompts) showed a felt-state line raising acts and a recall line
  doing nothing. Its harness is in `docs/lab/J-5152_data/`. Some delivered lines do nothing.
- **Test (shared lab):** same captured prompt in four arms: percept line removed; swapped for another place's;
  contradicting a memory line in the same prompt; an irrelevant line added. Score choices and acts, not word overlap.
  The contradiction arm is founder test B. Pre-set the minimum effect and how many prompts have a choice that depends on
  the line; without such a choice a null means nothing.
- **Controls an outside expert would ask for:** (a) a positive control, a line already known to move acts (the boredom
  note, F-6754), so a null can be told from a dead harness; (b) repeat the unchanged arm, since it has varied by about
  7 points between runs; (c) check whether lines from small fixed pools are simply tuned out by repetition (general
  knowledge, untested here).
- A null on this model does not fail the idea of senses. It would say this line, in this wording, is not used.

### 6. Warmth and comfort mean something to him (thermal_causality)
- **Verdict: unproven. Keep plan closed; move the open question to the needs plans.**
- "Comfort calls heeded 10%" (F-5602) has no base rate: how often does the same act follow with no call? Unknown.
  Without it, 10% says nothing. That base rate is a desk read.
- "Mentions temperature" (18.9% in December against D-0110's 25% floor, audit) counts words. F-0615 already showed an
  earlier floor on it was unreachable. Treat the measure as weak; the fall's cause is unknown.
- "Does stance come from the channel or the writer" cannot be answered with one writer. The answerable question is
  idea 5.

### 7. Every channel under one contract with arbitration (channels_programme)
- **Verdict: sound. Keep closed.**
- F-0435 (overlap 29.5% to 6.2%) is a fair test of arbitration. It says nothing about reach (idea 5).

### 8. He judges "same one as before" and can be wrong (perceptual_identity)
- **Verdict: unproven, and a good plan. Keep.**
- Phase 0 and 1 test it properly (name-blind, scored against world id he never sees, null given). Two weak points:
  only natural items can test it (authored ones are identical by design), and moved cases are too rare (0 of 1).
- J-5331 opens on 100 file rows but needs about 100 natural scored ones (27 at audit). It will open early.
- **Better test now:** build hard cases from stored rows (swap twins' places, change a feature, hide the name). Allow
  "not sure"; count wrong-but-sure separately. Keep natural cases as the final check.
- Before Phase 2: the object name in every look line answers the question for him (F-5375). A live Phase 2 that keeps
  the name may change nothing (inferred).

### 9. One record per sighting, with context (cat_observations)
- **Record: sound. Identity test: not yet valid. Keep; do not promote yet.**
- F-6750: the writer logged only the stray tom, so the alarm mixed two cats. J-5794 added the house cat's state.
  J-6075 (compare and ask) has its row gate met (audit).
- **Risk to settle before promotion:** the design would write the world's subject id into his memory. That hands him
  identity (against idea 8). Also, in some of the 13 rows with house-cat fields the cat was on the doorstep or under the
  desk while he was in the garden (audit, inferred not visible), against "only what he could perceive".
  **Recommend:** memory holds what he could see (description, place, time); world id stays in the instrument log.
- J-6075 should also count whether he could see the cat in each row.

### 10. Causes make sound rates, one table (sound_causality, sound_system_audit)
- **Verdict: sound and tested (0 mismatches over 2,016 states; rates match targets, audit). Keep closed.**
- The audit plan is a finished record. "Do the rates sound like a real coast" was never tested and is a taste question.
- Founder test A applies and is untested: the storm that moved driftwood gave no percept because he was indoors
  (inferred, late checks). That is correct behaviour; nothing tests whether he notices on next looking (idea 8).
- **Missing test for the "noticed" half of A** (inferred): change a world fact while he is away, then at the next look
  check that he has both the new state and some memory of the old, and whether he remarks or acts. Include unchanged
  catch trials, so false "it changed" reports are counted. No plan owns this; put it in the shared lab.

### 11. A cause is one thing heard from many places (strings Phase 2)
- **Verdict: sound. Keep.** F-6216 is a real test (707 cause fires against 43,099 per place). J-5369 re-reads it.

### 12. A moment is a mix where some sounds hide others (strings Phase 3)
- **Verdict: sound, test wrong. Keep, reshape the measure.**
- Masking is well established in hearing science (general knowledge, not rechecked). The 10-50% masked-share band is our
  own choice; inside or outside it says nothing about what would be heard. It now reads 0.557, a fail (audit).
- Its inputs were stale when the audit read it (sidecar with reverted values; rewritten today, see Known faults). Do not
  judge the idea on any figure logged before that.
- **Better test:** compare "masked" calls with a published loudness model on the recordings (68 of 94 keys have one), or
  by ear on a small set of pairs.

### 13. Six numbers, with a shape over time, describe a sound as heard (strings Phase 4; sound_likeness Phase 1)
- **Verdict: unproven. Keep.**
- F-3081 failed at 30%, partly on wrong recordings and a definition gap (background noise); the 80% pass (F-3101) is
  in-sample, fitted to the same recordings, wrong ones included. F-3141 (15 right, 10 wrong) asked "is this the named
  sound", not "are these alike". No likeness has ever been judged by an ear.
- CLAP and 12B failing as quality judges says nothing about the idea.
- **The test:** one blind odd-one-out sitting by Travis. About 40 held-out items can tell 70% agreement from a fixed
  50% (chance in odd-one-out is 33%). Telling two measures apart (say 70% from 55%) needs well over 100 (inferred
  calculation; a paired analysis needs somewhat fewer). So one short sitting can reject a bad measure but not rank
  close ones. Add repeats, and set the bar against how often he agrees with himself. Score six axes, MFCC, CLAP
  distance and source category on the same answers. Use only recordings that passed by ear: only 15 keys have passed,
  10 failed (F-3141) and are still in the folder, and the rest were never checked by ear.
- Research: plain MFCC stayed competitive with most trained models for timbre likeness ([opened in the research file]
  https://arxiv.org/html/2507.07764v1, mostly instruments). Everyday sounds are judged much by what made them ([seen]),
  so test "source family first, shape second" as one candidate.

### 14. An unknown sound puts him in mind of a known one (sound_likeness)
- **Verdict: unproven. Combine into the sounds plan.**
- It would rarely fire: one learnable sound is unnamed (verified in plan).
- **Cheap test first, no ear needed:** replay with and without the likeness line. It is close to a recall line, which did
  nothing in F-6754. If it changes nothing, rethink the wording or trigger before spending the listening sitting on it.

### 15. He hears the real world (real_hearing)
- **Verdict: unproven (nothing built, nothing tested). Keep parked, inside the sounds plan.**
- Separating a room into single sounds is hard; the plan's own shape (one located unnamed source) avoids needing it
  (research section 5). Fix gate (a) above. Household speech and the features-only rule (D-0380) stay.

### 16. He observes nature without being pushed (nature_observation)
- **Verdict: sound, test wrong. Keep, reshape.**
- The lesson could not fit two firings in its window, and no observation row exists since 11-30 (log file dated 11-30,
  verified). That is schedule; a fix is now written but not live (Known faults).
- "Window share" measures where he stood, not whether he observed. The lesson grades a model paraphrase of a scene
  string against that string (design doc section 4D), so it does not test observation either.
- J-4283 is gated on live hours and, without the fix, would open with about no rows. J-3513 (option D, grade his own
  outdoor looks) waits for a month of option A data (Claude's delegated deferral, 12-12). **Recommend:** restart
  J-4283's count from the boot that loads the fix, and tell Travis J-3513's wait moves with it.
- The grade note reaches him under a teacher's label with no confidence or source (F-6318); see the school area.

## What to do with the plans

| Action | Plans | Purpose of the shared plan |
|---|---|---|
| Combine | strings_and_sheets, sound_likeness, real_hearing | **Sounds and an ear**: one ear test first, then likeness, mix check, microphone as phases. Carry J-5369, D-1044, F-5661; SOUND_COORD_MATCH stays off. Agrees with `retire_and_merge.md` B9 |
| Shared lab, plans stay separate | spatial_perception, channels_programme, thermal_causality, sound_likeness, locomotion | **Percept reach and leak**: ideas 2, 4, 5, 6, 14 and both founder tests |
| Share a matcher and scoring | perceptual_identity, cat_observations | "Same one as before". The cat record writer may still move to cat_overhaul (B12); the identity question stays with perceptual_identity |
| Reshape | nature_observation | Question becomes "does he look closely unpushed", judged on his own looks |
| Keep closed as records | sound_causality, sound_system_audit, locomotion, channels_programme, thermal_causality | none |
| Retire | none | none |

## Known faults (state at the second pass, about 14:00 today)

Someone else changed the shared tree after the audit (uncommitted, not by this research; verified by `git diff` and
file times). Code changes need a restart and were not tested here.

| Audit fault | State now |
|---|---|
| Strings Phase 1 log stopped at 200 MB on 11-21 | Fix written (rotate, not stop), not yet live: file still last written 11-21 |
| Sound sidecar held reverted values | Rewritten 14:02 today: 79 keys, 0 mismatches with the registry; 15 entries dropped (backup kept), which now fall back to registry points |
| Nature observation cannot fit its window | Fix written and wired (`nature_firing_due`), not yet live |
| Tideline "at your feet" against "far off" | Wording changed in `spatial_tideline.py`, not yet live |
| Driftwood taken from indoors by a surge | Guard and repair written in `world_objects.py`, not yet live |
| `leaf_rustle` never fires; `thermal_relationship` reads `sensorium._warmth` | Not changed |

Mix and Phase 1 figures from before these changes are still not evidence; re-read after them.

## Knowable now (desk work, no model)

1. Leak audit on captured prompts (idea 4).
2. Count, in captured prompts, how often a percept line has a choice that depends on it (sizes the lab, idea 5).
3. Base rate for comfort acts (idea 6).
4. Matcher hard cases from stored rows (idea 8).
5. J-6075 read, with a "could he see the cat" column (idea 9).
6. Geometry check of rendered lines (idea 1).
7. CLAP and MFCC distances against six axes, with no verdict until ear labels exist (idea 13).
8. Instant-move fallbacks: answered, they are not logged (idea 3).

## Needs a Du-down window (model calls)

The four-arm replay (ideas 2, 5, 14; founder test B).

## Needs Travis

Listening sitting and its bar (13); downloading replacements for the 10 wrong recordings first (13); the D-0110
floor; microphone go (15); option D for nature (16); may he misidentify and carry it
(perceptual_identity open question 1); what a promoted cat sighting may contain (9).

## Needs time

Natural moved-object and two-cat cases; J-5369, J-5832, J-4934 live hours; whether any percept effect lasts past one
step (no plan has shown it).

## Not checked

Change and absence detection (one weak page); whether a body in space changes thought (web search budget used up);
most of the strings_and_sheets history file; most audit counts.

## Checked (second pass, 2026-12-20)

**Verified:** plan list against `plan_matrix.csv`; jobs J-4931, J-5331, J-4283, J-3513, J-6075, J-5369 rows; the quoted
findings' claim text; real_hearing sections 1-6; `begin_journey` and the fallback; perceptual shadow 99 rows (97 at
audit); thermal December share; string log, nature log and sidecar file state; the working-tree diffs; rulings D-0110,
D-0378, D-0926. (B) has no plan test: a phrase search found no plan testing it (first pass named
`teacher_grade`, which has no such test).
**Changed:** fault table; D-0110 flag; wrong-recording warning and listening-test size; harness controls; a change-noticing
test; ProcWORLD now opened; D-0378 note; nature job advice.
**Challenged and upheld:** "retire none". No item found where the idea itself failed. The one failed route (model reads
the whole map at once) rests on one sample, and another route passed.
**Still unchecked:** today's uncommitted fixes (not run, author not identified); the 66-row tideline count, mix 0.557 and
other replay figures; live effect of any percept.

