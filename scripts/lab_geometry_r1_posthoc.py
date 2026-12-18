"""R1 POST HOC diagnostics (not pre-registered; written after the R1 result was seen; does not touch the bar).
For long-range real pairs (a, b) in sampled events, substitute b with b* under three nested controls and compare
label agreement, paired by event:
  C1 same age band + same closeness to the query (the pre-registered null, pair form)
  C2 C1 + same origin as b
  C3 C2 + same closeness to a (|cos(a,b*) - cos(a,b)| <= 0.02)
Also dumps a few real long-range pairs for a manual read. Read-only on data/."""
import bisect, json, os, random, sqlite3, sys, time
from itertools import combinations
from pathlib import Path
os.environ.setdefault("OMP_NUM_THREADS", "4")
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "memory" / "nascence.db"
LEDGER = ROOT / "data" / "co_recall_ledger.jsonl"
OUT = ROOT / "docs" / "lab" / "geometry_retests_2026-12-02"
SEED, MAX_EVENTS, N_SUB, DAY = 43, 4000, 20, 86400.0
AGE_EDGES = np.array([3600.0, DAY, 7 * DAY, 30 * DAY])
conn = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
ctx, vocab = {}, [dict() for _ in range(9)]


def code(k, v):
    if v is None:
        return -1
    return vocab[k].setdefault(v, len(vocab[k]))


for row in conn.execute("SELECT fragment_id, tuple_ts, place, weather, fire, light_band, standpoint, cat_at, "
                        "held, sounds, valence, arousal FROM fragment_context"):
    fid, tts, place, weather, fire, lb, sp, cat, held, sounds, val, aro = row
    hs = tuple(sorted(set(map(str, json.loads(held))))) if held else None
    ss = tuple(sorted(set(map(str, json.loads(sounds))))) if sounds else None
    quad = None if val is None or aro is None else ("V+" if val >= 0.5 else "V-") + ("A+" if aro >= 0.5 else "A-")
    ctx[fid] = (tts, [code(k, v) for k, v in enumerate([place, weather, fire, lb, sp, cat, hs, ss, quad])])
lo, hi = conn.execute("SELECT min(rowid), max(rowid) FROM memory_fragments").fetchone()
pool_ids, pool_emb, pool_org, th_ids, th_ts, th_emb = [], [], [], [], [], []
ovoc = {}
for a in range(lo, hi + 1, 10000):
    for fid, origin, ts, blob in conn.execute(
            "SELECT fragment_id, origin, timestamp, embedding FROM memory_fragments "
            "WHERE rowid BETWEEN ? AND ? AND embedding IS NOT NULL", (a, a + 9999)):
        if len(blob) != 1536:
            continue
        v = np.frombuffer(blob, dtype="float32")
        if fid in ctx and ctx[fid][0] is not None:
            pool_ids.append(fid); pool_emb.append(v); pool_org.append(ovoc.setdefault(origin, len(ovoc)))
        if origin == "inner_thought":
            th_ids.append(fid); th_ts.append(ts); th_emb.append(v)
E = np.array(pool_emb, dtype="float32"); del pool_emb
E /= (np.linalg.norm(E, axis=1, keepdims=True) + 1e-9)
pidx = {f: i for i, f in enumerate(pool_ids)}
codes = np.array([ctx[f][1] for f in pool_ids], dtype=np.int32)
tts = np.array([ctx[f][0] for f in pool_ids]); org = np.array(pool_org)
onames = {v: k for k, v in ovoc.items()}
order = np.argsort(th_ts)
th_ids = [th_ids[i] for i in order]; th_ts = [th_ts[i] for i in order]
T = np.array(th_emb, dtype="float32")[order]; T /= (np.linalg.norm(T, axis=1, keepdims=True) + 1e-9)

events = []
with open(LEDGER, encoding="utf-8") as f:
    for line in f:
        try:
            r = json.loads(line)
        except Exception:
            continue
        src = r.get("source")
        if r.get("n_ids", 0) < 2 or not r.get("ids") or (isinstance(src, str) and src.endswith("_shadow")):
            continue
        ids = list(dict.fromkeys(r["ids"]))
        if len(ids) >= 2 and all(i in pidx for i in ids):
            events.append((r["ts"], src or "none", ids))
rng = random.Random(SEED); nrng = np.random.default_rng(SEED)
events = rng.sample(events, MAX_EVENTS)


def coh(a, B):
    A = codes[a][None, :]; Bc = codes[B]
    sh = (A >= 0) & (Bc >= 0); ns = sh.sum(1)
    return np.where(ns >= 2, (sh & (A == Bc)).sum(1) / np.maximum(ns, 1), np.nan)


rows, same_origin, dump = [], [], []
for ts, src, ids in events:
    mem = np.array([pidx[i] for i in ids]); idset = set(ids)
    p = bisect.bisect_right(th_ts, ts - 1.0) - 1
    while p >= 0 and th_ids[p] in idset:
        p -= 1
    if p < 0 or ts - th_ts[p] > 1800:
        continue
    sq = E @ T[p]
    band = np.digitize(ts - tts, AGE_EDGES)
    valid = tts < ts; valid[mem] = False
    ev = {"C1": [], "C2": [], "C3": []}
    for i, j in combinations(range(len(mem)), 2):
        a, b = mem[i], mem[j]
        if abs(tts[a] - tts[b]) < DAY:
            continue
        real = coh(a, np.array([b]))[0]
        if np.isnan(real):
            continue
        same_origin.append(int(org[a] == org[b]))
        sa = E @ E[a]
        valid_far = valid & (np.abs(tts - tts[a]) >= DAY)
        c1 = valid_far & (band == band[b]) & (np.abs(sq - sq[b]) <= 0.02)
        c2 = c1 & (org == org[b])
        c3 = c2 & (np.abs(sa - sa[b]) <= 0.02)
        for name, mask in (("C1", c1), ("C2", c2), ("C3", c3)):
            cand = np.flatnonzero(mask)
            if len(cand) < 3:
                continue
            sub = nrng.choice(cand, min(N_SUB, len(cand)), replace=False)
            m = np.nanmean(coh(a, sub)) if not np.isnan(coh(a, sub)).all() else np.nan
            if not np.isnan(m):
                ev[name].append(real - m)
        if len(dump) < 400:
            dump.append((int(a), int(b), float(real), src, float(sa[b])))
    rows.append({k: (float(np.mean(v)) if v else None) for k, v in ev.items()} | {"source": src})

res = {"n_events_sampled": MAX_EVENTS, "n_events_with_query": len(rows),
       "share_long_pairs_same_origin": round(float(np.mean(same_origin)), 4), "n_long_pairs": len(same_origin)}
for name in ("C1", "C2", "C3"):
    for srcsel in ("ALL", "monologue", "wandering", "follow", "study_note", "curiosity"):
        d = np.array([r[name] for r in rows if r[name] is not None and (srcsel == "ALL" or r["source"] == srcsel)])
        if len(d) >= 30:
            se = d.std(ddof=1) / np.sqrt(len(d))
            res[f"{name}|{srcsel}"] = {"n_events": len(d), "mean_real_minus_substitute": round(float(d.mean()), 4),
                                       "z": round(float(d.mean() / se), 2)}
json.dump(res, open(OUT / "R1_posthoc_result.json", "w"), indent=1)
print(json.dumps(res, indent=1))
pick = rng.sample(dump, 8)
lab_names = ["place", "weather", "fire", "light", "standpoint", "cat_at", "held", "sounds", "quad"]
inv = [{v: k for k, v in d.items()} for d in vocab]
for a, b, real, src, sab in pick:
    print(f"--- src={src} coh={real:.2f} cos={sab:.2f} gap_days={abs(tts[a] - tts[b]) / DAY:.1f}")
    for x in (a, b):
        c = conn.execute("SELECT origin, substr(content,1,220) FROM memory_fragments WHERE fragment_id=?",
                         (pool_ids[x],)).fetchone()
        labs = {n: (inv[k][codes[x][k]] if codes[x][k] >= 0 else None) for k, n in enumerate(lab_names)}
        print("  ", c[0], "|", c[1].replace("\n", " "), "|", labs)
conn.close()
