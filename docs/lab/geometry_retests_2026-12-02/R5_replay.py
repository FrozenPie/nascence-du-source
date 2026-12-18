"""R5 felt recall replay (J-5401). READ-ONLY: sqlite mode=ro, no core import, writes only R5_result.json
beside this file. Method: R5_PREREGISTRATION.md (same folder)."""
import sqlite3, json, sys, time, bisect
from collections import defaultdict, Counter
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path("C:/Nascence")
HERE = Path(__file__).parent
DB = ROOT / "data" / "memory" / "nascence.db"
SHADOW = ROOT / "data" / "felt_recall_shadow.jsonl"
DIMS = ("weather", "fire", "light_band", "cat_at")
COORDS = ("weather", "fire", "light_band", "cat_at", "place")
N_MATCH, MIN_AGE, COOLDOWN, MAX_GAP, TOD_BAND, MIN_PAIRS = 24, 86400.0, 600.0, 900.0, 1.0 / 12, 8
SEED, NBOOT = 42, 4000

t0 = time.time()
conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
rows = conn.execute(
    "SELECT tuple_ts, source, weather, fire, light_band, cat_at, place, valence, tod "
    "FROM fragment_context WHERE tuple_ts IS NOT NULL ORDER BY tuple_ts").fetchall()
conn.close()
N = len(rows)
ts = np.array([r[0] for r in rows], dtype=np.float64)
src = [r[1] or "" for r in rows]
tod = np.array([r[8] if r[8] is not None else np.nan for r in rows])
val = np.array([r[7] if r[7] is not None else np.nan for r in rows])
# integer-code each coordinate; 0 = NULL
codes, vocab = {}, {}
for j, c in enumerate(COORDS):
    v = {None: 0}
    arr = np.zeros(N, dtype=np.int32)
    for i, r in enumerate(rows):
        x = r[2 + j]
        if x not in v:
            v[x] = len(v)
        arr[i] = v[x]
    codes[c], vocab[c] = arr, v
is_exp = np.array([s.startswith("experienced:") for s in src])
cand_ok = np.array([not s.startswith("census_world") for s in src]) & ~np.isnan(val)
stream = np.nonzero(is_exp)[0]
cut_ts = float(np.quantile(ts[stream], 0.70))
print(f"rows {N}, stream {len(stream)}, candidates {int(cand_ok.sum())}, hold-out cut {cut_ts:.0f}, load {time.time()-t0:.1f}s")


def edges_at(pi, ci):
    out = []
    for d in DIMS:
        pv, cv = codes[d][pi], codes[d][ci]
        if pv == cv:
            continue
        if d == "fire" and (pv == 0 or cv == 0):
            continue
        if d == "light_band" and cv not in (vocab[d].get("dark", -1), vocab[d].get("dim", -1)):
            continue
        if d == "weather" and cv == 0:
            continue
        out.append(d)
    return out


def other_count(ci, d, upto):
    """other-coordinate match count of rows [0, upto) against the current row ci (per _coord_match_count)."""
    n = np.zeros(upto, dtype=np.int16)
    for c in COORDS:
        if c == d:
            continue
        cv = codes[c][ci]
        col = codes[c][:upto]
        if c == "cat_at":
            n += ((col != 0) == (cv != 0))
        elif cv != 0:
            n += (col == cv)
    return n


def top_lean(idx, score):
    """top N_MATCH by (-score, -ts); idx ascending in ts. Returns (kept idx, kept scores, weighted mean valence)."""
    if len(idx) == 0:
        return None
    order = np.lexsort((-ts[idx], -score))[:N_MATCH]
    k, s = idx[order], score[order].astype(float)
    return k, s, float((s * val[k]).sum() / s.sum())


def compute(ci, d, want_pairs=True):
    """V0, V1, V2 for trigger dim d at stream row ci. Returns dict or None when there is no matched candidate."""
    t = ts[ci]
    upto = int(np.searchsorted(ts, t - MIN_AGE, side="left"))
    if upto == 0:
        return None
    ok = cand_ok[:upto]
    oc = other_count(ci, d, upto)
    trig = codes[d][:upto] == codes[d][ci]
    out = {}
    # V0
    mi = np.nonzero(ok & trig)[0]
    if len(mi) == 0:
        return None
    m = top_lean(mi, 1 + oc[mi])
    ai = np.nonzero(ok)[0]
    c = top_lean(ai, oc[ai])
    out["v0_m"], out["v0_c"], out["n0"] = m[2], c[2], len(m[0])
    # V1
    dt = np.abs(tod[:upto] - tod[ci])
    band = np.minimum(dt, 1 - dt) <= TOD_BAND
    mi1 = np.nonzero(ok & trig & band)[0]
    if len(mi1) == 0:
        return out
    m1 = top_lean(mi1, 1 + oc[mi1])
    ai1 = np.nonzero(ok & band)[0]
    c1 = top_lean(ai1, oc[ai1])
    out["v1_m"], out["v1_c"], out["n1"] = m1[2], c1[2], len(m1[0])
    if not want_pairs:
        return out
    # V2: paired complement control
    comp = np.nonzero(ok & band & ~trig)[0]
    comp_oc = oc[comp]
    by = {}
    used = set()
    mv, cv_, w = [], [], []
    for k, s in zip(m1[0], m1[1]):
        o = int(s) - 1
        if o not in by:
            by[o] = comp[comp_oc == o]          # ascending in ts
        pool = by[o]
        if len(pool) == 0:
            continue
        p = int(np.searchsorted(ts[pool], ts[k]))
        lo, hi, pick = p - 1, p, None
        while lo >= 0 or hi < len(pool):
            dl = ts[k] - ts[pool[lo]] if lo >= 0 else np.inf
            dh = ts[pool[hi]] - ts[k] if hi < len(pool) else np.inf
            if dl <= dh:
                cand = pool[lo]; lo -= 1
            else:
                cand = pool[hi]; hi += 1
            if int(cand) not in used:
                pick = int(cand); break
        if pick is None:
            continue
        used.add(pick)
        mv.append(val[k]); cv_.append(val[pick]); w.append(s)
    out["n2"] = len(w)
    if len(w) >= MIN_PAIRS:
        w = np.array(w)
        out["v2_m"] = float((w * np.array(mv)).sum() / w.sum())
        out["v2_c"] = float((w * np.array(cv_)).sum() / w.sum())
    return out


# ---- replay
last = {d: -1e18 for d in DIMS}
fires, edge_n, cooled, nomatch = [], Counter(), Counter(), Counter()
edge_ts = defaultdict(list)
inv = {c: {v: k for k, v in vocab[c].items()} for c in COORDS}
for a in range(1, len(stream)):
    pi, ci = stream[a - 1], stream[a]
    if ts[ci] - ts[pi] > MAX_GAP:
        continue
    for d in edges_at(pi, ci):
        edge_n[d] += 1
        edge_ts[d].append(ts[ci])
        if ts[ci] - last[d] < COOLDOWN:
            cooled[d] += 1
            continue
        last[d] = ts[ci]
        r = compute(ci, d)
        if r is None:
            nomatch[d] += 1
            continue
        r.update(dim=d, ts=float(ts[ci]), value=inv[d][codes[d][ci]], prev=inv[d][codes[d][pi]],
                 day=int(ts[ci] // 86400), hold=bool(ts[ci] >= cut_ts))
        fires.append(r)
print(f"replay done {time.time()-t0:.1f}s; edges {dict(edge_n)}; cooldown-blocked {dict(cooled)}; no-match {dict(nomatch)}")

rng = np.random.default_rng(SEED)


def summarise(recs, mk, ck):
    e = [(r[mk] - r[ck], r["day"]) for r in recs if mk in r]
    if not e:
        return {"n": 0}
    x = np.array([v for v, _ in e]); days = np.array([d for _, d in e])
    out = {"n": len(x), "days": int(len(set(days))), "mean": round(float(x.mean()), 4),
           "matched": round(float(np.mean([r[mk] for r in recs if mk in r])), 4),
           "control": round(float(np.mean([r[ck] for r in recs if mk in r])), 4)}
    if len(x) >= 5:
        b = rng.integers(0, len(x), (NBOOT, len(x)))
        out["row_ci"] = [round(float(q), 4) for q in np.percentile(x[b].mean(axis=1), [2.5, 97.5])]
    ud = sorted(set(days))
    if len(ud) >= 5:
        sums = np.array([x[days == d].sum() for d in ud]); cnts = np.array([(days == d).sum() for d in ud])
        b = rng.integers(0, len(ud), (NBOOT, len(ud)))
        out["day_ci"] = [round(float(q), 4) for q in np.percentile(sums[b].sum(axis=1) / cnts[b].sum(axis=1), [2.5, 97.5])]
    return out


result = {"meta": {"rows": N, "stream": int(len(stream)), "cut_ts": cut_ts, "edges": dict(edge_n),
                   "cooldown_blocked": dict(cooled), "no_match": dict(nomatch)}, "dims": {}}
for d in DIMS:
    recs = [r for r in fires if r["dim"] == d]
    block = {"fires": len(recs), "v2_dropped_under_8_pairs": sum(1 for r in recs if "v1_m" in r and "v2_m" not in r),
             "no_tod_band_match": sum(1 for r in recs if "v1_m" not in r)}
    for name, mk, ck in (("V0", "v0_m", "v0_c"), ("V1", "v1_m", "v1_c"), ("V2", "v2_m", "v2_c")):
        block[name] = {"full": summarise(recs, mk, ck),
                       "early": summarise([r for r in recs if not r["hold"]], mk, ck),
                       "holdout": summarise([r for r in recs if r["hold"]], mk, ck)}
    byv = Counter(r["value"] for r in recs)
    block["V2_by_value"] = {str(v): summarise([r for r in recs if r["value"] == v], "v2_m", "v2_c")
                            for v, n in byv.items() if n >= 30}
    block["value_counts"] = {str(k): v for k, v in byv.items()}
    result["dims"][d] = block

# ---- placebo: non-edge rows
prng = np.random.default_rng(SEED)
for d in DIMS:
    et = np.array(sorted(edge_ts[d]))
    fire_vals = set(r["value"] for r in fires if r["dim"] == d)
    elig = []
    for ci in stream:
        if inv[d][codes[d][ci]] not in fire_vals:
            continue
        p = bisect.bisect_left(et, ts[ci])
        near = min(abs(et[p] - ts[ci]) if p < len(et) else np.inf, abs(ts[ci] - et[p - 1]) if p > 0 else np.inf)
        if near > COOLDOWN:
            elig.append(ci)
    pick = prng.choice(elig, size=min(2000, len(elig)), replace=False) if elig else []
    recs = []
    for ci in pick:
        r = compute(int(ci), d)
        if r:
            r.update(day=int(ts[ci] // 86400), hold=bool(ts[ci] >= cut_ts))
            recs.append(r)
    result["dims"][d]["placebo_V2"] = {"eligible": len(elig), "full": summarise(recs, "v2_m", "v2_c"),
                                       "holdout": summarise([r for r in recs if r["hold"]], "v2_m", "v2_c")}
    result["dims"][d]["placebo_V0"] = summarise(recs, "v0_m", "v0_c")
print(f"placebo done {time.time()-t0:.1f}s")

# ---- validation against live shadow rows
sts = ts[stream]
chk = Counter(); diffs = []
with open(SHADOW, encoding="utf-8", errors="replace") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        try:
            s = json.loads(line)
        except Exception:
            continue
        d = s.get("dim")
        if d not in DIMS or not s.get("fired") or s.get("valence_lean") is None or s.get("kind") == "tick":
            continue
        chk["rows"] += 1
        p = int(np.searchsorted(sts, s["ts"]))
        best = min((q for q in (p - 1, p) if 0 <= q < len(sts)), key=lambda q: abs(sts[q] - s["ts"]))
        ci = stream[best]
        if abs(ts[ci] - s["ts"]) > 600 or inv[d][codes[d][ci]] != s.get("value"):
            chk["no_tuple_or_value_differs"] += 1
            continue
        r = compute(int(ci), d, want_pairs=False)
        if not r:
            chk["no_match"] += 1
            continue
        chk["compared"] += 1
        diffs.append(abs(r["v0_m"] - s["valence_lean"]))
diffs = np.array(diffs)
result["validation"] = dict(chk)
if len(diffs):
    result["validation"].update(within_0_02=round(float((diffs <= 0.02).mean()), 3),
                                within_0_05=round(float((diffs <= 0.05).mean()), 3),
                                median_abs_diff=round(float(np.median(diffs)), 4))
result["live_shadow_fires"] = {}
(HERE / "R5_result.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
(HERE / "R5_fires.jsonl").write_text("\n".join(json.dumps(r) for r in fires), encoding="utf-8")

print("validation", result["validation"])
for d in DIMS:
    b = result["dims"][d]
    print(f"\n== {d}: fires {b['fires']} values {b['value_counts']}")
    for v in ("V0", "V1", "V2"):
        for part in ("full", "early", "holdout"):
            print(f"  {v} {part:8s} {b[v][part]}")
    print("  placebo V2 full", b["placebo_V2"]["full"], "| holdout", b["placebo_V2"]["holdout"])
    print("  placebo V0", b["placebo_V0"])
    for k, s in b["V2_by_value"].items():
        print(f"  V2 value={k}: {s}")
print(f"total {time.time()-t0:.1f}s")
