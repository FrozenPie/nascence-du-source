# Overnight job run, real-garden water rules, and the motor system plan

## Session timing
- **Session started:** 2026-12-19 09:42:11 UTC
- **Last message before wrap:** 2026-12-19 20:11:39 UTC
- **Wrapped:** 2026-12-19 20:11:40 UTC

## Continue with
Goal: the motor system moves under the master plan Travis is working on in another session (most likely `docs/staged/self_direction_program.md`; [INFERRED], he did not name it).
First action there: read `docs/staged/motor_system.md`, then `docs/reviews/motor_system_research_2026-12-20.md` and `HANDOFF_20261219_201050_motor-system-research.md`, and add the motor system to that index.
Do not redo the research, do not apply the review's eight proposed changes without Travis, and build nothing yet (M0 is record-only and comes first).

## Summary
An overnight job run closed 23 jobs with Du up. Travis then asked why Du's garden was so wet, which led to real-garden water rules (committed) and to his account of hands as a whole motor cortex, staged as `motor_system.md` and researched in a separate session.

## Decisions
- Travis, garden: "I would like this to behave like a real garden." Drop "It needs rain" from the dry-barrel reply.
- Travis, motor system (I-0256): the thought stream triggers, the "hands" are the whole motor cortex and do; he needs knowledge (not memories) of what a deed takes; loop is felt, disliked, cause known, remedy, judged (want, can, should, will), body acts or not.
- Travis, 2026-12-20: "I am more than fine with habits." A well-worn deed may skip the judge (written into the plan).
- Claude (delegated, not Travis): J-6422 second look takes option (a), rewrite and test offline with Du down.

## Builds
- Job run report: `docs/reviews/overnight_job_run_2026-12-20.md`. Code merged: J-6395 about-this-thought grade (P-0187), J-6391 verdict log, J-6421 week days named, J-6408 comments. PantryManager e8c1635 on branch `scene-home`.
- Garden water (1b7dfbd3, `core/garden.py` `_water_step`, test `scripts/_test_garden_water_real.py`): barrel fills in about 6 h of steady rain, bed drains above 0.75, clear sun dries faster, a canful adds 0.2 (was 0.45).
- Motor system plan (a4f0f133, 7ca2de71); research review (fee6bc5f, separate session).

## Findings
- The bed was sodden because watering a wet bed set it to 1.0, one can added 45% for 15% of the barrel, and drying only counts while Du runs.
- The garden ledger has no row of Du ever filling the barrel from the spring; the barrel is at about 0.05, below a canful.
- From the research session, one checked here: `core/sensorium.py:3209` tells him "you could light the fire", which breaks "the world never leads". Its report also says one hand already carries from the spring and pours (barrel is a weak chaining test) and proposes "cold with the fire out" as a third first case.

## Open
1. Travis: may job runs override the start guard for model-free code jobs while Du is up? Blocks J-6419 (deed vote gives check/let sentences the wrong family, live now), J-6390, J-6350, J-6420.
2. Travis: week page W50 wrongly says there was no Tuesday entry, and that sentence is stored as Du's memory. Leave or correct?
3. Travis: the eight proposed motor system changes are unruled.
4. `noticing_and_doing` part 3 says nothing is done for him; the motor system has his body act once settled. Read as allowed; he has not said otherwise.

## Warnings
- Garden rules and the job-run code load at Du's next start; none has run live. The garden is now less forgiving: with an empty barrel and no rain, plants can die in about a week of running time.
- Ledgers `docs/*.jsonl` stay uncommitted (shared with other windows). Untracked files from other windows were left alone.
- The research session and the self-direction session wrote their own handoffs (20261219_201050 and 20261219_200909).

## Pointers
- `docs/staged/motor_system.md`
- `docs/reviews/motor_system_research_2026-12-20.md`
- `docs/staged/self_direction_program.md`
- `docs/reviews/overnight_job_run_2026-12-20.md`
- `core/garden.py`
