"""J-4593 / F-5369: hysteresis for a pursuit goal that ends "lapsed" and is born again (flicker).

pursuit:275f9020 ended lapsed 4 times in goals_log.jsonl: the pursuit's heat dipped below the dormant floor, the
register logged an end, then the pursuit rose again and was logged as a new birth. Each flicker rewrote the goal's
life as several short ones. This helper lets the register hold such a goal for a grace window before it ends it.

Pure functions, no I/O, no imports of live modules. Flag-gated: off unless GOALS_HYSTERESIS=1 (restart-gated).
"""
from __future__ import annotations

import os

GRACE_S = 3 * 3600          # observed lapse->rebirth gaps in the log: 0.9h, 1.2h, 4.9h; 3h covers the short ones
HOLD_KINDS = ("pursuit",)   # only the kind observed to flicker; other kinds keep ending at once
HOLD_STATES = ("lapsed",)


def enabled() -> bool:
    return os.environ.get("GOALS_HYSTERESIS", "0").strip().lower() in ("1", "true", "on", "yes")


def grace_s() -> float:
    try:
        return float(os.environ.get("GOALS_HYSTERESIS_GRACE_S", GRACE_S))
    except ValueError:
        return float(GRACE_S)


def hold_goal(old: dict, would_end_as: str, now: float, *, force: bool | None = None) -> dict | None:
    """The record to carry forward instead of ending `old`, or None to let it end.
    Held records keep their state and gain grace_since; the first absent tick sets it, later ticks keep it."""
    if not (enabled() if force is None else force):
        return None
    if old.get("kind") not in HOLD_KINDS or would_end_as not in HOLD_STATES:
        return None
    since = float(old.get("grace_since") or now)
    if now - since >= grace_s():
        return None
    held = dict(old)
    held["grace_since"] = since
    return held
