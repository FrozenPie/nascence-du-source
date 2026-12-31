"""Competence-tick stall rate for the pulse (J-6694, D-1699 A; method of F-7924). Read-only on data/nascence.log.

A stall is a stability-engine tick-to-tick interval of 140 s or more (the 120 s timer woke 20 s or more late), counted from a tick
that logged skip=, inside one boot, and under 15 minutes late. Live hours are boot line to last log line of each boot;
the last 48 of them are read. Nothing here reaches Du.
"""
from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

PERIOD_S, LATE_S, MAX_LATE_S = 120.0, 20.0, 900.0
WINDOW_H, FLAG_PER_H = 48.0, 0.2
_TS = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d),(\d{3}) \[([^\]]+)\] (.*)")


def read_boots(lines) -> list[dict]:
    boots: list[dict] = []
    for ln in lines:
        m = _TS.match(ln)
        if not m:
            continue
        t = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S").timestamp() + int(m.group(2)) / 1000
        msg = m.group(4)
        if "Identity loaded" in msg or not boots:
            boots.append({"start": t, "end": t, "ticks": []})
        b = boots[-1]
        b["end"] = max(b["end"], t)
        if m.group(3) == "nascence.competence" and msg.startswith("[stability] tick"):
            b["ticks"].append((t, "skip=" in msg))
    return boots


def rate(boots: list[dict], window_h: float = WINDOW_H) -> dict:
    left, hours, stalls = window_h * 3600, 0.0, 0
    for b in reversed(boots):
        if left <= 0:
            break
        take = min(left, b["end"] - b["start"])
        cut = b["end"] - take
        for (p, skipped), (e, _) in zip(b["ticks"], b["ticks"][1:]):
            if skipped and e > cut and LATE_S <= e - p - PERIOD_S < MAX_LATE_S:
                stalls += 1
        left -= take
        hours += take / 3600
    return {"stalls": stalls, "hours": round(hours, 1), "per_hour": round(stalls / hours, 3) if hours else None}


def render(log: Path) -> tuple[str, list[str]]:
    with open(log, "r", encoding="utf-8", errors="replace") as f:
        r = rate(read_boots(f))
    if r["per_hour"] is None:
        return "  competence stalls  : no live hours in the log", []
    line = (f"  competence stalls  : {r['stalls']} of 20 s+ in the last {r['hours']} live h = {r['per_hour']}/h "
            f"(flag above {FLAG_PER_H})")
    flags = [f"competence-tick stalls {r['per_hour']}/h over the last {r['hours']} live h (above {FLAG_PER_H})"] \
        if r["per_hour"] > FLAG_PER_H else []
    return line, flags
