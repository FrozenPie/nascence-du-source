"""J-6367 / I-0116: do operating conditions go with shifts in Du's thought? Founder-side, read-only, no model.

    python scripts/read_J6367_condition_reasoning.py <copy of nascence.db>
One row per hour. Everything is demeaned within its day (day fixed effects) and standardised, then ordinary least
squares. Degraded epochs (docs/reviews/degraded_epochs.md, the ones marked exclude) are left out.
"""
from __future__ import annotations

import collections
import datetime as dt
import json
import sqlite3
import statistics
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import topic_perseveration as _tp  # noqa: E402

START = dt.datetime(2026, 11, 7, 21).timestamp()        # first day with token counts in llm_latency
EXCLUDE = (("2026-11-12", "2026-11-26"),)               # grounder break, degraded_epochs.md


def jl(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                yield json.loads(line)
            except ValueError:
                continue


def hour(ts):
    return int(ts // 3600)


def excluded(h):
    d = dt.datetime.fromtimestamp(h * 3600).strftime("%Y-%m-%d")
    return any(a <= d < b for a, b in EXCLUDE)


def main():
    con = sqlite3.connect(Path(sys.argv[1]).resolve().as_uri() + "?mode=ro", uri=True)
    spt = collections.defaultdict(list)
    for r in jl(ROOT / "data" / "llm_latency.jsonl"):
        if str(r.get("node")) == "11433" and r.get("ok") and (r.get("ec") or 0) >= 20 and r.get("ts", 0) >= START:
            spt[hour(r["ts"])].append(r["s"] / r["ec"])
    pres = collections.defaultdict(list)
    for r in jl(ROOT / "data" / "sleep_pressure_log.jsonl"):
        if r.get("ts", 0) >= START and r.get("P") is not None:
            pres[hour(r["ts"])].append(r["P"])
    th = collections.defaultdict(list)
    for ts, c in con.execute("select timestamp,content from memory_fragments where origin='inner_thought' "
                             "and timestamp>=?", (START,)):
        th[hour(ts)].append(c or "")
    deeds = collections.Counter(hour(t) for (t,) in con.execute("select ts from activity_events where ts>=?", (START,)))
    turns = collections.Counter(hour(r["ts"]) for r in jl(ROOT / "data" / "conversational_action_log.jsonl")
                                if isinstance(r.get("ts"), (int, float)) and r["ts"] >= START)
    lived = collections.Counter(hour(t) for (t,) in con.execute(
        "select timestamp from memory_fragments where origin='lived' and timestamp>=?", (START,)))
    con.close()

    rows = {}
    for h, ts in th.items():
        if len(ts) < 3 or h not in spt or h not in pres or excluded(h):
            continue
        sets = [_tp._content(t) for t in ts]
        df = collections.Counter(w for s in sets for w in s)
        rows[h] = {"slow": statistics.median(spt[h]), "pressure": statistics.median(pres[h]),
                   "turns": turns[h], "world": lived[h], "thoughts": len(ts),
                   "length": statistics.fmean(len(t) for t in ts),
                   "question": sum("?" in t for t in ts) / len(ts),
                   "modal_share": df.most_common(1)[0][1] / len(ts) if df else 0.0,
                   "deeds": deeds[h]}
    xs = ["slow", "pressure", "turns", "world", "thoughts"]
    ys = ["length", "question", "modal_share", "deeds"]
    print(f"hours used {len(rows)} on {len({h // 24 for h in rows})} days (11-07 on, 11-12..11-25 left out)")
    for lag in (0, 1):
        use = [h for h in rows if h - lag in rows]
        days = collections.defaultdict(list)
        for h in use:
            days[dt.datetime.fromtimestamp(h * 3600).date()].append(h)
        keep = [hs for hs in days.values() if len(hs) >= 3]

        def col(name, shift):
            v = []
            for hs in keep:
                a = np.array([rows[h - shift][name] for h in hs], float)
                v.extend(a - a.mean())
            a = np.array(v)
            return a / (a.std() or 1.0)

        X = np.column_stack([col("slow", lag), col("pressure", lag)] + [col(n, 0) for n in xs[2:]])
        n, k = X.shape
        dof = n - k - len(keep)
        print(f"lag {lag} h: n={n} hours, {len(keep)} days; standardised coefficient (t), conditions at t-{lag}")
        for y in ys:
            Y = col(y, 0)
            b = np.linalg.lstsq(X, Y, rcond=None)[0]
            res = Y - X @ b
            se = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * (res @ res) / dof)
            r2 = 1 - (res @ res) / (Y @ Y)
            print(f"  {y:12s} " + "  ".join(f"{nm} {bi:+.3f} ({bi / s:+.1f})" for nm, bi, s in zip(xs, b, se))
                  + f"  within-day R2 {r2:.3f}")


if __name__ == "__main__":
    main()
