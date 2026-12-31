"""J-4646: lens-2 circularity replay. Read-only on live data; no language model; CPU embedder only.

Pre-registered bar (set in the job before any run): lens 2 is NOT circular only if the true day/night fact beats
BOTH a random unit vector and a neutral sentence by >= 0.005 in usage delta (mean cos to the next thought of the
ids the lens adds, minus the greedy-only ids it drops), paired, p < 0.01.
Query: the whole text is rebuilt from training/perception.jsonl (raw_input + perception summary, as the
orchestrator builds it) by matching the 90 chars the shadow row kept; falls back to the 90 chars.
Approximations: pool = current matrix cut to fragments written before
the row; importance / cold / layer are current values.

usage: python J-4646_lens2_circularity.py <live data dir> <out.json> [--limit N]
"""
import json, os, sys, sqlite3, time, bisect
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ["HF_HUB_OFFLINE"] = "1"
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
import numpy as np  # noqa: E402
from core import associative_recall as ar  # noqa: E402
from core.memory.store import _embed  # noqa: E402

DATA = Path(sys.argv[1])
OUT = Path(sys.argv[2])
LIMIT = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 0
NEUTRAL = "A chair stands next to the table."
N_RANDOM = 3


def stamp():
    out = {}
    for n in ("associative_recall_lens1_shadow.jsonl", "associative_recall_lens2_shadow.jsonl",
              "embedding_matrix.npz", "monologue_log.jsonl", "memory/nascence.db", "assoc_seed_share_shadow.jsonl"):
        p = DATA / n
        out[n] = [p.stat().st_size, p.stat().st_mtime_ns] if p.exists() else None
    return out


canary_before = stamp()

# pool, sorted by write time so "what existed at ts" is a prefix view
z = np.load(DATA / "embedding_matrix.npz", allow_pickle=False)
M0, ids0 = z["M"].astype(np.float32), [str(x) for x in z["ids"]]
con = sqlite3.connect(f"file:{(DATA / 'memory' / 'nascence.db').as_posix()}?mode=ro", uri=True)
con.row_factory = sqlite3.Row
meta = {r["fragment_id"]: r for r in con.execute(
    "SELECT fragment_id, importance, timestamp, cold, chapter_id, origin, kind FROM memory_fragments "
    "WHERE embedding IS NOT NULL AND origin != 'system_note' AND temp != 'hidden' AND layer != 'dormant'")}
keep = sorted((i for i, f in enumerate(ids0) if f in meta), key=lambda i: float(meta[ids0[i]]["timestamp"] or 0))
M = M0[keep]
del M0, z
ids = [ids0[i] for i in keep]
tsv = [float(meta[f]["timestamp"] or 0) for f in ids]
ts_arr = np.asarray(tsv)
imp = np.asarray([float(meta[f]["importance"] or 0.5) for f in ids], dtype=np.float32)
walled = np.asarray([bool(meta[f]["cold"]) or meta[f]["chapter_id"] is not None for f in ids], dtype=bool)
origin = [meta[f]["origin"] or "lived" for f in ids]
self_gist = np.asarray([meta[f]["origin"] == "gist" and meta[f]["kind"] == "self" for f in ids], dtype=bool)
pos = {f: i for i, f in enumerate(ids)}

_nb_cache: dict = {}


class CachedM(np.ndarray):
    """Memoises `pool @ pool[node]` within one row, so the eight arms do not repeat the same neighbour products."""
    def __matmul__(self, o):
        base = np.asarray(self)
        if base.ndim == 2 and isinstance(o, np.ndarray) and o.ndim == 1 and base.shape[0] > 2000:
            p = o.__array_interface__["data"][0]
            lo = base.__array_interface__["data"][0]
            if lo <= p < lo + base.nbytes:
                v = _nb_cache.get(p)
                if v is None:
                    v = _nb_cache[p] = base @ np.asarray(o)
                return v
        return base @ np.asarray(o)


def load_jsonl(p):
    with open(p, encoding="utf-8") as f:
        for line in f:
            try:
                yield json.loads(line)
            except ValueError:
                continue


l2 = list(load_jsonl(DATA / "associative_recall_lens2_shadow.jsonl"))
shadow = {r["ts"]: r for r in l2 if r.get("kind") != "lens_usage" and r.get("energy_norm") == "minmax"}
usage = [r for r in l2 if r.get("kind") == "lens_usage" and r.get("parent_ts") in shadow]
mono = [(r["ts"], r.get("thought") or "") for r in load_jsonl(DATA / "monologue_log.jsonl")]
mono.sort()
mono_ts = [m[0] for m in mono]
full_q: dict = {}
for d in load_jsonl(DATA / "training" / "perception.jsonl"):
    raw = d.get("raw_input") or ""
    out = d.get("output")
    summ = out.get("summary") if isinstance(out, dict) else None
    q = f"{raw} {summ}" if summ else raw
    full_q.setdefault(q[:90], []).append((d["ts"], q))


def whole_query(s):
    c = [x for x in full_q.get(s["query"], []) if x[0] <= s["ts"]]
    return max(c)[1] if c else s["query"]


if LIMIT:
    usage = usage[:LIMIT]

facts = {"day": "It is daytime, light out.", "night": "It is the middle of the night, dark and quiet."}
assert ar._diurnal_fact_text(time.mktime((2026, 12, 1, 12, 0, 0, 0, 0, -1))) == ("day", facts["day"])
assert ar._diurnal_fact_text(time.mktime((2026, 12, 1, 2, 0, 0, 0, 0, -1))) == ("night", facts["night"])


def unit(v):
    return (v / np.linalg.norm(v)).astype(np.float32)


fact_vec = {k: unit(_embed(v)) for k, v in facts.items()}
neutral_vec = unit(_embed(NEUTRAL))

_current = {"vec": None}
ar._diurnal_fact_text = lambda now: ("arm", "arm")
ar._fact_embedding = lambda k, t: _current["vec"]

rows, mae, repro, repro_jac, t0 = [], [], [], [], time.time()
rebuilt = 0
skipped = {"no_thought": 0, "no_embed": 0, "empty_trail": 0}
for n_row, u in enumerate(usage):
    s = shadow[u["parent_ts"]]
    j = bisect.bisect_left(mono_ts, u["ts"])
    if j >= len(mono) or mono_ts[j] - u["ts"] > 120:
        skipped["no_thought"] += 1
        continue
    q = whole_query(s)
    rebuilt += q != s["query"]
    tv, qv = _embed(mono[j][1]), _embed(q)
    if tv is None or qv is None:
        skipped["no_embed"] += 1
        continue
    tv, qv = unit(tv), unit(qv)
    for r in (u.get("usage_new") or []) + (u.get("usage_greedy_only") or []):
        if r["fragment_id"] in pos:
            mae.append(abs(float(M[pos[r["fragment_id"]]] @ tv) - r["cos_sim"]))
    n = bisect.bisect_right(tsv, s["ts"])
    _nb_cache.clear()
    ar._cache.update(ts=float("inf"), M=M[:n].view(CachedM), ids=ids[:n], imp=imp[:n],
                     age=((s["ts"] - ts_arr[:n]) / 86400.0).astype(np.float32), walled=walled[:n],
                     origin=origin[:n], self_gist=self_gist[:n])
    trail = ar.recall_trail(qv)
    if not trail:
        skipped["empty_trail"] += 1
        continue
    gid = {t["fragment_id"] for t in trail}
    key = s["diurnal_fact"]
    rng = np.random.default_rng(4646 + n_row)
    arms = {"true": fact_vec[key], "opposite": fact_vec["night" if key == "day" else "day"],
            "neutral": neutral_vec, "nofact": None}
    for k in range(N_RANDOM):
        arms[f"random{k}"] = unit(rng.standard_normal(384))
    res = {}

    def score(name, out):
        aid = {t["fragment_id"] for t in out}
        new, lost = sorted(aid - gid), sorted(gid - aid)

        def mean(fs):
            v = [float(M[pos[f]] @ tv) for f in fs if f in pos]
            return float(np.mean(v)) if v else None

        a, b = mean(new[:12]), mean(lost[:12])     # the live log keeps at most 12 ids per side
        res[name] = {"new": new, "delta": None if a is None or b is None else a - b,
                     "trail": mean(sorted(aid))}

    for name, vec in arms.items():
        _current["vec"] = vec
        score(name, ar.recall_trail_fact_anchoring(qv, base=trail, now=s["ts"]))
    score("lens1", ar.recall_trail_spectral_diffusion(qv, base=trail))
    score("greedy", trail)
    logged, got = set(s.get("new_ids") or []), set(res["true"]["new"][:12])
    repro.append(logged == got)
    repro_jac.append(1.0 if not (logged | got) else len(logged & got) / len(logged | got))
    rows.append({"jaccard": repro_jac[-1], "ts": s["ts"], "fact": key, "logged_delta": u.get("delta"),
                 "arms": {k: {"n_new": len(v["new"]), "delta": v["delta"], "trail": v["trail"],
                              "same_as_true": v["new"] == res["true"]["new"]} for k, v in res.items()}})
    if (n_row + 1) % 25 == 0:
        print(n_row + 1, "/", len(usage), "rows", round(time.time() - t0), "s", flush=True)

from scipy.stats import wilcoxon  # noqa: E402


def paired(a, b, field="delta", subset=None):
    """a minus b on rows where both define `field`. 'random' = mean of the random draws."""
    def get(r, name):
        if name == "random":
            v = [r["arms"][f"random{k}"][field] for k in range(N_RANDOM)]
            v = [x for x in v if x is not None]
            return float(np.mean(v)) if v else None
        return r["arms"][name][field]

    d = []
    for r in rows:
        if subset and not subset(r):
            continue
        x, y = get(r, a), get(r, b)
        if x is not None and y is not None:
            d.append(x - y)
    if not d:
        return {"n": 0}
    d = np.asarray(d)
    p = float(wilcoxon(d).pvalue) if np.any(d != 0) else 1.0
    return {"n": len(d), "mean_diff": round(float(d.mean()), 5), "median_diff": round(float(np.median(d)), 5),
            "n_nonzero": int(np.sum(d != 0)), "p_wilcoxon": p}


arm_names = ["true", "opposite", "neutral", "random0", "random1", "random2", "nofact", "lens1"]
summary = {}
for a in arm_names:
    d = [r["arms"][a]["delta"] for r in rows if r["arms"][a]["delta"] is not None]
    summary[a] = {"n_delta": len(d), "mean_delta": round(float(np.mean(d)), 5) if d else None,
                  "share_positive": round(float(np.mean([x > 0 for x in d])), 3) if d else None,
                  "rows_adding": sum(1 for r in rows if r["arms"][a]["n_new"]),
                  "rows_identical_to_true": sum(1 for r in rows if r["arms"][a]["same_as_true"])}
comparisons = {f"true_vs_{x}": paired("true", x) for x in ("random", "neutral", "opposite", "nofact", "lens1")}
whole = {f"true_vs_{x}": paired("true", x, "trail") for x in ("random", "neutral", "opposite", "nofact", "lens1", "greedy")}
logged = [r["logged_delta"] for r in rows if r["logged_delta"] is not None]
bar = all(comparisons[k]["n"] and comparisons[k]["mean_diff"] >= 0.005 and comparisons[k]["p_wilcoxon"] < 0.01
          for k in ("true_vs_random", "true_vs_neutral"))
result = {"job": "J-4646", "usage_rows": len(usage), "rows_scored": len(rows), "skipped": skipped,
          "pool": len(ids), "neutral_sentence": NEUTRAL,
          "validation": {"cos_mae": round(float(np.mean(mae)), 5), "cos_pairs": len(mae),
                         "query_rebuilt_rows": rebuilt, "exact_repro_share": round(float(np.mean(repro)), 3),
                         "mean_jaccard_new_ids": round(float(np.mean(repro_jac)), 3)},
          "logged_mean_delta": round(float(np.mean(logged)), 5) if logged else None,
          "arms": summary, "paired_delta": comparisons, "paired_whole_trail_cos": whole,
          "paired_delta_day": {x: paired("true", x, subset=lambda r: r["fact"] == "day") for x in ("random", "neutral")},
          "paired_delta_night": {x: paired("true", x, subset=lambda r: r["fact"] == "night") for x in ("random", "neutral")},
          "faithful_rows_jaccard_ge_0.5": {x: paired("true", x, subset=lambda r: r["jaccard"] >= 0.5)
                                           for x in ("random", "neutral", "opposite", "nofact", "lens1")},
          "bar_met_not_circular": bool(bar), "canary_unchanged": canary_before == stamp(),
          "seconds": round(time.time() - t0)}
OUT.write_text(json.dumps(result, indent=1), encoding="utf-8")
print(json.dumps(result, indent=1))
