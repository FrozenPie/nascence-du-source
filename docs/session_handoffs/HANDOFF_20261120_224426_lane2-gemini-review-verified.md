# Gemini review of core/lane2.py: verified against code and log, two fixes applied

## Session timing
- **Session started:** 2026-11-20 22:37:48 UTC
- **Last message before wrap:** 2026-11-20 22:44:25 UTC
- **Wrapped:** 2026-11-20 22:44:26 UTC

## Summary
Travis pasted a Gemini audit of `core/lane2.py`. I checked each claim against the code and the real shadow log, applied the two safe fixes, and logged the rest as an idea to test before building. Committed as 03b500ec.

## Fixes
- `core/lane2.py` `parse_json_loose`: now uses `json.JSONDecoder().raw_decode`, so a valid object followed by prose containing `}` parses. The old `rfind("}")` slice is kept as a fallback.
- `core/lane2.py` `_figurative_flags`: matches on a leading `\b` only, so "dance" no longer fires inside "abundance". Inflections ("whispers") still match; "lull" still matches "lullaby". `figurative_flag_rate` may drop slightly, so compare across this change with care.
- Verified: `scripts/test_lane2_ask_failure_evidence.py` 61/61 pass. Other lane2 tests were not run.

## Findings
- F-5460 (verified): the head-of-line blocking in `_due_prediction` (core/lane2.py ~2797) is real in code, but small in data. In `data/lane2_shadow.jsonl` (10,342 ticks) `expired-stale` is 126 and prediction-waiting skips are 314, about 3%. `data/lane2_store.json` has 0 open predictions. The review's 34-50% stale figure is the old pre-J-3035 number from a code comment.
- A multi-expiry rewrite of `_due_prediction` would need one log row per closed prediction, because each tick row carries one judged verdict and the `status()` counters count those rows. The review's snippet omits this.
- Confirmed by reading only: `status()` ([core/lane2.py](core/lane2.py) ~4036) is unmemoized and reads 2000 rows per call; a fresh `aiohttp` session per `_ask`; `percept_lines` rebuilt several times per tick.
- Not verified: what polls `status()` and how often (the review says every ~6s); whether `tmp.replace` ever actually fails on Windows; how long the sync disk reads in `tick()` take.

## Open
1. I-0190 holds the follow-ups (head-of-line, status cache, sync I/O, aiohttp session, Windows save retry, per-instrument RNG, `lane2_metrics.py` split). Blocked on nothing; the next action for each is to measure first, as the idea text says. The RNG change needs a founder decision because it changes sampling streams.
2. F-5460 was recorded without `--session`, so it will not appear in the session rollup. Re-record only if that matters.

## Warnings
- The commit also swept in other sessions' pending lines in `docs/findings.jsonl`, `docs/session_events.jsonl`, `docs/ideas.jsonl` and `docs/thoughts.jsonl`. `docs/skill_suggestions.jsonl` was left uncommitted.
- core/lane2.py changes only take effect after Du restarts.

## Pointers
- [core/lane2.py](core/lane2.py): `parse_json_loose` (~475), `_figurative_flags` (~1805), `_due_prediction` (~2797), `tick` (~2958), `status` (~4036).
- Thought T-0171, finding F-5460, idea I-0190.
