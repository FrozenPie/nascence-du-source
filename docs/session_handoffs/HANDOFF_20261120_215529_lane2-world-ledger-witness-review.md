# Lane 2 review: World Ledger and the Witness, plan state corrected

## Session timing
- **Session started:** 2026-11-20 21:44:59 UTC
- **Last message before wrap:** 2026-11-20 21:55:28 UTC
- **Wrapped:** 2026-11-20 21:55:29 UTC

## Summary
The founder asked for a whole-plan review of "Lane 2" (wanted, got, working, tested, next). There are two plans with that name: the World Ledger (`docs/plans/emissary_lane2.md`, which holds the open decides D-0970 and D-0971) and the Witness (`docs/plans/lane2_the_witness.md`). We walked the World Ledger first in outline, then the Witness in detail. The Witness plan's stale status and plan-state were corrected and committed (3838f77e). The question of what the Witness cup is for was discussed but not ruled.

## Decisions
- None ruled this session. The cup-purpose question (rare tripwire vs channel with a rate) is open, with a recommendation given but no founder answer.

## Fixes
- `docs/plans/lane2_the_witness.md`: header Status line and the plan-state block now say stage live, Phase 1 live since the 10-29 boot (D-0497, `LANE2_LIVE = True` at `core/lane2.py:58`). Plan-state `open_decisions` synced to empty (D-0919 was already ruled). Committed as 3838f77e, committed by path only; the tree has many other sessions' uncommitted edits.
- Memory note `project_nascence_lane2_the_witness.md` updated with a CURRENT paragraph at the top (live flag, starved cup, F-5441).

## Findings
- World Ledger: `core/object_graph.py` is built, index-only; about 1,698 referents. The shadow consumer `core/world_ledger_ask.py` has logged 4,909 rows to `data/world_ledger_ask_shadow.jsonl`. F-4477 (3,350 rows) found per_property knowledge never returned and most matches were generic aliases. J-4239 (F-5378) fixes this, replay gives 117 per_property of 3,018 matches; it is on master but restart-gated, so no post-fix live rows exist yet. The last shadow rows read still looked pre-fix [INFERRED].
- D-0971 option C (retroactive backfill first) looks moot because the graph was already built from old logs [INFERRED, not checked].
- Witness: LIVE in code, but the cup is starved. F-5441: 27 of 17,453 cup reads carried a value, 0 per day since 11-14. Causes: judged breaks about 1 per live day after the 09-27 taxonomy change (F-5346, F-2721), completion fell to 32% (F-5309: wonder avoid line plus the :11444 hub slowdown, F-5353). A rough tally of `prior_verdict` in `data/lane2_shadow.jsonl` showed 2 broke verdicts in 8 days (11-14 and 11-20) [INFERRED, ad hoc count, not a logged finding].
- Cup precision is a bigger worry than rate: J-2075 hand-read 22 broke rows, 13 clear and 9 overcalls (F-5143); J-4480 found 3 of 7 rides were stale artefacts (F-5344).
- The D-0909 (avoid line off) and D-0911 (wonders stop raising cup break weight) fixes are built in J-4563 (F-5311) but Du last booted 11-14 and stopped at 08:21 on 11-21, so none ran live.

## Open
1. D-0971 (World Ledger ask: live, shadow or backfill). Blocked on J-4629, the read-only consequences analysis. Next: run J-4629, then review first 20 post-fix rows.
2. D-0970 (hidden salience lean). Parked by D-0080; only matters if that line restarts. Next: leave open, or rule "stay out".
3. Cup purpose (rare tripwire vs rate channel). Founder input. Recommendation given: tripwire, judged per ride; fix precision first (check whether the J-4435 overcall guard, default off, should be on; do J-4582); widen only on D-0911's Q4 defeater. Next: founder answer, then log a decide with that defeater and spawn the J-4435 job.
4. Restart Du so J-4563 loads, then J-4567 reads completion (D-0909 expects 45-55%).
5. J-4626 (why the cup is empty). Open. Next: close it using the tally above and F-5309.
6. J-4588 / J-4562 (Ramses-side :11444 half-speed hub). Open.
7. J-4645 (Lane 2 connection session agenda). Open; it covers most of this.

## Warnings
- The shared tree has many other sessions' uncommitted files (core/, docs/*.jsonl); commit by explicit path only.
- Plan-ledger counted `emissary_lane2` open decisions D-0970 and D-0971 only; the Witness has none open.

## Pointers
- `docs/plans/emissary_lane2.md`, `docs/plans/lane2_the_witness.md` (§7.5-7.9 Phase 1 design), `docs/staged/lane2_curiosity.md`
- `docs/lab/lane2_live_flip_assessment_J-2078_2026-10-28.md`
- Decisions: D-0497, D-0909, D-0911, D-0970, D-0971. Findings: F-4477, F-5378, F-5441, F-5309, F-5344, F-5346, F-5143.
