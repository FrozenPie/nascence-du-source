"""R1: co-evocation against a query-matched null (pre-registered,
docs/lab/geometry_retests_2026-12-02/PREREGISTRATION.md). Read-only on data/. Imports nothing from core."""
import bisect, json, os, random, sqlite3, sys, time
from collections import defaultdict
from itertools import combinations
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "memory" / "nascence.db"
LEDGER = ROOT / "data" / "co_recall_ledger.jsonl"
OUT = ROOT / "docs" / "lab" / "geometry_retests_2026-12-02"
SEED, N_DRAW, MAX_EVENTS = 42, 200, 20000
BAND, BAND_WIDE, MIN_CAND, Q_MAX_AGE, DAY = 0.02, 0.05, 5, 1800.0, 86400.0
AGE_EDGES = np.array([3600.0, DAY, 7 * DAY, 30 * DAY])
t0 = time.time()

# ---- load context labels (fragment_context: small columns only)
conn = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
ctx = {}
vocab = [dict() for _ in range(9)]


def code(k, v):
    if v is None:
        return -1
    d = vocab[k]
    if v not in d:
        d[v] = len(d)
    return d[v]


for row in conn.execute("SELECT fragment_id, tuple_ts, place, weather, fire, light_band, standpoint, cat_at, "
                        "held, sounds, valence, arousal FROM fragment_context"):
    fid, tts, place, weather, fire, lb, sp, cat, held, sounds, val, aro = row
    hs = tuple(sorted(set(map(str, json.loads(held))))) if held else None
    ss = tuple(sorted(set(map(str, json.loads(sounds))))) if sounds else None
    quad = None if val is None or aro is None else ("V+" if val >= 0.5 else "V-") + ("A+" if aro >= 0.5 else "A-")
    vals = [place, weather, fire, lb, sp, cat, hs, ss, quad]
    ctx[fid] = (tts, [code(k, v) for k, v in enumerate(vals)])

# ---- load embeddings in bounded rowid chunks (column-selective)
lo, hi = conn.execute("SELECT min(rowid), max(rowid) FROM memory_fragments").fetchone()
pool_ids, pool_emb, th_ids, th_ts, th_emb = [], [], [], [], []
for a in range(lo, hi + 1, 10000):
    for fid, origin, ts, blob in conn.execute(
            "SELECT fragment_id, origin, timestamp, embedding FROM memory_fragments "
            "WHERE rowid BETWEEN ? AND ? AND embedding IS NOT NULL", (a, a + 9999)):
        if len(blob) != 1536:
            continue
        v = np.frombuffer(blob, dtype="float32")
        if fid in ctx and ctx[fid][0] is not None:
            pool_ids.append(fid); pool_emb.append(v)
        if origin == "inner_thought":
            th_ids.append(fid); th_ts.append(ts); th_emb.append(v)
conn.close()
E = np.array(pool_emb, dtype="float32"); del pool_emb
E /= (np.linalg.norm(E, axis=1, keepdims=True) + 1e-9)
N = len(pool_ids)
pidx = {f: i for i, f in enumerate(pool_ids)}
codes = np.array([ctx[f][1] for f in pool_ids], dtype=np.int32)
tts = np.array([ctx[f][0] for f in pool_ids], dtype=np.float64)
order = np.argsort(th_ts)
th_ids = [th_ids[i] for i in order]; th_ts = [th_ts[i] for i in order]
T = np.array(th_emb, dtype="float32")[order]; del th_emb
T /= (np.linalg.norm(T, axis=1, keepdims=True) + 1e-9)
print(f"pool={N} thoughts={len(th_ids)} load_s={time.time() - t0:.0f}", flush=True)

# ---- events
events, n_rows = [], 0
with open(LEDGER, encoding="utf-8") as f:
    for line in f:
        try:
            r = json.loads(line)
        except Exception:
            continue
        src = r.get("source")
        if r.get("n_ids", 0) < 2 or not r.get("ids") or (isinstance(src, str) and src.endswith("_shadow")):
            continue
        n_rows += 1
        ids = list(dict.fromkeys(r["ids"]))
        if len(ids) >= 2 and all(i in pidx for i in ids):
            events.append((r["ts"], src or "none", ids))
n_qual = len(events)
rng = random.Random(SEED)
if n_qual > MAX_EVENTS:
    events = rng.sample(events, MAX_EVENTS)
nrng = np.random.default_rng(SEED)


def score(D):
    """D: (n_draw, k) pool indices. Returns per-draw (all-pair score, long-range-pair score, mean pair cosine)."""
    k = D.shape[1]
    s_all = np.zeros(D.shape[0]); c_all = np.zeros(D.shape[0])
    s_lr = np.zeros(D.shape[0]); c_lr = np.zeros(D.shape[0]); s_tx = np.zeros(D.shape[0])
    for i, j in combinations(range(k), 2):
        A, B = codes[D[:, i]], codes[D[:, j]]
        sh = (A >= 0) & (B >= 0)
        ns = sh.sum(1)
        ag = (sh & (A == B)).sum(1)
        ok = ns >= 2
        coh = np.where(ok, ag / np.maximum(ns, 1), 0.0)
        s_all += coh; c_all += ok
        far = ok & (np.abs(tts[D[:, i]] - tts[D[:, j]]) >= DAY)
        s_lr += np.where(far, coh, 0.0); c_lr += far
        s_tx += np.einsum("ij,ij->i", E[D[:, i]], E[D[:, j]])
    with np.errstate(invalid="ignore", divide="ignore"):
        return s_all / c_all, s_lr / c_lr, s_tx / (k * (k - 1) / 2)


def find_queries(ts, idset):
    out = []
    p = bisect.bisect_right(th_ts, ts - 1.0) - 1
    while p >= 0 and len(out) < 2:
        if th_ids[p] not in idset:
            out.append(p)
        p -= 1
    if not out or ts - th_ts[out[0]] > Q_MAX_AGE:
        return None, None
    return out[0], (out[1] if len(out) > 1 else None)


def matched_draws(ts, mem, qvec, qfid):
    sims = E @ qvec
    age = ts - tts
    band = np.digitize(age, AGE_EDGES)
    valid = tts < ts
    valid[mem] = False
    if qfid in pidx:
        valid[pidx[qfid]] = False
    cols, widened = [], 0
    for m in mem:
        base = valid & (band == band[m])
        cand = np.flatnonzero(base & (np.abs(sims - sims[m]) <= BAND))
        if len(cand) < MIN_CAND:
            cand = np.flatnonzero(base & (np.abs(sims - sims[m]) <= BAND_WIDE)); widened += 1
            if len(cand) < MIN_CAND:
                return None, widened, None
        cols.append(cand)
    D = np.stack([nrng.choice(c, N_DRAW) for c in cols], axis=1)
    for _ in range(5):                                   # distinct within a drawn group
        srt = np.sort(D, axis=1)
        dup = np.flatnonzero((srt[:, 1:] == srt[:, :-1]).any(axis=1))
        if len(dup) == 0:
            break
        for d in dup:
            D[d] = [nrng.choice(c) for c in cols]
    return D, widened, float(np.mean(sims[mem]))


# accumulators: acc[(null, subset, source)] = [sum over events per draw, count per draw]
acc = defaultdict(lambda: [np.zeros(N_DRAW), np.zeros(N_DRAW)])
obs = defaultdict(lambda: [0.0, 0])
txt = defaultdict(lambda: [0.0, 0.0, 0])
counts = defaultdict(int)
per_event = []


def add(null, subset, src, vec):
    for s in ("ALL", src):
        a = acc[(null, subset, s)]
        ok = ~np.isnan(vec)
        a[0] += np.where(ok, vec, 0.0); a[1] += ok


def add_obs(null, subset, src, v):
    if not np.isnan(v):
        for s in ("ALL", src):
            o = obs[(null, subset, s)]; o[0] += v; o[1] += 1


for n_ev, (ts, src, ids) in enumerate(events):
    mem = np.array([pidx[i] for i in ids])
    q1, q2 = find_queries(ts, set(ids))
    if q1 is None:
        counts["dropped_no_query"] += 1
        continue
    o_all, o_lr, o_tx = (x[0] for x in score(mem[None, :]))
    span = float(tts[mem].max() - tts[mem].min())
    long_event = span >= DAY
    D1, w1, qs1 = matched_draws(ts, mem, T[q1], th_ids[q1])
    if D1 is None:
        counts["dropped_no_candidates_Q1"] += 1
        continue
    counts["events_used"] += 1; counts[f"src_{src}"] += 1; counts["members_widened_Q1"] += w1
    counts["long_events"] += int(long_event); counts["events_with_long_pair"] += int(not np.isnan(o_lr))
    nulls = {"matchedQ1": D1, "perm": nrng.integers(0, N, size=(N_DRAW, len(mem)))}
    if q2 is not None:
        D2, _, _ = matched_draws(ts, mem, T[q2], th_ids[q2])
        if D2 is not None:
            nulls["matchedQ2"] = D2; counts["events_used_Q2"] += 1
    rec = {"ts": ts, "source": src, "n": len(ids), "span_days": round(span / DAY, 3), "q1_age_s": round(ts - th_ts[q1], 1),
           "mean_sim_to_q1": round(qs1, 4), "obs_all": None if np.isnan(o_all) else round(float(o_all), 4),
           "obs_longpair": None if np.isnan(o_lr) else round(float(o_lr), 4), "obs_pair_cos": round(float(o_tx), 4)}
    for name, D in nulls.items():
        n_all, n_lr, n_tx = score(D)
        add(name, "full", src, n_all); add_obs(name, "full", src, o_all)
        add(name, "long_pair", src, n_lr); add_obs(name, "long_pair", src, o_lr)
        if long_event:
            add(name, "long_event", src, n_all); add_obs(name, "long_event", src, o_all)
        t = txt[name]; t[0] += o_tx; t[1] += float(n_tx.mean()); t[2] += 1
        if name == "matchedQ1":
            with np.errstate(all="ignore"):
                rec["nullQ1_all"] = round(float(np.nanmean(n_all)), 4) if not np.isnan(n_all).all() else None
                rec["nullQ1_longpair"] = round(float(np.nanmean(n_lr)), 4) if not np.isnan(n_lr).all() else None
    per_event.append(rec)
    if n_ev % 2000 == 0:
        print(f"{n_ev}/{len(events)} used={counts['events_used']} t={time.time() - t0:.0f}s", flush=True)

res = {"n_ledger_rows_ge2_nonshadow": n_rows, "n_events_all_ids_in_pool": n_qual, "n_sampled": len(events),
       "pool": N, "n_draws": N_DRAW, "counts": dict(counts), "stats": {}, "pair_cosine": {}}
for (null, subset, src), (s, c) in sorted(acc.items()):
    o = obs[(null, subset, src)]
    if o[1] < 200 and src != "ALL":
        continue
    with np.errstate(invalid="ignore", divide="ignore"):
        draws = s / c
    draws = draws[~np.isnan(draws)]
    if o[1] == 0 or len(draws) < 2:
        continue
    om = o[0] / o[1]; mu = float(draws.mean()); sd = float(draws.std())
    res["stats"][f"{null}|{subset}|{src}"] = {
        "n_events": o[1], "observed": round(om, 4), "null_mean": round(mu, 4), "null_sd": round(sd, 5),
        "z": round((om - mu) / sd, 2) if sd > 1e-9 else None, "p_one_sided": round(float((draws >= om).mean()), 4),
        "mean_events_per_draw": round(float(c.mean()), 1)}
for name, (a, b, n) in txt.items():
    res["pair_cosine"][name] = {"real": round(a / n, 4), "null": round(b / n, 4), "n_events": n}
res["elapsed_s"] = round(time.time() - t0, 1)
with open(OUT / "R1_result.json", "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1)
with open(OUT / "R1_events_sampled.jsonl", "w", encoding="utf-8") as f:
    for r in per_event:
        f.write(json.dumps(r) + "\n")
print("DONE", res["elapsed_s"], flush=True)
