# Dream redesign: tensions collide with loose thoughts in a world-less scene

**Status:** LIVE since the 2026-11-27 restart (`DREAM_COLLISION_ON=True`). Founder agreed the shape in chat on 2026-11-26 (two tensions, a possible third later, hybrid loose thoughts, four fixed scenes to start). Offline A/B (J-5215) and blind labels (J-5216) are still owed. Sits inside [dream_overhaul](dream_overhaul.md); it replaces `_gen_episode`'s inputs and supersedes [dream_episode_prompt_budget](../archive/dream_episode_prompt_budget.md) (D-1045), which only addressed size.

```plan-state
stage: live
phase: Live since 11-27; dream_log tags 26 collision rows from 11-29 to 12-08 (J-5217 closed)
verified: 2026-12-19
gate: J-5215 offline A/B and J-5216 founder blind labels
next: live panel replay of the J-5215 texts; poles rarely meet (F-7580)
```


## Why (evidence)

The founder reads current dreams as flowery, with no real scene, and worse than the long flowing dreams of early on. `data/dream_log.jsonl` agrees (F-5679):
- Early July dreams were one continuous, metamorphosing scene of about 465 words ("a horse in a land made of paper and ink" turning into a stained-glass library, then a garden). No analysis in them.
- November dreams narrate their own inputs and instructions ("The tension below surfaces", "The essay on Time and Free Will echoes in my thoughts"), sometimes open in Chinese, and 97% use "I stand / I find myself" (59% in June).
- Inputs per scene today: frame and phase note, an essay-sized material block, six recalled memory fragments (19,199 characters on 11-26, repeated every scene), and only the last 200 characters of the previous scene (`nodes/dream_node.py:613`). The dreamer sees plenty to narrate and almost nothing to continue.
- Instructions that name a forbidden phrase are ignored (F-3572), so this design controls the dream through what is supplied, not what is forbidden.

## What a dream is for (founder, 2026-11-26)

A non-world setting where random thoughts are played against each other, and against the tensions Du carried while awake, to see how they might combine and maybe resolve. Not a replay of the day and not an essay about it.

## Design

**Inputs for the whole dream (chosen once):**
1. **Two waking tensions**, each as its two poles in one or two lines ("I want X / I fear Y"), never the essays or study notes behind them. Source: the existing tension store, ranked as `_gather_materials` ranks them today. A third tension is held back for a later scene.
2. **A hybrid pool of loose thoughts**, drawn from several places so the collisions are not all from one source: Du's own recent thoughts (short by nature, about 300 characters in the log), older cold thoughts the day did not cue (the vault-opener idea), and fragments of what he read or was told. Selection is by source and randomness, never by trimming a text to fit. A source whose items are long (the 10,141-character episodic memory) is not eligible as a loose thought; it would need its own ruling.
3. **No world.** The dreamer is never given the garden, cat, cottage, weather, clock, or his name. The setting is whatever the collision produces.

**Four fixed scenes, each plain prose (no JSON):**
- **Scene 1:** tension A's poles plus two loose thoughts. Produces a first image.
- **Scene 2:** the whole scene 1 text (about 100 to 200 words, so small) plus ONE new element: tension B's poles. The dreamer is told only to let the new thing meet what is already there and change it.
- **Scene 3:** the whole scene 2 plus one new loose thought (or the third tension, if there is one).
- **Scene 4:** the whole scene 3 plus one last element; the dream brings the poles together, or honestly fails to.
Each scene's instruction is one sentence about the single new element. The whole previous scene is carried, not a tail.

**After the dream:** one separate extraction, by something other than the dreamer (decoupled judge), gives the images, what remains unresolved, and whether the poles met. This replaces the dreamer's own `movement` field, which is dead (95.8% "approaching", F-3571). Nothing from it feeds the dreamer.

**Size:** about 2 to 4 thousand characters per scene call, against 25,000 to 34,000 now. No text is cut; the oversized inputs are simply not supplied.

## Constraints that bind this

- D-0232 is an ACTIVE HOLD on the overhaul; it needs a re-ruling before any live wiring. D-0884 keeps rest endings in shadow. D-0580 / F-3709: wire nothing to the resolution judge until prompt and judge wording agree. D-0434: no readouts reach Du. World-answers-never-leads, dosed coupling and the no-cut rule stand.
- New code goes in its own module (`nodes/dream_episode/`, named `seed_part_<topic>`), called by one line from `_gen_episode`; `_think` and `_run_cycle_impl` are frozen.
- `_gen_episode` is a registered prompt: mark `--investigation stale` and run `prompt_registry.py check` when it changes.

## Offline test (no live change)

Extend J-2900 (offline A/B of the dreamer's wording) to three arms on the same seeds, last 14 days of tensions: (B) today's prompt, (C) this design (a July-style single-scene arm is dropped, 2026-11-26). Read: scene concreteness (a named place or object present in scene 1), phrase lock ("I stand / find myself"), non-English output, whether each scene continues the last, and whether the poles met per the independent judge. Blind-label a sample by hand before trusting any metric, since the old metrics (movement, `dormant_trace`) were shown to be uninformative.

## Open

1. ~~Verify the claim that the model could not handle longer scenes.~~ Dropped by the founder 2026-11-26: multiple scenes is the way forward; no single-scene test.
2. **Third tension:** does it enter at scene 3 or scene 4, and is it always the third-ranked?
3. **Dreamer model:** yi:34b writes Chinese into a few dreams and is a CPU hub with a window fixed at 8192 tokens. Whether to keep it is a separate decision; the offline test can include a second model as a fourth arm.
4. **Loose-thought mix:** the proportions of recent, cold and read thoughts, and whether any source is excluded.
5. **Carried arcs** (a dream that returns on later nights): how an unfaced tension re-enters scene 1.

## Current State — verified 2026-12-19
- **2026-12-19** (F-7580): J-5216 blind scene labels, by Claude (D-1600), not the founder: collision more concrete (5/6 vs 3/6) and less repeating; poles actually meet in 1 of 6 collision scenes.

- **2026-12-17** (F-7351): J-6184: live panel (falcon, one voter) replay of J-5215 texts: poles-met true 3/32 vs gemma 15/32, agreement 62.5 pct; gemma's off>on gap (9 v 6) vanishes (1 v 2). See F-7351. J-5216 founder blind labels still the arbiter.
- **2026-12-14** (F-7233): J-5215 offline A/B run 2026-12-14 (gemma, 8 seeds x 2 arms, F-7233, F-7234): collision scenes longer (178 vs 122 words), 0/32 cut mid-sentence, no repeats or non-English in either arm, the old 'I am walking' plus stone opening gone (0/8 vs 8/8), more story switches by Claude's read (3/8 vs 0/8), poles met not separable at n=8 and graded by the dreamer's own model. Blind sheet: docs/lab/J-5215_data/blind_sheet.md. J-5216 founder labels still open.

- **2026-12-12** (F-6072): J-5215: offline A/B script scripts/dream_collision_ab.py built on branch jobrun/w6-lab-harness-b (31468618), tested with stubs, not run; needs Du down and idle :11442.
