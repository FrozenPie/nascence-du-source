# Perceptual Identity — does he know it is the same thing? (2026-11-20)

> **Status: Phase 1 shadow matcher built and logging (J-5280, `core/perceptual_identity.py`), log only; nothing reaches Du. Staged 2026-11-20.** Opened from thought T-0160 (the founder
> pasted GPT's consolidated sensory and object-cognition report and said "stage it" to the recognition test Claude
> proposed in reply). Siblings: [object_permanence](object_permanence.md) (what he believes about things out of
> sight), [object_epistemic_loop](object_epistemic_loop.md) (what he suspects a thing is, and how he tests it),
> [spatial_perception](../plans/spatial_perception.md), [real_hearing](real_hearing.md). Evidence base: F-5286,
> F-5287, F-5288.

```plan-state
stage: shadow
phase: Phase 1 shadow matcher built, wired (world_substrate.describe_and_observe) and logging; 47 rows to 12-08, 11 natural scored
verified: 2026-12-24
evidence_read: 2026-12-24
next: Wait for J-5331: gate now counts scored natural-class re-encounters (37 of 100 on 2026-12-24)
cluster: 7
```

---

## 1. The gap, in one paragraph

The world knows which object is which because every object has an ID. Du is handed that identity for free. When he
looks, `world_substrate.find_object_at()` resolves his words to one object ID at his location; where two objects of
the same class fit, the one with more observations wins, then the ID sorts the tie. The look line then carries his own
observation ledger for that ID (`sensorium._generic_ledger` -> `buses.object_ledger_line`, J-2394 / D-0475). So a
re-encounter arrives already labelled "this is the one you have looked at before". He never has to decide that, so he
can never be wrong about it, and nothing in the system measures whether he could.

GPT's report (2026-11-20) names the three things that should be separate:

| Identity | Who holds it | Today |
|---|---|---|
| World identity | the simulation (`world_objects.json`, stable ID, full position history) | built, working |
| Perceptual identity | Du's estimate that this encounter is the same individual as an earlier one | does not exist; the registry answers for him |
| Cognitive identity | what he believes and remembers about the thing, including mistakes | partly: observation ledger and hypotheses, keyed by the world ID |

This plan builds the middle row, shadow first.

## 2. What the live store says (read 2026-11-20, F-5288)

- 711 objects in `world_substrate.json`; 75 ever observed, 52 more than once; 1,524 observations, 1,523 of them
  `look`.
- 672 of 714 objects in `world_objects.json` have more than one position in their history. Kept objects have been
  carried home and then thrown back to the shore by a storm surge. The "moved while he was away" case already happens
  without any new world code.
- Natural twins exist. Two shore shells share the name "a dark hinged shell, one half only" and both sit in the study;
  their look features differ in one field (iridescence). Of the 9 shells with observations, one pair has identical
  last-look features. So some individuals can be told apart by what a look returns and some cannot. That ratio is
  the first thing to measure.
- A look returns 6 to 7 qualitative features (colour, shape, grain, condition, and class extras). Handling actions
  (pick up, scrape, smell, inspect an end) would add more, but he has used them once in 1,524 observations.

## 3. What this must not duplicate or break

- **object_permanence** keeps a belief about where a thing is and what state it is in. This plan asks a different
  question: on meeting a thing, is it one he has met before, and which one. The two meet at Phase 3 (a believed
  location becomes a prior for the match). Neither replaces the other.
- **object_epistemic_loop** attaches hypotheses to the last-looked object. If the match can be wrong, a hypothesis
  can attach to the wrong individual. Phase 2 must state what happens to that path before it ships.
- **The object ledger line (D-0475)** was ruled live by the founder. Phase 2 changes when it shows. That is a change
  to a protected, working system and needs its own ruling; nothing here touches it before then.
- **Layer 1 stays forbidden.** The matcher reads Layer 3 observations and his standpoint only. It never reads
  `causal_state`, `physical_state` or the world ID of the thing in front of him.

## 4. Laws that bind the design

1. **No readout, error through consequence (D-0434).** He is never told a match was right or wrong. If he mistakes
   one shell for another, he finds out only when something he expected of it fails.
2. **The world answers, never leads.** No hint that an object has moved or changed.
3. **Decoupled judge.** The scorer is the world ID, which he never sees. The matcher does not grade itself.
4. **Zero LLM in the matcher.** The spatial work already showed the hot model is at chance holding geometry; a
   deterministic decoder did the job. Same approach here.
5. **Additive only.** Phases 0 and 1 change nothing he reads.
6. **Frozen functions.** Any hook in the look path is one line calling a helper in its own module; `_think` and
   `_run_cycle_impl` do not grow.

## 5. Phases (every phase names its measure before it runs)

- **Phase 0 — Identifiability read. Offline, no code in Du, no ruling needed.** From the stored observations only:
  for each object with two or more looks, hold out the latest look and ask whether its features pick out the right
  individual among all observed objects of the same class (nearest match on feature agreement; ties count as
  ambiguous). Report top-1 accuracy, the ambiguous share, and accuracy per class, against a same-class random-pick
  null. Also report how stable one object's features are across its own looks, since the observation generator is
  lossy and may not repeat. **Result decides the plan's shape:** if looks alone identify most individuals, Phase 1
  uses looks; if not, the finding is that telling things apart needs handling, which is itself worth knowing before
  any camera work.
- **Phase 1 — Shadow matcher. Log only.** A helper module (`core/perceptual_identity.py`) is called once per
  tracked-object look. Input: the features of this look, the place, and his own earlier observations grouped as he
  could have grouped them. Output: `same as <his earlier encounter>` / `new to me` / `unsure`, with a score. One row
  per look to `data/perceptual_identity_shadow.jsonl` with the guess and the world truth. Nothing reaches a prompt.
  **Pre-registered measures after 14 Du-up days:** (a) at least 100 scored re-encounters; (b) accuracy on
  same-place re-encounters; (c) accuracy on re-encounters after a recorded move, reported separately, with the count
  stated even if it is small; (d) twin confusion rate; (e) zero writes to any Du-facing store.
- **Phase 2 — His match decides what he gets back. Needs a founder ruling.** The ledger line on a re-encounter is
  shown for the individual the matcher picked, not the one the registry knows. When the matcher says `unsure`, the
  look says the thing is like one he has seen and carries no ledger. When it says `new`, no ledger. He can now be
  wrong. **Gate to propose it:** Phase 1 accuracy on same-place re-encounters at or above an agreed floor, and a
  written answer for the hypothesis-attachment path (section 3). **Defeater to write into the ruling:** confident
  wrong matches above an agreed rate, or hypotheses piling onto wrong individuals.
- **Phase 3 — Change and absence.** Add the priors a mind would use: where he last believed the thing was (from the
  object_permanence ledger once it exists), how long ago, and how much a thing of that class weathers. Score the hard
  cases GPT listed: moved, weathered, long absence, unexpected place. Whether objects' look features actually change
  over time in the current world is **not verified** and is the first check of this phase.
- **Phase 4 — Other feature sources.** The matcher's input is a feature set, so a second source can feed it without
  redesign: the six-dimension sound vector already in `core/soundscape.py`, and later features extracted from a real
  image. This is the route by which a camera adds evidence about an individual thing without a sentence in between.
  Design only; nothing here is scheduled.

## 6. Open questions for the founder

1. May Du misidentify an object and carry the mistake until the world contradicts him (Phase 2)? This is the whole
   point of the plan, and it loosens a line the founder ruled live (D-0475).
2. If two things cannot be told apart by looking, should the world offer nothing more (he must handle them), or
   should looks get richer?
3. Should a confident match feel different to him from an unsure one in the wording of the look, or is the wording
   the same and only the ledger differs?

## 7. Not claimed

- Nothing here is built. No matcher exists.
- The twin and feature-stability numbers in section 2 are from one read of the live store on 2026-11-20, not a
  measured baseline; Phase 0 produces that.
- No claim that this resembles animal object recognition. It is a test of whether identity can be earned from
  evidence instead of supplied.

## Current State — verified 2026-12-24
- **2026-12-24** (F-7646): J-5331 interim read, no verdict (F-7646): 37 of 100 natural-class re-encounters scored. Name-blind 26/37 = 0.703, name-aware 33/37 = 0.892, same place 21/25 vs 25/25, after move 0/1, zero Du-store writes, place_source present on all 134 rows. The D-0926 3-point defeater cannot be read below 100. All 8 natural plant re-encounters are name-blind wrong (without plants: 26/29), with different plants agreeing fully on features; raise this at the 100 read, since plants count as natural in the Phase 2 gate. J-5331 gate now counts only scored natural re-encounters.

- **2026-11-30**: J-5280 built the Phase 1 shadow matcher core/perceptual_identity.py (F-6255): one try-wrapped call in world_substrate.describe_and_observe, rows to data/perceptual_identity_shadow.jsonl, restart-gated, not yet seen on live data; report via python -m core.perceptual_identity report
- **2026-11-21** (F-5375): Phase 1 shadow row schema (J-4596; rulings D-0926 score name-blind and name-aware separately, Phase 2 gate on the name-blind number for natural classes only; D-0951 identical items stay identical). One JSON row per tracked-object look in data/perceptual_identity_shadow.jsonl: ts, cycle, look_id, class, natural (bool: false for study_item, garden_item); world_truth_id (registry individual, scoring only, never an input); standpoint {place, place_source, prior_place_of_candidate}, where place is read from Du's own side at the moment of the look (the place his sensorium/state reports when it builds the look line) and place_source names that field (e.g. "du_state.place"), never reconstructed afterwards from the world ledger, the object's registry location or timestamps; if Du's place was not available at the look, place=null and place_source="missing" and the row is excluded from same-place measure (b); same_place_as_candidate and moved_since (bool, from world truth, scoring only); name_blind {guess: same_as:<earlier encounter id>|new|unsure, score, candidates_considered} using features, place and handling only; name_aware {guess, score, candidates_considered} also using the object name; name_blind_status: "scored" or "unmeasurable" (authored items whose features are identical, per D-0951 left identical, are reported unmeasurable name-blind and counted separately, not scored as 0%); correct_name_blind, correct_name_aware (null when unmeasurable); twin_confusion (guess landed on a feature-identical sibling); wrote_to_du_store (must be false, measure e). Reporting: measures (a)-(d) are computed separately for name_blind and name_aware; the Phase 2 gate reads name_blind accuracy on natural classes only; name_aware is reported alongside, authored items appear only as an unmeasurable count. D-0926 defeater check: name-blind vs name-aware within 3 points on natural classes after 100+ scored re-encounters.

- **2026-11-21** (F-5375): Phase 0b (J-4589, F-5375): place prior lifts held-out identification 0.558 to 0.635 strict (natural classes 0.763 to 0.868; authored study/garden items stay 0.000). The object name reaches every look line (sensorium.py 1511/1957/2721/4115) and is unique for all authored items, so name plus features gets 50/52 (51/52 with place). Phase 1 must score name-blind and name-aware separately and record place from Du's side; founder call opened on name use.
- **2026-11-21** (F-5354): Phase 0 read (J-4535): looks alone identify 56% strict / 66% tie-credited vs 18% null; natural classes (shell, plant, stone, kelp, driftwood) mostly identifiable, study_item (16) and garden_item return identical features so 0%. Features stable across looks (97% identical). Shapes Phase 1 and open question 2.

- Staged from T-0160. Evidence: F-5286 (light and smell live), F-5287 (module roles), F-5288 (object store counts,
  identity supplied by the registry). Phase 0 job filed at staging.
