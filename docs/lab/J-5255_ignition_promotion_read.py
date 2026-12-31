"""J-5255: ignition promotion Phase 1, offline read-only replay of would_have_awaited rows.

Usage: python J-5255_ignition_promotion_read.py [data_dir]   (default C:/Nascence/data). Writes nothing.

Reservoir model: between two rows each reservoir moves by its observed change (plus 1.0 for each real fire of that
reservoir in the interval). The simulated reservoir adds that change to its own
value, so a simulated discharge carries forward. A simulated reservoir at 1.0 fires naturally (300 s refractory,
defensive cap 3 per hour). Over a gap longer than GAP_S the real fires are kept and the reservoirs resynchronise.
"""
import bisect
import collections
import json
import sys
from pathlib import Path

REFRACTORY_S, PROMO_CAP, DEF_CAP, HOUR, GAP_S = 300.0, 2, 3, 3600.0, 900.0
RES = ("defensive", "exploratory")


def load(path):
    out = []
    for line in open(path, encoding="utf-8-sig", errors="replace"):
        try:
            out.append(json.loads(line.strip("\x00 \r\n\t")))
        except ValueError:
            pass
    return out


def replay(rows, fires, threshold, skip_scan_saw=False):
    """threshold None = no promotions (control: simulated natural fires should match the observed ones)."""
    sim, prev, prev_ts = {}, {}, None
    last_ign = -1e12
    promo_ts, def_ts, promos, natural = [], [], [], 0
    c = collections.Counter()
    for r in rows:
        ts = r["ts"]
        obs = {k: r["reservoir_defensive" if k == "defensive" else "reservoir_explore"] for k in RES}
        def_ts = [t for t in def_ts if ts - t < HOUR]
        real = {k: [] if prev_ts is None else
                fires[k][bisect.bisect_right(fires[k], prev_ts):bisect.bisect_right(fires[k], ts)] for k in RES}
        if prev_ts is None or ts - prev_ts > GAP_S:
            # no rows to model from: keep the real fires as they happened and resynchronise
            sim = dict(obs)
            natural += sum(map(len, real.values()))
            last_ign = max([last_ign] + real["defensive"] + real["exploratory"])
            def_ts += real["defensive"]
        else:
            for k in RES:
                sim[k] = max(0.0, sim[k] + obs[k] - prev[k] + len(real[k]))
            for k in RES:
                at = list(real[k])
                while sim[k] >= 0.999:
                    when = at.pop(0) if at else ts
                    if abs(when - last_ign) < REFRACTORY_S - 1 or (k == "defensive" and len(def_ts) >= DEF_CAP):
                        break
                    sim[k], natural, last_ign = max(0.0, sim[k] - 1.0), natural + 1, max(last_ign, when)
                    if k == "defensive":
                        def_ts.append(when)
        prev, prev_ts = obs, ts
        if threshold is None or not (r["building"] and r["grounded"]):
            continue
        res = "defensive" if sim["defensive"] >= sim["exploratory"] else "exploratory"
        if min(1.0, sim[res]) < threshold:
            continue
        c["over_threshold"] += 1
        if "no_thought" in r.get("would_have_awaited_blocked_by", []):
            c["no_thought"] += 1
            continue
        if ts - last_ign < REFRACTORY_S:
            c["refractory"] += 1
            continue
        promo_ts = [t for t in promo_ts if ts - t < HOUR]
        if len(promo_ts) >= PROMO_CAP:
            c["cap"] += 1
            continue
        c["reached_single_flight"] += 1
        if r.get("cycle_active"):
            c["cycle_active"] += 1
            continue
        if skip_scan_saw and r.get("ledger_scan_saw_thought"):
            c["skipped_scan_saw"] += 1
            continue
        promos.append(r)
        promo_ts.append(ts)
        last_ign = ts
        sim[res] = 0.0
        if res == "defensive":
            def_ts.append(ts)
    return promos, natural, c


def main():
    data = Path(sys.argv[1] if len(sys.argv) > 1 else "C:/Nascence/data")
    shadow = load(data / "ignition_promotion_shadow.jsonl")
    rows = sorted((r for r in shadow if r.get("would_have_awaited")), key=lambda r: r["ts"])
    t0, t1 = rows[0]["ts"], rows[-1]["ts"]
    per_hour = collections.Counter(int(r["ts"] // HOUR) for r in rows)
    live = len(per_hour)
    print(f"rows {len(rows)}  window {t0:.0f}..{t1:.0f}  live clock hours: any row {live}, "
          f">=10 rows {sum(v >= 10 for v in per_hour.values())}")
    log = [g for g in load(data / "ignition_log.jsonl") if t0 <= g.get("ts", 0) <= t1]
    print("observed log triggers", dict(collections.Counter(g["trigger"] for g in log)))
    fires = {k: sorted(g["ts"] for g in log if g["trigger"] == k) for k in RES}
    n_fires = sum(map(len, fires.values()))
    _, control, _ = replay(rows, fires, None)
    print(f"observed fires {n_fires} ({n_fires / live:.2f}/live h); control replay natural fires {control}")
    print("recorded would_promote at 0.8 (no discharge model):", sum(bool(r["would_promote"]) for r in rows))
    for skip in (False, True):
        for th in (0.6, 0.7, 0.8):
            p, natural, c = replay(rows, fires, th, skip)
            n = len(p)
            about = [r.get("about") or "" for r in p]
            consec = sum(a == b for a, b in zip(about, about[1:]))
            seen24 = sum(any(q.get("about") == r.get("about") and r["ts"] - q["ts"] < 86400 for q in p[:i])
                         for i, r in enumerate(p))
            dup = sum(bool(r.get("ledger_scan_saw_thought")) for r in p)
            print(f"th {th} skip_scan_saw={skip}: promotions {n} ({n / live:.2f}/live h); "
                  f"promotions/observed fires {n / n_fires:.1%}; natural fires in replay {natural}; "
                  f"net added vs control {(n + natural - control) / control:.1%}; "
                  f"same topic as previous {consec / max(1, n - 1):.1%}; topic seen in prior 24h {seen24 / max(1, n):.1%}; "
                  f"distinct topics {len(set(about))}; scan-caught {dup / max(1, n):.1%}; "
                  f"cycle_active blocked {c['cycle_active']}/{c['reached_single_flight']}; "
                  f"refractory {c['refractory']} cap {c['cap']} no_thought {c['no_thought']}")


if __name__ == "__main__":
    main()
