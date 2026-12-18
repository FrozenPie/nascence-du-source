# Lab consolidation: battery runner built, first judge-replay wave run

## Session timing
- **Session started:** 2026-11-21 02:14:07 UTC
- **Last message before wrap:** 2026-11-21 03:51:45 UTC
- **Wrapped:** 2026-11-21 03:51:47 UTC

## Summary
Travis asked whether the ~85 piled-up open LAB jobs could be consolidated into one big lab. I built a manifest-driven runner (`scripts/lab_battery.py`) for judge-panel replay labs, ran its first three cells on the real hubs, then dispatched wave 1 of the job-run skill (3 agents, 5 existing lab jobs). Three jobs closed (J-4114, J-4146, J-4117); J-4110 and J-4131 stay open.

## Builds
- `scripts/lab_battery.py` plus `docs/lab/battery/manifest.json` and `docs/lab/battery/README.md`. The runner groups cells by hub, caches every call by hash under `data/_lab/battery_cache/`, resumes, refuses Ramses unless the manifest allows it, and writes `data/_lab/battery_runs/<run>.json`. It only POSTs to hubs; it never imports core or touches the DB. Verified against a mock hub (rerun made 0 new calls), then on the real hubs: 100 calls, 0 errors. Not committed.
- The manifest holds 4 cells for P-0104 / J-3128 / J-3558 (main and held-out sets on hubs 11439 and 11440). Nothing else is migrated. The README lists, from job titles only, which other jobs probably fit (about 25 judge replays), which do not (substrate labs J-4650..J-4653, jsondu J-4742, drawing hand J-4725/J-4730, timing jobs, T4 labs J-4364/J-4365), and the gated ones.

## Findings
- F-5535 (verified): the P-0104 draft prompt (`docs/lab/P-0104/draft_no_named_phrases_J-4505.txt`) passes the J-3128 bar on neither hub on held-out data. Hub 11439: main SPEC 9/10, STOCK 0/10 (pass); held-out SPEC 5/10, STOCK 0/20 (fail, too strict). Hub 11440: STOCK 5/10 main and 16/20 held-out (fail, too lenient). Evidence: `data/_lab/battery_runs/20261121_152104.json` and `20261121_153310.json`.
- F-5536 / F-5537 (inferred): rejected held-out SPEC entries partly look like label noise, but re-reading all 10 showed only HO_SPEC32 is clearly a miss; labels are noisy in both directions, so relabelling would not rescue a pass. I read these knowing the verdicts (not blind) and only the first 520 characters of each entry.
- Wave 1, reported by agents and not independently re-checked by me: F-5538 (J-4114: gemma judge agreement 0.542 vs 0.7 bar, kappa 0.0, 24 windows, read-back stays off); F-5548 (J-4110: no judge variant clearly beats word-overlap AUC 0.951; gemma V0 combined 0.979 but held-out gain only +0.017); F-5539 (J-4131: mixtral calibration needs about 8 h serial, 17 rows done); F-5550 (J-4146: mixtral order effect small, no station significant, command-r7b live only at `core/sitting.py:186,261`); F-5551 (J-4117: mixtral is the only discriminating judge, label swap barely matters).

## Open
1. J-4110 (open, released): yi:34b V0 arm not run because hub 11442 timed out twice. Next: `python docs/lab/J-3465_run.py http://127.0.0.1:11442 yi V0` once :11442 answers.
2. J-4875 (needs_input, filed by the J-4110 agent): Travis labels a blind 20-item subset of the J-3465 control.
3. J-4131 (open): mixtral calibration. The agent suggests either an overnight run or a cut-down design (qloss and invent arms in blind order only, about 130 calls). Script `scripts/lab_judge_calibration_J-3411.py run mixtral 2 0` is resumable. Needs a founder call on which.
4. About 75 lab jobs untouched. Next: read each briefing before migrating it to a battery cell; the README mapping is from titles only. Seven "Run J-XXXX now (Ramses free)" duplicates (J-4322..J-4324, J-4326..J-4329) are close-out candidates once their target jobs are checked.
5. [OPEN] P-0104 draft prompt: needs a blind relabel of the held-out SPEC set (or a new held-out set) before the bar means anything.

## Warnings
- I overwrote the tracked file `scripts/lab_sweep.py` (a disk-reclaim script) early on, then restored it from HEAD; `git diff` showed no content change. My runner is `lab_battery.py`; do not confuse them.
- The J-4114 agent reported `data/nascence.db` as 0 bytes before and after its run (possibly a stub in this tree); the J-4110 and mixtral agents did not run a live-DB check. Not independently verified.
- Uncommitted new files: `scripts/lab_battery.py`, `docs/lab/battery/`, `scripts/lab_j3719_ramses_run_J-4146.py`, `docs/lab/J-4117_replay_mixtral.py`. Nothing was committed this session.
- Usage when wrapped: 5-hour window 65% used with about 41 min left, weekly 76% (Fable 83%); plan wave 2 for a fresh session.
- Hub 11442 was unresponsive; Ramses :11438 answered at 1-40 s per call.

## Pointers
- `scripts/lab_battery.py`, `docs/lab/battery/manifest.json`, `docs/lab/battery/README.md`
- Thought T-0179 (the original question). Job queue: `job_queue.py list --lab`
- `C:\Users\USER\.claude\skills\job-queue\lab_env.py` (isolation harness; `import core` before it)
