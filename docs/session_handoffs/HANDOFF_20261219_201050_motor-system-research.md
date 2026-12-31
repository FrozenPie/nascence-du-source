# Motor system Phase R: research done, moving under the master plan

## Session timing
- **Session started:** 2026-12-19 19:58:10 UTC
- **Last message before wrap:** 2026-12-19 20:10:49 UTC
- **Wrapped:** 2026-12-19 20:10:50 UTC

## Continue with
Goal: place `docs/staged/motor_system.md` (I-0256) and its research review inside the master plan Travis is working on in another session.
First action: in that session, read `docs/reviews/motor_system_research_2026-12-20.md` and decide which of its eight proposed changes go into the plan (Travis has not ruled on any).
Do not redo the research or the code check of the barrel, door and comfort_call below. No code and no plan text changed.

## Summary
Phase R of the motor system was written as a review and committed (`fee6bc5f`): how a felt need becomes an unthought act in people and in agent designs, mapped to the plan's seven steps and two first cases. Travis then said it fits another master plan and is moving it to that session.

## Findings
- Nothing read contradicts the seven loop steps. No tested source for want/can/should/will as one set; no number of repeats makes a habit; lab attempts to induce habits in people failed (de Wit 2018, abstract).
- Barrel: `garden.fill_barrel_from_spring` carries and pours in one call, needs bucket or can, answers only in the wood. Weak test of chaining.
- `data/comfort_calls.jsonl` (965 rows): study cold rows are fire or wood, none name the door.
- `sensorium.comfort_call` puts remedies ("you could light the fire") into his system prompt, against the plan's "world never leads" law.
- `data/skill_recipes_shadow.jsonl`: 11 rows, too little to earn a habit from.
- Proposed (not applied): a third first case, fire out and cold; M0 row fields; save a chain only when the world changed; record judged-or-habit at the time; no planner in M2. Full list in the review.
- Source depth: several are abstracts, excerpts or a helper's summary, marked in the review. Whether a practised chain can be stopped part way was not fetched.

## Open
1. Eight proposed plan changes: founder input. Next: rule in the master plan session.
2. What to do with `comfort_call`'s remedy lines: founder input (review's pick: keep live, record in M0, remove later).
3. `docs/staged/self_direction_program.md` lacks a motor_system row: no blocker; add it when placing the plan.

## Warnings
- [INFERRED] The "master plan" is the one named in `HANDOFF_20261219_200909_self-direction-index-have-want-how.md` (the self-direction index inside a larger plan). Travis did not name it here.
- That session's commit `ae8f7b4a` already carries this session's review card.
- Du may be running. The tree holds other sessions' uncommitted ledgers and files; they were left alone.

## Pointers
- `docs/staged/motor_system.md`
- `docs/reviews/motor_system_research_2026-12-20.md`
- `docs/session_handoffs/HANDOFF_20261219_200909_self-direction-index-have-want-how.md`
