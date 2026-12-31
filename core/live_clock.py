"""Du-live clock (D-1150, J-5346, F-6099/F-6100).

Shadow-event age used to be wall-clock, so every hour Du was stopped aged his unresolved events as
if he had lived through a quiet, and the first hours after a restart read as high novelty hunger
(measured: 24h+ gaps give a first-hour mean ho_novelty of 0.387 against 0.182 steady; Spearman of
gap length vs excess +0.44, permutation p 0.0004, n=59 restarts). This module records each stop as a
down interval and gives an age that counts only the time Du was live.

Restart-gated, flag SCHEMA.DU_LIVE_CLOCK_ON. Pure arithmetic, no model call, no prompt text.

J-6144 (F-7141): only the live process writes the store (profile.guard_path), and overlapping intervals are merged
on read, so no stretch of down time is subtracted from an age twice.
"""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path

from core import profile

logger = logging.getLogger(__name__)

_FILE = Path(__file__).parent.parent / "data" / "live_clock.json"
_MIN_GAP_SECS = 180.0          # a save is written every tick; a gap this long is a stop, not a slow tick
_KEEP_SECS = 14 * 24 * 3600.0  # older stops no longer reach any live decay window


def merge_intervals(intervals: list) -> list:
    """The union of (start, end) intervals, sorted, with overlapping or touching ones joined."""
    out: list = []
    for a, b in sorted(intervals):
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def _read(path: Path) -> list:
    try:
        if path.exists():
            blob = json.loads(path.read_text(encoding="utf-8"))
            return merge_intervals([(float(a), float(b)) for a, b in blob.get("down", [])])
    except Exception as exc:
        logger.debug("[live_clock] read failed: %s", exc)
    return []


def record_stop_on_load(last_alive_ts: float, now: float | None = None, path: Path | None = None) -> float:
    """Called once from ClimateEngine._load with the saved 'updated' time. Appends the gap
    (last_alive_ts, now) as a down interval if it is a real stop. Returns the gap recorded (0.0 if none).
    A non-live process records nothing: guard_path refuses the data/ store (it warns once) and this returns 0.0."""
    now = time.time() if now is None else now
    path = path or _FILE
    try:
        gap = now - float(last_alive_ts)
        if last_alive_ts <= 0 or gap < _MIN_GAP_SECS:
            return 0.0
        down = [(a, b) for a, b in _read(path) if b >= now - _KEEP_SECS]
        down = merge_intervals(down + [(float(last_alive_ts), float(now))])
        path = profile.guard_path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"down": down}), encoding="utf-8")
        tmp.replace(path)
        return gap
    except profile.NonLiveWriteError:
        return 0.0
    except Exception as exc:
        logger.debug("[live_clock] record failed (non-fatal): %s", exc)
        return 0.0


def load_intervals(path: Path | None = None) -> list:
    return _read(path or _FILE)


def live_age(ts: float, now: float, intervals: list) -> float:
    """Seconds between ts and now with every overlapping down interval removed."""
    age = max(0.0, now - ts)
    for a, b in intervals:
        lo, hi = max(a, ts), min(b, now)
        if hi > lo:
            age -= hi - lo
    return max(0.0, age)
