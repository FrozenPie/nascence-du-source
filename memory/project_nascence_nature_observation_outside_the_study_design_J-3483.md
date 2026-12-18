---
name: project-nascence-nature-observation-outside-the-study-design-j-3483
description: "DESIGNED, nothing built. Options (A, A2, B, C, D, E, F) for getting Du's daily nature observation lesson outside the study window; finding is that the window share is structural (lesson fires at minute 0 at the desk). Design only, nothing built, founder adoption pending."
metadata:
  type: project
---

**Doc:** `C:\Nascence\docs\staged\nature_observation_outside_the_study_design_J-3483.md` (staged 2026-11-06, J-3483, follow-up to D-0640 / finding F-4122). Plan: `docs/plans/social_world_school.md`. Source build: J-3251 (built, merged, restart-gated).

**What it is.** A design-only write-up. J-3251 found 78-100 percent of nature observation lessons are the study-window view (F-3651: 13 of 15 in September, 8 of 8 in October). The doc shows this is structural: `nodes/inner_monologue_node.py` fires the lesson on the first tick of the nature period (10:30), when Du is still at the desk after maths, so `core/nature_study._scene()` returns the window view. The observation directive text ("out to the garden or the shore") is seeded after the lesson block that returns, so it is shown only if the lesson call fails. J-3251's alternation (second firing becomes the practical) leaves the desk firing as the only observation, so the share is predicted near 100 percent and would trip D-0640's own 70 percent defeater.

**Options.** A (recommended): swap the slots so the practical is announced at minute 0 and the observation fires at the existing 36-minute gate from wherever he is; flag `PRACTICAL_FIRST` in `core/practical_lesson.py`, about 25 lines in 3 files, no new LLM call, predicted window share 35-50 percent (inferred). A2: fire as soon as `where()` is not study. B: outdoor-gated, no fallback (founder call whether that is a lead). C rejected (acts-later shape). D: grade his own looks instead of a scene paraphrase (own design job). E rejected (a bell that sends him out violates world-answers-never-leads). F: vary the window fixtures (separate world-content item).

**Status / open.** DESIGN ONLY, no code changed, Du down. Spawned J-3511 (build A after ruling), J-3512 (wood scene check: `_scene()` has no wood branch), J-3513 (design D). Four questions for Travis are in section 8 of the doc. Every share in the doc is inferred; `scripts/nature_period_read.py` will measure `where` once Du restarts onto J-3251.

**Why:** respects the world-answers-never-leads law: the lever is WHEN the lesson fires relative to where he already goes, never a scene fed or a hint. **How to apply:** do not build any option before the founder rules; build A as a default-off flag at the same restart as J-3251.
