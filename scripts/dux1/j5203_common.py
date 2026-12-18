import json, pickle, unicodedata, re, bisect, os, collections
import numpy as np
W = os.environ["J5203_W"]
def norm(s):
    s = unicodedata.normalize("NFC", s or "").replace("\r\n", "\n").replace("\r", "\n")
    return re.sub(r"\s+", " ", s).strip()
def load():
    D = pickle.load(open(os.path.join(W, "cache.pkl"), "rb"))
    D["mn"] = [norm(t) for t in D["mth"]]; D["fn"] = [norm(t) for t in D["fct"]]
    sj = json.load(open("docs/lab/J-5203_data/sample_frozen.json"))
    D["sample"] = set(sj["indices"])
    # own_moment_ts key: fragment -> moment (exact ts round 3, as Phase 0c); only unambiguous ts
    by_ts = collections.defaultdict(list)
    for i, t in enumerate(D["mts"]): by_ts[round(t, 3)].append(i)
    D["by_ts"] = by_ts
    return D

CUT = 220
def candidates(D, wmax=600.0):
    """For every moment: list of (frag_idx, dt) with fn startswith mn (equal or true prefix), |dt|<=wmax. No other filters."""
    order = sorted(range(len(D["fts"])), key=lambda k: D["fts"][k]); ts = [D["fts"][k] for k in order]
    out = [[] for _ in D["mn"]]
    for i, m in enumerate(D["mn"]):
        if not m: continue
        lo = bisect.bisect_left(ts, D["mts"][i] - wmax); hi = bisect.bisect_right(ts, D["mts"][i] + wmax)
        for p in range(lo, hi):
            f = order[p]
            if D["fn"][f].startswith(m): out[i].append((f, abs(ts[p] - D["mts"][i])))
    return out
def classify(D, cands, subset, W, origins, floor, cutonly=True):
    """Apply rule to ALL moments (so reverse-uniqueness sees every competitor), return {moment: (class, frag)} for moments in subset.
    Rule: candidate = equal text, or true prefix when raw thought length == CUT; len(norm) >= floor; |dt|<=W; origin in origins."""
    ok = {}
    for i, cl in enumerate(cands):
        m = D["mn"][i]
        if len(m) < floor: continue
        keep = [f for f, dt in cl if dt <= W and (origins is None or D["fori"][f] in origins) and (D["fn"][f] == m or (len(D["mth"][i]) == CUT) or not cutonly)]
        if keep: ok[i] = keep
    claim = collections.Counter(f for v in ok.values() for f in v)
    res = {}
    for i in subset:
        v = ok.get(i)
        if not v: res[i] = ("none", None)
        elif len(v) > 1: res[i] = ("ambig_forward", v)
        elif claim[v[0]] > 1: res[i] = ("ambig_reverse", v)
        else: res[i] = ("matched", v[0])
    return res
def own_truth(D, subset):
    T = collections.defaultdict(set)
    for f, own in enumerate(D["fown"]):
        if own is None: continue
        idx = D["by_ts"].get(round(own, 3))
        if idx and len(idx) == 1 and idx[0] in subset: T[idx[0]].add(f)
    return T
