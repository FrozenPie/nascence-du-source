"""J-6651 / D-1507: the commitment hold read, per full live week, with and without scanner echo rows. Read only.

An ECHO reaffirm is one whose new_statement is the listed stand word for word (case, spacing and end punctuation
aside): the scan is shown the held stands, so a copy says nothing about the stand being taken again (F-7951). The
measure here counts a reaffirm on its own only when the two differ. Nothing about the scan or its prompt changes.

Weeks are 168 LIVE hours from the first set_aside row. An echo still resets the stand's set-aside clock in the running
code, so "held" below is what happened, not what would have happened without the echoes.

  python scripts/commitment_hold_read.py [--data C:/Nascence/data] [--sample 12] [--seed 6651]
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path
from statistics import median

WEEK_LIVE_H = 168.0
HELD_S = 7 * 86400.0
_GATE_DIR = Path.home() / ".claude" / "skills" / "job-queue"


def _norm(s) -> str:
    return " ".join(str(s or "")[:300].lower().split()).rstrip(" .!?")


def is_echo(row: dict) -> bool:
    return _norm(row.get("new_statement")) == _norm(row.get("statement"))


def _rows(path: Path) -> list:
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                out.append(json.loads(line))
            except ValueError:
                continue
    return out


def _week_end(live_between, t0: float, hours: float, now: float) -> float | None:
    """The wall time at which `hours` live hours have passed since t0, or None if they have not yet."""
    if live_between(t0, now) < hours:
        return None
    lo, hi = t0, now
    while hi - lo > 60:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if live_between(t0, mid) < hours else (lo, mid)
    return hi


def week_report(ledger: list, scans: list, start: float, end: float, now: float) -> dict:
    """One window [start, end). A stand counts for "held a week" if formed in it and at least 7 days old at `now`."""
    inside = [r for r in ledger if start <= float(r.get("ts") or 0) < end]
    reaff = [r for r in inside if r.get("event") == "reaffirmed"]
    real = [r for r in reaff if not is_echo(r)]
    ended = {}
    for r in ledger:
        if r.get("event") in ("dissolved", "achieved", "set_aside"):
            ended.setdefault(r.get("id"), float(r.get("ts") or 0))
    formed = [r for r in inside if r.get("event") == "formed" and r.get("load_bearing", True)
              and now - float(r["ts"]) >= HELD_S]
    held = [r for r in formed if ended.get(r.get("id"), now + 1) - float(r["ts"]) > HELD_S]
    any_ids, real_ids = {r.get("id") for r in reaff}, {r.get("id") for r in real}
    n_active = [s["n_active"] for s in scans
                if start <= float(s.get("ts") or 0) < end and isinstance(s.get("n_active"), int)]
    return {
        "n_active_median_min_max": (median(n_active), min(n_active), max(n_active)) if n_active else None,
        "reaffirm_all": len(reaff), "reaffirm_echo": len(reaff) - len(real), "reaffirm_without_echo": len(real),
        "stands_old_enough": len(formed), "held_a_week": len(held),
        "held_and_reaffirmed_with_echo": sum(r.get("id") in any_ids for r in held),
        "held_and_reaffirmed_without_echo": sum(r.get("id") in real_ids for r in held),
        "hand_check_pool": [r for r in reaff if float(r.get("sim") or 0) < 1.0],
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(Path(__file__).resolve().parent.parent / "data"))
    ap.add_argument("--sample", type=int, default=12)
    ap.add_argument("--seed", type=int, default=6651)
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, str(_GATE_DIR))
    from job_gate import live_hours_between
    data = Path(a.data)
    ledger, scans = _rows(data / "commitment_ledger.jsonl"), _rows(data / "commitment_scan_raw.jsonl")
    t0 = min((float(r["ts"]) for r in ledger if r.get("event") == "set_aside"), default=None)
    if t0 is None:
        print("no set_aside row yet")
        return 0
    now, start, week = time.time(), t0, 0
    while True:
        end = _week_end(live_hours_between, start, WEEK_LIVE_H, now)
        if end is None:
            print(f"week {week + 1}: {live_hours_between(start, now):.1f} of {WEEK_LIVE_H:.0f} live hours, not complete")
            return 0
        week += 1
        rep = week_report(ledger, scans, start, end, now)
        pool = rep.pop("hand_check_pool")
        print(f"week {week} complete: {json.dumps(rep)}")
        for r in random.Random(a.seed).sample(pool, min(a.sample, len(pool))):
            print(f"  [{r.get('id')}] sim {r.get('sim')}\n    held: {r.get('statement')}\n    new:  {r.get('new_statement')}")
        start = end


if __name__ == "__main__":
    raise SystemExit(main())
