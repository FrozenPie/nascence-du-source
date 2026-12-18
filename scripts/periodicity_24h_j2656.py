"""J-2656 part 1: is there 24 h power left after the coded clock paths? READ-ONLY on data/, imports nothing from core.
Regresses four hourly series on the actual core/arousal.py::_circadian value (copied below) and the core/school.py
45-minute slot (weekday 09:00-12:45, dummies), then re-runs the J-2632 periodogram and its two nulls on the residual.
Usage:  python scripts/periodicity_24h_j2656.py <cache.pkl> <out.json> [B]
"""
import hashlib, json, math, os, pickle, sys, time
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import periodicity_audit_j2632 as P

SERIES = ("sleep_entries", "valence", "idle_rate", "thought_rate")


def circadian(now):                      # verbatim copy of core/arousal.py::_circadian
    h = time.localtime(now).tm_hour + time.localtime(now).tm_min / 60.0
    if 7.0 <= h < 22.0:
        return 0.45
    night_pos = (h - 22.0) % 24.0 / 9.0
    return 0.28 + 0.17 * 0.5 * (1 + math.cos(math.pi * min(1.0, 2 * min(night_pos, 1 - night_pos))))


def clock_cols(t_mid):                   # mean over the hour's minutes: circadian value, share of the hour in each slot
    out = np.zeros((len(t_mid), 6))
    for i, t in enumerate(t_mid):
        for m in range(60):
            s = t - 1800 + 60 * m + 30
            out[i, 0] += circadian(s) / 60
            lt = time.localtime(s)
            mins = lt.tm_hour * 60 + lt.tm_min - 9 * 60
            if lt.tm_wday < 5 and 0 <= mins < 225:
                out[i, 1 + mins // 45] += 1 / 60
    return out


def at_24h(t, y, B, seed):              # same two gap-preserving nulls as P._task, at the one period asked about
    rng = np.random.default_rng(seed)
    w = np.array([2 * math.pi / 24.0] * 2)          # ls_power needs an array of at least two
    obs = P.ls_power(t, y, w)[0]
    N, blk = len(y), 24
    nb = int(math.ceil(N / blk))
    hit = [0, 0]
    for _ in range(B):
        hit[0] += P.ls_power(t, np.roll(y, int(rng.integers(1, N))), w)[0] >= obs
        yb = np.concatenate([y[o * blk:(o + 1) * blk] for o in rng.permutation(nb)])[:N]
        if len(yb) < N:
            yb = np.concatenate([yb, y[: N - len(yb)]])
        hit[1] += P.ls_power(t, yb, w)[0] >= obs
    return {"power_24h": round(float(obs), 4), "p_circ": float((1 + hit[0]) / (B + 1)),
            "p_block": float((1 + hit[1]) / (B + 1))}


def canary():
    h = {}
    for n in ("nascence.log", "geometry_tuples.jsonl", "memory/nascence.db"):
        d = hashlib.sha256()
        with open(os.path.join(P.DATA, n), "rb") as f:
            for b in iter(lambda: f.read(1 << 22), b""):
                d.update(b)
        h[n] = d.hexdigest()[:16]
    return h


def main(cache, out_json, B):
    before = canary()
    d = pickle.load(open(cache, "rb")) if os.path.exists(cache) else P.build(cache)
    ser = d["series"]["h"]
    X_all = clock_cols(ser["t"])
    valid = ser["valid"]
    lv_t = ser["t"][valid]
    breaks = np.flatnonzero(np.diff(lv_t) > 3 * P.H)
    edges = np.concatenate([[0], breaks + 1, [len(lv_t)]])
    res = {"B": B, "valid_hours": int(valid.sum()), "lunar_needs_hours": 3540,
           "longest_segment_d": round(max((lv_t[b - 1] - lv_t[a]) / 86400 for a, b in zip(edges, edges[1:])), 1),
           "series": {}}
    for k, name in enumerate(SERIES):
        t, y, v = P.select_series(ser, name)
        tt = (t - t[0]) / P.H
        r, r2 = P.ols_resid(y, X_all[v])
        row = {"N": int(len(y)), "R2_clock": round(float(r2), 4)}
        for label, yy in (("raw", y), ("residual", r)):
            row[label] = at_24h(tt, yy, B, 2656 + k)
        res["series"][name] = row
    res["canary_unchanged"] = before == canary()
    json.dump(res, open(out_json, "w"), indent=1)
    print(json.dumps(res))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 20000)
