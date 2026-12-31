"""J-4572 / F-5328: read-only join of rest_close rows to the LATEST dream_met_state per arc.

The rest_close shadow row freezes dream_met_state at write time (always 'pending'), so
D-0565 option 3 cannot be read from the row. This joins on arc_id == dream_id, taking the
latest record by computed_at. Never writes; reads only (copies not needed, files opened 'r').
Usage: python scripts/rest_close_met_join.py [--logs DIR] [--now EPOCH] [--json]
"""
import argparse, collections, json, os, sys, time

STATES = ["met", "unmet", "relapsed", "no-baseline", "pending"]


def _rows(path):
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                yield json.loads(line)
            except ValueError:
                continue


def join(logs_dir, now=None):
    now = time.time() if now is None else now
    latest = {}
    for r in _rows(os.path.join(logs_dir, "dream_met_state.jsonl")):
        k = r.get("dream_id")
        if k is None:
            continue
        if k not in latest or (r.get("computed_at") or 0) >= (latest[k].get("computed_at") or 0):
            latest[k] = r
    counts = collections.Counter()
    ages = collections.defaultdict(list)
    met_panel = collections.Counter()
    frozen_mismatch = 0
    total = 0
    for r in _rows(os.path.join(logs_dir, "closure_shadow.jsonl")):
        if r.get("kind") != "rest_close":
            continue
        total += 1
        m = latest.get(r.get("arc_id"))
        st = m.get("state") if m else "pending"
        if st not in STATES:
            st = "pending"
        counts[st] += 1
        ages[st].append((now - (r.get("ts") or now)) / 86400.0)
        if st != (r.get("dream_met_state") or "pending"):
            frozen_mismatch += 1
        if st == "met":
            met_panel["panel_resolved" if r.get("panel_verdict") else "panel_not_resolved"] += 1
    out = {"rest_close_total": total, "counts": {s: counts.get(s, 0) for s in STATES},
           "age_days": {s: (round(min(a), 1), round(sum(a) / len(a), 1), round(max(a), 1))
                        for s, a in ages.items() if a},
           "met_vs_panel": dict(met_panel), "rows_whose_frozen_state_differs": frozen_mismatch}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--logs", default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "logs"))
    ap.add_argument("--now", type=float)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    o = join(a.logs, a.now)
    if a.json:
        print(json.dumps(o, indent=1)); return
    print("rest_close rows:", o["rest_close_total"])
    for s in STATES:
        ag = o["age_days"].get(s)
        print(f"  {s:12s} {o['counts'][s]:3d}  age_days(min/mean/max)={ag}")
    print("met arcs vs resolution panel:", o["met_vs_panel"])
    print("rows whose frozen dream_met_state differs from latest:", o["rows_whose_frozen_state_differs"])


if __name__ == "__main__":
    main()
