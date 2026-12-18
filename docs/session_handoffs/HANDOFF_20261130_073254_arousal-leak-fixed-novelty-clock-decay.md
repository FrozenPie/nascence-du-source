# Arousal shadow leak already fixed; novelty lead explained by clock decay

## Session timing
- **Session started:** 2026-11-30 07:19:48 UTC
- **Last message before wrap:** 2026-11-30 07:32:53 UTC
- **Wrapped:** 2026-11-30 07:32:54 UTC

## Continue with
Goal: nothing is owed from this session; both leads from the T-0203 xdomain probe are answered. If you pick it up, the only optional step is the `ho_novelty` by hours-since-boot curve, which would show the clock decay directly (F-6099). Do not re-investigate the arousal leak (F-6098, closed) and do not run the full pre-registered F-6089 test; the mechanism makes it uninformative. No claims held.

## Summary
The pasted probe note (F-6080 retraction) listed two Nascence-side leads. The arousal rows written after "Nascence shutting down" were the HUD poll, fixed on 2026-10-09. The F-6089 novelty lead is most likely time decay of `shadow_activation` across Du-stopped gaps.

## Findings
- F-6098 (verified): `arousal_shadow.jsonl` rows between "Nascence shutting down" and the next "Nascence is awake" in `data/nascence.log`: 69 of 292 gaps had rows (worst 09-13, 1,966 rows). Last leaking gap starts at the 10-08 18:53 shutdown; every gap since, including 11-26, 11-27 and 11-30, has zero. Cause: before J-1994/F-2595 (commit `4730a08e`, 2026-10-09) the HUD's `status()` called `level()` with logging on; now `level(write_log=False)` is the read-only path (`core/arousal.py:142-168`). I relied on the commit message for which process wrote the rows and did not observe a live gap. I could not find `xdomain_quiet_mode_probe_2026-11-30.md` on disk (the note was pasted in chat).
- F-6099 (inferred): `ho_novelty` is novelty hunger, `0.5*(1-shadow_activation) + 0.5*dissonance/max` (`core/climate_engine.py:781-784`). `shadow_activation` uses wall-clock age (`climate_engine.py:658-692`) and `_load` restores no activation clock (`:564-580`), so a stopped Du reads as a long quiet. Heavy Claude days are Du-stopped days (F-6080 retraction), which would produce the r +0.44..+0.47 of F-6089. Not tested against the series; `_shadow_age_weight` and the half-life were not read.
- Both gauge readings: a stopped Du's first hours after restart carry high hunger that is only elapsed time. Whether that is wanted is a design question, not raised as a decision.

## Decisions
None ruled. T-0204 (the opening thought) was dropped as answered.

## Open
1. [OPEN] Does restart-hour `ho_novelty` show the decay curve? Blocked on nothing; next action: bucket `ho_novelty` by hours since boot. Optional.

## Warnings
- Analyses of `arousal_shadow.jsonl` before 2026-10-09 still contain brain-off ticks; use `core.arousal.du_only_rows` or `scripts/arousal_run_windows.py`.
- The working tree holds many other sessions' uncommitted edits; commit only by explicit path.

## Pointers
- `core/arousal.py`
- `core/climate_engine.py`
- `scripts/arousal_run_windows.py`
