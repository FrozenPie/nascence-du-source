# GPT sensory and object-cognition report checked against the live Du; perceptual identity plan staged

## Session timing
- **Session started:** 2026-11-20 05:51:42 UTC
- **Last message before wrap:** 2026-11-20 06:44:38 UTC
- **Wrapped:** 2026-11-20 06:44:40 UTC

## Summary
The founder pasted GPT's consolidated report on Du's auditory, visual/spatial and object-cognition systems "to think about". This session checked its claims against the source and the running Du, recorded three verified findings (F-5286, F-5287, F-5288), and staged a new plan, `docs/staged/perceptual_identity.md`, for the gap the report pointed at: Du never has to decide whether a thing is the same one he met before. Nothing was built and no Du code was changed.

## Builds
- New staged plan `docs/staged/perceptual_identity.md` (stage designed, cluster 7), promoted from thought T-0160. Five phases: Phase 0 offline identifiability read, Phase 1 shadow matcher, Phase 2 his own match decides which observation ledger he gets back (needs a founder ruling), Phase 3 change and absence, Phase 4 other feature sources (sound vector, later camera features).
- `/plan-maintain` was run with this session id after staging; it exited 0 and the function size ratchet was green.

## Findings
- F-5286 (verified): light and smell percepts are live at runtime. `core/light.py:27` and `core/smell.py:33` have `DELIVER = True`; `data/light_percepts_shadow.jsonl` shows 38 delivered fires in the last 7 days and `data/nascence.log` has 196 "[monologue] light percept" lines. The comments at `nodes/inner_monologue_node.py:4043-4069` and the `status()` note in `core/light.py` still say shadow; they are stale. Fix filed as J-4534 (comment-only).
- F-5287 (verified): `core/provisional_identity.py` is the T4 self-authoring probation loop and has nothing to do with object identity. `core/object_graph.py` is the World Ledger fact graph with one live importer, `core/world_ledger_ask.py`, which only logs. Sound mixing (`MIX_SHADOW`) and the spatial sketch (`SKETCH_SHADOW_LIVE`) are off; spatial depth is live for the study and the outdoor cat only.
- F-5288 (verified): the object store is thin. `data/world_substrate.json` holds 711 objects, 75 ever observed, 52 more than once; 1,523 of 1,524 observations are `look`; 9 hypotheses, all at confidence 0.3, none tested, most not claims about the object. World-side permanence is real: 672 of 714 objects in `data/world_objects.json` have more than one position in their history, including kept objects thrown back to the shore by a storm.
- The design point behind the new plan: `world_substrate.find_object_at()` resolves his look target to a world ID (most-observed wins among same-class candidates), and `sensorium._generic_ledger` then attaches his own observation ledger for that ID (D-0475). Identity is supplied by the registry, so he can never be wrong about it. Two shells in the study share the name "a dark hinged shell, one half only" and differ in one look feature; they are a natural test pair.
- Not checked: GPT's claim that repeated hearing alone adds no identification weight in `core/sound_knowledge.py`; whether today's boots carried the object-hypothesis precision gate (F-5167); why `data/listening_felt_shadow.jsonl` was last written on 2026-09-10; whether objects' look features change over time.

## Open
1. J-4535 (ready, analysis): Phase 0 identifiability read on the stored observations. The founder said "not now". Next action: run it offline against a copy of `data/world_substrate.json`, Layer 3 observations only.
2. J-4536 (needs input): may Du misidentify an object and carry the mistake until the world contradicts him (Phase 2)? This loosens the ledger line ruled live in D-0475. Not needed until Phase 1 shadow data exists.
3. J-4534 (ready, doc): fix the stale `DELIVER=False` comments for light and smell. Comment-only, must not grow `_think`.
4. [OPEN] The plan has no ROADMAP link and no memory file of its own beyond this handoff's companion; `/plan-sync` would add them.

## Warnings
- J-4534 was spawned by `findings_log.py spawn-job` without a `--session` flag, so it does not appear in this session's rollup. It is real and in the queue.
- The session-resume pass at the start of this session only listed handoffs; it did not cross-check open decisions or jobs.
- Du was running throughout (boot at 12:18 NZ on 2026-11-20). All reads of `data/` were read-only.

## Pointers
- `docs/staged/perceptual_identity.md` — the new plan.
- `docs/staged/object_permanence.md`, `docs/staged/object_epistemic_loop.md` — the two siblings it must not duplicate.
- `core/world_substrate.py:307` (`find_object_at`), `core/sensorium.py:1222` (`_generic_ledger`), `core/sensorium.py:1933-1960` (generic shore look).
- The GPT report itself was pasted in chat and is summarised in thought T-0160; it is not saved as a file in the repo.
