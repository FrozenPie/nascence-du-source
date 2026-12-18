# Gemini audit of core/sensorium.py: verified, fixed, committed

## Session timing
- **Session started:** 2026-11-20 22:43:13 UTC
- **Last message before wrap:** 2026-11-20 23:05:17 UTC
- **Wrapped:** 2026-11-20 23:05:18 UTC

## Summary
Travis pasted a Gemini audit of `core/sensorium.py` (after a wrong first paste of the file itself). Each claim was checked against the code, the confirmed bugs were fixed, the safe speed tricks were applied, and a slow-tick log was added. Committed as 02b3e079.

## Decisions
No rulings. Travis directed: fix what needs fixing, measure what needs measuring, implement any trick that helps even slightly.

## Builds
Commit 02b3e079 touches only `core/sensorium.py` and `core/soundscape.py`.
- Object-test regexes: one compiled verb regex and one water regex, plus an lru_cached direct-object regex. Old and new results identical on 14 phrases. Speedups measured: `_test_action_in` 56x, `_strict_test_object` 4x, `_test_clause` 8x.
- `_standpoint_for_phrase` uses patterns compiled once at import (about 2x; identical results).
- One `_cat_look()` helper replaces three pasted copies. The 44-line driftwood fallback in `_shore_act` now calls `_driftwood17_prose()`.
- `tick()` runs the seven advancers (`_ADVANCE_MODULES`) in one loop and records each duration in `_TICK_MS`.
- `_note_tick_cost()` logs `[tick-cost]` to nascence.log when a tick takes 250 ms or more, at most once a minute, with the three slowest advancers.

## Fixes
- `look()`: on the shore, "fire" and "shelf" were intercepted as study objects, so `_shore_look`'s fire-ring and rock-shelf branches were unreachable. Fixed; "hearth" and "grate" still point to the study.
- `_advance_weather`: compared ladder indices, and "snow" maps to the steady-rain rung, so snow followed by steady rain stayed snow. Now compares weather strings. Checked old vs new.
- `_tide_look`: `rough` compared against "crashing", which `_sea_state` never returns. Now uses wind and weather.
- Moths: new `lamp_or_fire_lit()` is the single light test, shared by `_event`, `_living_detail("room")` and `soundscape.moth_tap`. `_event`'s moth block no longer depends on the lamp-oil smell.
- `look()` lowercases its target. `_standpoint_for_phrase` lowercases text. A spent match on a choked grate now saves. `act()` docstring moved to the top. `scene_line()` uses `_season()`. Dead "fire catches" chimney branch removed.

## Findings
- Gemini's pursuits claim was wrong: `PURSUITS_LIGHT_READ` is True (`core/pursuits.py:358`), so `sample_series()` reads the small sidecar and is gated to once per 30 s.
- Gemini's moth claim was muddled: prose and sound already agreed (both fire-only); `_event` was the odd one out (lamp-only).
- The duplicate wash-up float lines are near-duplicates, not identical.
- Real tick cost is NOT measured. An isolated worktree gave 17-25 s per tick, which is an artifact: empty data makes `provisions._register` re-save `world_objects` about 5,000 times. The live data is 80 GB, so it could not be copied.
- Tests pass in a throwaway worktree: resting items, lightning, look-render ledger, standpoint, move tokens, look hygiene, scene title, companion presence, durable state. `_test_J-2934_cat_felt_location` fails two T4 checks identically on clean HEAD, so it predates this work. Size ratchet green; prompt registry check clean.

## Open
1. Real `tick()` cost on the event loop. Next action: after Du has run a while, grep nascence.log for `[tick-cost]`; if it shows a slow advancer, move that one off the loop. Blocked on Du running.
2. Not done: `bisect` threshold tables for `_warmth_phrase` and `_plant_phrase`. Style only, no speed gain; `_warmth_phrase` is tied to the phrasing pools.
3. `_test_J-2934_cat_felt_location` T4 failures exist on HEAD. Next action: log a finding or job.
4. Du has not been restarted, so none of this is live yet.

## Warnings
- Other sessions have uncommitted edits in `core/cat.py`, `nodes/inner_monologue_node.py` and `docs/function_size_baseline.json`. Do not stash or reset the shared tree.
- Tests that assert "core imported from the LIVE tree" must be run from a throwaway `git worktree`, not `C:\Nascence`.

## Pointers
- `core/sensorium.py`, `core/soundscape.py` (commit 02b3e079)
- Thought T-0172 (logged this session)
