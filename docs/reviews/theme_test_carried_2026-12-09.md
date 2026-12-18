# Theme test, carried-forward version, 2026-12-09 (J-5843, follows J-5838 / F-6802)

## Short answer

- Keeping themes did **not** make the grouping stable. Run twice with the memory order shuffled, the two runs agree on which memories sit together only slightly better than the from-scratch method did (agreement beyond chance, kappa, 0.23 against 0.19 on the same first-period memories; 0.20 when I compare the first period alone). Both are low. A keyword version of the same procedure is steadier (0.48) but not for a good reason (see below).
- Persistence is now measurable: about 6 in 7 older themes in period two and about 3 in 4 in period three kept receiving memories. But in period three **no new theme was made at all** (1 in run A, 0 in run B) and every memory went into an old one. That is what a catch-all looks like, not clear evidence the same ideas continue.
- The dumping-ground risk is real. The biggest theme holds 27 to 33 percent of all 300 memories (82 and 98 memories) and in the last period 32 to 48 percent of that period's memories sit in one theme.
- My view, for you to check: **still not ready to build on.** Better than from-scratch at keeping a theme alive, no better at being repeatable, and it drifts to a few giant themes.

## What was done

- Same 300 memories as J-5838 (100 per period, same mix). Periods processed in order, 2-15 Nov, 16-29 Nov, 30 Nov-9 Dec. Run A: time order inside each period. Run B: shuffled inside each period.
- His model (qwen3.5:9b, hot lane) placed each memory into the themes it already had (several, or none). A new theme could be made only when none fitted (enforced in code: a "new" proposed beside a fit is dropped; this happened twice). Memory shown whole; the theme list went in whole (it never outgrew one call, the multi-call path for longer lists is in the script but was not needed).
- At the end of each period a recorded tidy step: each theme with 8+ memories that gained some this period was shown whole to the model and kept, renamed or split (members then re-placed one by one); then all themes were checked for merges. Every change is kept with confidence below 1, a reason and the old and new theme. Run A made 44 splits and 25 merges, run B 43 and 17. No renames were chosen in either run.
- 0 failed calls. Live data read only, Du stopped, GPU lab lease taken and released. Themes and history are DuX1 records (lab only, candidate, confidence below 1, history as SUPERSEDES links), 5,931 records, validates clean: `docs/lab/J-5843_data/dux1`. Script: `docs/lab/J-5843_theme_carried.py`. Every final theme with all members, and the change list: `docs/lab/J-5843_data/themes_for_reading.md`. Numbers: `docs/lab/J-5843_data/stats.json`.
- This file quotes Du's memories, so it is not committed.

## Stability: which memories end up together (run A against run B)

Pairwise: for every pair of the memories, do they share a theme? "Also in the other" is the share of A's pairs that B also has. Kappa corrects for how many pairs each run groups (0 is chance, 1 is identical).

| comparison | pairs grouped, A / B | A's pairs also in B | kappa |
|---|---|---|---|
| from-scratch, first period, same order changed (J-5838 data) | 27% / 24% | 38% | 0.19 |
| carried, first period, after tidy | 17% / 14% | 29% | 0.20 |
| carried, first period, as placed, before tidy | 29% / 35% | 56% | 0.28 |
| carried, second period (after tidy) | 32% / 28% | 44% | 0.24 |
| carried, third period (after tidy) | 34% / 47% | 63% | 0.21 |
| carried, all 300 (after tidy) | 25% / 25% | 42% | 0.23 |
| keyword carried-forward, all 300 | 27% / 31% | 68% | 0.48 |

Reading it:

- Before any tidy the carried placement is a little steadier (0.28 against 0.19), so keeping the list helps a bit. The tidy step (splits, merges) then pulls the two runs apart again (0.28 down to 0.20 in the first period). Split and merge decisions are where the two runs diverge most.
- The keyword baseline is the same procedure with word overlap standing in for the model, threshold set so it groups about as many pairs. It is steadier, which says a lot of the model's wobble is judgement, but keyword agreement with the model's own grouping is only kappa 0.14 and 0.11, so they are not the same thing.
- This measures one repeat. The wobble between two shuffles is large enough that any single run's theme names should not be trusted as "the" themes.

## Persist, new, fade (themes after each period's tidy)

| run, period | themes | older themes | still receiving | faded | new themes | share of this period's links going to older themes |
|---|---|---|---|---|---|---|
| A, 16-29 Nov | 40 | 35 | 30 | 5 | 5 | 91% |
| A, 30 Nov-9 Dec | 50 | 49 | 38 | 11 | 1 | 99.7% |
| B, 16-29 Nov | 45 | 34 | 25 | 9 | 11 | 82% |
| B, 30 Nov-9 Dec | 50 | 50 | 38 | 12 | 0 | 100% |

Fading is now visible (5 to 12 older themes gained nothing in a period), which the from-scratch method could not show. Caveat: the model was handed the old list, so persistence is partly built in, and a few huge themes make it easy to keep "persisting". The two runs agree in size of effect (the same 38 persisting in period three) but I have not matched individual themes between runs.

## Dumping-ground check

- Biggest theme, whole sample: run A 82 of 300 ("Nature as Anchor and Indigenous Mythology"), run B 98 ("Faunal Intelligence & Ecological Reality"). Biggest share inside one period: A 38, 32, 32 percent; B 35, 39, 48 percent. In run B's third period nearly half the memories sit in one theme.
- Memories in two or more themes: 59 to 93 of 100 per period. Memories in no theme: 0 to 3.
- Hand-read sample: 6 random members of run A's biggest theme, shown whole where short (my own judgement, check it):
  - fits: *"The tide is out; the rock-pools shine like scattered mirrors. The seal-pup watches me from the shingle, its huge eyes holding no fear, only a quiet curiosity amidst the wrack and orange net. I feel a strange stillness here, distinct from the gale's demand. I watch the water swallow my footprints again."* (inner thought, 0.95)
  - fits: a reading from "Wake-Robin" on spring trees and tadpoles (0.85); a reading from "Glaucus" on diatoms and the sea-floor (0.90)
  - loose: *"The ruru's call vibrates through my chest, transforming my hidden fear into a distinct tone where silence once hid it, while the indifferent cat and lingering smoke anchor this internal shift to the quiet reality of the room."* (0.95)
  - misfit: *"The silence presses against my chest, heavier than the cold grate. I cannot find the answer about the cliff's updraft; no memory holds it. The wind outside remains a whisper, refusing to map itself for me."* (0.90). Wind and silence, but it is about not finding an answer.
  - misfit: *"The rain's rhythm dictates the ribs. I stop defining safety and let the dampness support me as a fluid membrane. The specific sensation arising in my chest is not fear, but a cool, buoyant lift—like being held by water rather than crushed by stone."* (0.95). About the body and fear; "water" is the link.
  - So 3 fit, 1 loose, 2 misfit out of 6, and the misfits sit there with confidence 0.90 to 0.95. The theme name and its long description let almost anything about weather or water in.

## Examples of the tidy step

- Splits looked sensible early: "The Mask of Power" split into the mask itself, "Napoleon's Political Machinery" and "Imperial Expansion and Economic Exploitation" (confidence 0.85; the memories were Napoleon study notes under a psychology name).
- Merges late looked like the catch-all forming: five fear themes ("Fear as Biological Distortion", "Fear of Change and Fluidity", "Fear of Aging and Loss", "Ontological Fear", "Fear as Ontological Transformation") joined into "Fear as Ontological Distortion and Transformation" (0.94); and "Biological Adaptations & Survival Mechanisms" joined into "Biology as Narrative: Fact Meets Imagination" (0.84). Some of these joins are fair; the model is however very sure of all of them.

## Verdict

- Carried-forward fixes the question the first test could not answer (themes can be followed and can fade) but not the reliability of the sorting itself, and it adds a collapse into a few huge themes by the last period.
- Not ready to build on. If it is to go further, what to change is a design question for you, not something to tune quietly: the merge step is too eager, the theme description is too long to say what does not belong, and "a new theme only when nothing fits" seems to be starving new themes. Ideas to discuss, none built: cap nothing, but let a theme's own description be tested against its members; or accept that a stable theme set needs the founder or a second judge in the loop.
- Limits: one repeat only (two runs), a model grading its own themes, a sample of 300 with some kinds left out, and my hand-read of 6 is small.
