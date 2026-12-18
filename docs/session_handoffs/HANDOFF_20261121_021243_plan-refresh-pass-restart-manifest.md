# Plan refresh pass: 13 old plans checked against code, two flags fixed, a restart-manifest plan staged

## Session timing
- **Session started:** 2026-11-21 01:24:50 UTC
- **Last message before wrap:** 2026-11-21 02:12:42 UTC
- **Wrapped:** 2026-11-21 02:12:43 UTC

## Summary
The founder walked the old plan folder one plan at a time and asked whether each was stale or done. I checked each doc against the code, the ledgers and the live data files, refreshed the State sections, shipped five plans, filed follow-ups, and fixed two real gaps along the way (a shadow flag that was never on, and an unaddressed night-prompt defeater). Everything is committed in `39962dfe`. Several code changes take effect only at Du's next restart.

## Decisions
- D-0995 (travis, 2026-11-21): build graduation trigger 2 (repeated look) for `item_and_population_factories` SHADOW-ONLY, excluding tended garden objects, with a named reader. Job J-4739 filed.
- D-0997 (travis): rotate the night-thought opening form (option C). Implemented by setting `NIGHT_PROMPT_VERSION = 4` in `core/night_mind.py`.
- D-0998 (travis): the pending-restart manifest runs on every `/plan-maintain` pass; an ORPHANED flag only prints, no auto-filed job; the last `Identity loaded` line in `data/nascence.log` is the boot line.
- Two founder rulings given in chat without a decision id: mark `actions_expansion` shipped (Tier 2/3 low use accepted), and mark `garden_upgrade` shipped ("as long as the ability is there that is fine; if he chooses not to do it, that is up to Du").

## Builds
- `core/reply_discharge_shadow.py`: `REPLY_DISCHARGE_SHADOW = True`. The log `data/logs/reply_discharge_shadow.jsonl` never existed because the flag was False and nothing owned flipping it (F-5524). Test `scripts/_test_reply_discharge_shadow_j2530.py` updated (default-on asserted, flag-off path set explicitly) and passes. Restart-gated; not yet seen writing a row.
- `core/night_mind.py`: `NIGHT_PROMPT_VERSION` 3 to 4 (V4 existed since J-4316, was off) plus 8 non-nouns added to `_NOT_NOUN` (exact, forgot, impossible, invisible, inward, together, lifts, floats). `scripts/test_night_mind.py` PASS, `prompt_registry.py check` green, `function_size_ratchet.py check` green, P-0023 marked stale. Restart-gated.
- Staged plan `docs/staged/pending_restart_manifest.md` (from I-0197, design only, nothing built).

## Fixes
- Plan docs refreshed (State sections, Status line, `plan-state` block, one ledger note each): `transport_manager`, `item_and_population_factories`, `investigation_deepening`, `wood_upgrade`, `error_pathway`, `sleep_dream_redesign` (also compacted under the size cap with `plan-compact --fold-bullets`, history in `docs/plan_history/sleep_dream_redesign.md`), `factory_candidates_from_history`, `world_store_write_fence`.
- Marked `stage: shipped`: `actions_expansion`, `shore_creatures`, `shore_upgrade`, `garden_upgrade`, `wood_creatures`.

## Findings
- F-5524: the reply-discharge log was missing because of the off flag with no owner; J-2577's read could never accrue rows.
- F-5525 (J-3352 read, done): night-mind V3 cut word reuse from 21% to 8% (404 thoughts, 68 sleeps, 0 failures) but 47% still open with "A ", over the 40% bar and flat across the run, so D-0997 was ruled.
- F-5527: the live-DB write fence (D-0353 stage 2, `_FENCE_MODE = "enforce"`) has fired for real 4 times, refusing INSERTs from `scripts/_test_J2988_drill_graders.py` and `scripts/_test_J3357_wave_d_imn_edits.py` via `core/activity_memory.py:102`. The fence works; those scripts leak. J-4745 spawned.
- `item_and_population_factories`: the "presence/count good is missing" claim was stale. `core/life.py` has 308 population rows with count bands; only the repeated-look trigger is unbuilt.
- `actions_expansion` usage over about 91 days of `data/hands_trace.jsonl`: cat 60, fire 52, dig 5, feed_birds 1, climb_tree 3, express 1. Tier 3's discharge effect is unmeasurable at that rate. [INFERRED] low use is the willed-deed gate working, not a defect.
- The staleness pattern: prose Status and State sections lag the ledgers, gates have no owner, built-but-not-live items are listed nowhere. Measured at wrap: 94 commits touching `core/` or `nodes/` since the last boot (2026-11-20 12:18), 589 findings saying "restart-gated", 173 open jobs mentioning a restart. Ideas I-0197 (promoted to the manifest plan) and I-0198 (derive State sections from ledgers) filed.

## Open
1. Restart Du, then confirm `data/logs/reply_discharge_shadow.jsonl` appears and grows; J-2577 reads it at 40 rows. Next action: founder restart.
2. After the restart, read 14 sleeps of `prompt_v` 4 night thoughts against D-0997's defeater (more than 40% still open with "A "). No job filed for this read yet. Next action: spawn it, gated on `data/night_mind_shadow.jsonl` rows with `prompt_v` 4.
3. J-4511: flip `FALLEN_TREE_CONSEQUENCE` in `core/locomotion.py` at the next restart (founder go 2026-11-20), then a 14-live-day read. `wood_upgrade` stays live until then.
4. J-4739: build the repeated-look trigger shadow-only (D-0995). Ready.
5. J-4745: isolate the two test scripts that hit the enforce fence (F-5527). Ready.
6. D-0998 is ruled; the manifest Phase 0 script (`scripts/pending_restart_manifest.py`) is not built. Next action: file the build job.
7. Gated reads still waiting on the world, not on us: J-3920 (shore dig use, 720 live hours), J-2488 (first thunderstorm's lightning rows, 0 so far), J-4736 (garden cause bindings, 1 binding exists), J-3923 (investigation_deepening P2, 2 of 10 rows). J-2603 overlaps J-3923's gate file and may be redundant.
8. No wood dig-use read job exists (J-3920 is shore only). Founder call whether to file a wood twin.
9. [OPEN] I did not verify: wood or shore species biology against a reference; the D-0343 and D-0455 defeaters (not re-measured); the `guard_path()` raise firing inside a live Du boot; the seed tin's current location since 10-15.
10. Plans I did not touch: the old plan folder has more plans than the 13 handled here, and I did not check what remains.

## Warnings
- Two code changes (`core/reply_discharge_shadow.py`, `core/night_mind.py`) are on master but not live; Du is running the pre-change code until it restarts.
- The commit also carries other sessions' appends in the shared ledger `.jsonl` files (decisions, findings, ideas, job_queue, plan_snapshots, prompt_registry, session_events, skill_suggestions), as the previous commit f4cc211e did. Other sessions' uncommitted `core/` edits and `.lock` files were left out on purpose.
- Several tool calls (`plan_state.py` set/note/lint) ran without `--session`, so they are missing from the rollup above.
- `transport_manager.md` had already been committed by another session (`9113ec5a`) with my edits included, so it is not in `39962dfe`.

## Pointers
- Commit `39962dfe`.
- `docs/staged/pending_restart_manifest.md` and decision D-0998.
- `docs/reviews/transport_reader_design_2026-11-18.md` (the nudge reader behind the `transport_manager` refresh).
- `plan_ledger.py <slug>` for any plan's derived history; `plan_state.py lint --all` for drift.
