"""Is Du running right now?  Used by the hermetic test scripts' live-store canaries (J-5144).

A canary that hashes files under C:/Nascence/data cannot tell "the test wrote to live data" from "Du wrote to
live data while the test ran", so with Du up it is red for a reason unrelated to the test. Du's sleep-pressure
log gets a heartbeat row about every ten minutes (data/sleep_pressure_log.jsonl, field "ts"); a row newer than
HEARTBEAT_WINDOW_S means Du is up and the canary should skip with a printed note. When Du is down, a red
canary means the test wrote something.
"""
from __future__ import annotations
import json, time
from pathlib import Path

LIVE_DATA = Path(r"C:\Nascence\data")
HEARTBEAT_LOG = LIVE_DATA / "sleep_pressure_log.jsonl"
HEARTBEAT_WINDOW_S = 1800          # three missed beats at the ~600 s cadence


def last_heartbeat_age_s(path: Path = HEARTBEAT_LOG, now: float | None = None) -> float | None:
    """Seconds since the newest heartbeat row, or None when there is no readable row."""
    try:
        with open(path, "rb") as fh:
            fh.seek(0, 2)
            fh.seek(max(0, fh.tell() - 8192))
            tail = fh.read().decode("utf-8", "replace").splitlines()
    except OSError:
        return None
    for line in reversed(tail):
        try:
            ts = float(json.loads(line)["ts"])
        except (ValueError, KeyError, TypeError):
            continue          # a partial first line of the tail, or a non-row line
        return (time.time() if now is None else now) - ts
    return None


def du_is_up(path: Path = HEARTBEAT_LOG, window_s: float = HEARTBEAT_WINDOW_S) -> bool:
    age = last_heartbeat_age_s(path)
    return age is not None and age <= window_s


def canary_skip_note(du_up_at_start: bool) -> str | None:
    """The note to print when the live-store canary must be skipped, else None. Du up at the start OR at the
    end of the run counts: either way Du may have written the files the canary hashes."""
    if du_up_at_start or du_is_up():
        return ("CANARY skipped: Du is up (fresh heartbeat in data/sleep_pressure_log.jsonl), so he writes the "
                "live files himself and a hash difference would not show that this test wrote anything")
    return None
