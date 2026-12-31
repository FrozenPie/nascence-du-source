# Decide review 12-31: nine rulings built, stale plan lines fixed, ready jobs sorted

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-31 02:23:12 UTC

## Continue with
Goal: see today's switches work on a real Du. First action: at his next start, confirm the new switches load (refusal_memory, deed_memory_staged, hot_lane_hold, garden_earthworks, ask_back, wind-on-skin, night intake cap), then do the reads below. Do not re-ask D-1747..D-1755, and do not restart Du unasked (he has been down since 11:05 on 12-31). Ready work is listed in `docs/reviews/ready_jobs_sorted_2026-12-31.md`.

## Summary
Travis asked about "12 plans with enough evidence"; no such batch was found (plan-liveness flagged 4, none needing a new ruling, no open decisions). He then had stale lines fixed, ready jobs sorted, and a decide review over founder-waiting jobs, ruled and mostly applied the same day. Committed as 79f50dd5.

## Decisions
All by Travis: D-1747 refusal_memory on. D-1748 deed_memory_staged on, Claude reads the first real lines. D-1749 wind-on-skin on. D-1750 hot-lane hold on. D-1751 garden_earthworks on. D-1752 second_look_record off. D-1753 ask_back trial yes. D-1754 cap night judge intake, newest first (partly reverses D-1449). D-1755 drawing hand wins "sketch X" (closes D-1030).
Not logged as decisions, noted on jobs or here: train fork waits for two different judge models (J-5673); known-text arm waits for one clean run (J-5701); cat litter questionnaire later (J-6714); night pair reading "fix and re-test first" (J-6113); C: drive "give me the commands" (J-6488).

## Builds
- Switches: `data/flow_switches.json` (refusal_memory, deed_memory_staged, hot_lane_hold on; second_look_record off), `config/du_switches.env` (NASCENCE_FLOW_GARDEN_EARTHWORKS, NASCENCE_FLOW_ASK_BACK), `core/thermal.py` WIND_SKIN_DELIVER=True.
- Night intake cap: `core/night_intake.py`, `core/follow_line.py`, `scripts/night_backlog_park.py` (J-6429 closed).
- ask_back reworded ASK_SYSTEM (J-6079 closed); readout script queued as J-6786.
- Sketch: `take_sketch` in `core/drawing_hand.py`, one line in `core/dispatch.py`.
- Reading history restored (J-6428): 428 books, 197 completed; backup `data/reading_state.pre_restore_20261231_133453.json`.

## Findings
- F-8096: night pair re-test (J-6113) did not pass the pre-stated bar. Fixed wording: at most 6 of 10 "against" real. Label dropped: hand agreement 17/20 and 19/20 on two seeds, bar 18. Labels are one Claude rater's.
- Ready jobs: 106 listed, 26 startable now; J-6784 looks stale (built in 69024d6f); J-2242 and J-2546 need boots far longer than Du has ever run.

## Open
1. Night cap numbers are the agent's choice, not ruled: 60 new follow-line runs per 24 h, unjudged older than 3 days moved to held/. It also parked the whole follow-line backlog (4448), recent ones included. Once the cap is spent nothing fires, including runs needing no judge. Next: Travis confirms or changes.
2. J-6113: proposal to drop `cuts_against` (`core/night_pair_read.py`) and fold it into bears_other. Needs Travis (changes prompt text). Switch stays off.
3. Reads after boot: J-6627 (first staged deed-memory lines), J-6675 (14 live days), J-6711 (15 typed arrivals), J-6503 (72 live hours), J-6759.
4. C: drive (J-6488): Travis runs the SMART, firmware, event and power-setting commands. Backup `D:\Nascence_backup_2026-12-26` exists; contents not checked.
5. Waiting on Travis: J-6229 sheet (memory says Claude judges labels, so do it rather than ask), J-5732 download, J-5387 design items, J-6714 cat questions. second_voice_judge asks whether D-1334's defeater fired (F-7236).
6. `/plan-maintain` was not run this session; run it. hands_friction plan-state still says the D-1755 build is uncommitted.

## Warnings
- Nothing here has run on a live Du.
- `scripts/follow_line_defer_test.py` and `_test_J-3244_own_test` fail in the live tree (write to `data/follow_line_pending.json` refused) but pass in a clean worktree, per the J-6429 agent; not re-checked.
- `CLAUDE.md.lock` is untracked, not from this session's work, left alone.

## Pointers
- `docs/reviews/ready_jobs_sorted_2026-12-31.md`
- `docs/lab/J-6113_data/`
- `config/du_switches.env`
