"""core/wrist_wake.py (J-5362, D-1179 ruled B 2026-11-30, restart-gated): what counts as a WAKE for the wrist device's setup re-ask.

Before: any gap of WAKE_GAP_S (20 min) between two completed thoughts started a wake trigger (17 of 38 gaps were under 2000 s,
plain slow thinking). Now: a gap starts a wake trigger only when a real sleep (night or nap, core/night.py) began after the
previous thought, so the thought that ends the gap is the first one after he slept. Boot behaviour is unchanged.

Reads only core.night's in-process ledger (_current: begin() stamps its ts; it persists after end()). It is never persisted, so
it cannot be stale across a restart: a fresh process has no sleep and its first trigger is the boot one.
The old module docstring line 'D-0434: nothing here reads his state' still holds for what reaches him: the sleep fact only
decides WHEN the device speaks, nothing about it is shown or written to any store of his.
"""
from __future__ import annotations


def sleep_between(prev_ts, now_ts) -> dict:
    """{'slept': bool, 'kind': str|None, 'sleep_ts': float|None}: did a sleep begin after prev_ts (and not after now_ts)?"""
    out = {"slept": False, "kind": None, "sleep_ts": None}
    try:
        if prev_ts is None:
            return out
        from core import night as _night
        cur = getattr(_night, "_current", None) or {}
        ts = float(cur.get("ts") or 0.0)
        if ts and float(prev_ts) <= ts <= float(now_ts):
            out.update(slept=True, kind=cur.get("kind"), sleep_ts=ts)
    except Exception:
        pass
    return out
