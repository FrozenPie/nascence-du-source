"""J-5211 step 5: run A, B, D, E, T_time and the arms on the FROZEN new question set, candidates = all 200,715 fragments of the DB copy.
J-5178/J-5209 methods and settings (BM25 formula, stored-vector cosine, +-3600 s time route, diffusion 3 steps 0.7/0.3, bridge limit 6.0, min-max fusion, RRF k=60),
re-implemented at database scale (BM25 as a sparse matrix with the identical formula; A and B lists truncated at depth 1000 for the RRF, a scale deviation stated in the report).
No model call: stored embeddings only. Read-only on the DB copy and the pickles.
Usage: python j5211_retest.py DB_COPY EDGES_PKL CAND_PKL QUESTIONS_JSON OUT_JSON   (the sha256 sidecar next to QUESTIONS_JSON is checked)"""
import collections, hashlib, json, math, os, pickle, sys, time
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
from j5178_common import toks, STOP
import j5211_common as K

DB, EDGES, CAND, QF, OUT = sys.argv[1:6]
raw = open(QF, encoding="utf-8").read()
assert hashlib.sha256(raw.encode()).hexdigest() == open(QF.replace(".json", ".sha256")).read().split()[0], "frozen question file changed"
Q = json.loads(raw)["questions"]
T0 = time.time()
KS = (5, 10, 20); RADIUS = 3600.0; POOL = 200; DEPTH = 1000
F, _E = K.load_frags(DB)
ids = sorted(F)                       # candidate order = id order (ties break by id)
ix = {f: i for i, f in enumerate(ids)}
N = len(ids)
ts = np.array([F[f]["ts"] if F[f]["ts"] is not None else np.nan for f in ids])
origin = np.array([F[f]["origin"] or "" for f in ids])
conn = K.ro(DB)
M = np.zeros((N, 384), dtype=np.float32)
cur = conn.execute("SELECT fragment_id,embedding FROM memory_fragments")
for fid, b in cur:
    v = np.frombuffer(b, dtype=np.float32)
    n = np.linalg.norm(v)
    M[ix["frag:" + fid]] = v / n if n > 0 else v
conn.close()
print("loaded", N, "%.0fs" % (time.time() - T0), flush=True)

# ---- A: BM25 as a sparse matrix, formula identical to J-5178
def bm_tokens(s): return [w for w in toks(s) if len(w) >= 4 and w not in STOP]
import array
vocab = {}; rows_, cols_, vals_ = array.array('l'), array.array('l'), array.array('d')
dl = np.zeros(N)
tfs = []
for i, f in enumerate(ids):
    c = collections.Counter(bm_tokens(F[f]["text"]))
    dl[i] = sum(c.values()); tfs.append(c)
avg = dl.mean() or 1.0
df = collections.Counter()
for c in tfs: df.update(c.keys())
for i, c in enumerate(tfs):
    for w, n in c.items():
        t = vocab.setdefault(w, len(vocab))
        rows_.append(t); cols_.append(i); vals_.append(n * 2.2 / (n + 1.2 * (.25 + .75 * dl[i] / avg)))
W = sp.csr_matrix((np.frombuffer(vals_, dtype=np.float64), (np.frombuffer(rows_, dtype=np.int64 if rows_.itemsize == 8 else np.int32), np.frombuffer(cols_, dtype=np.int64 if cols_.itemsize == 8 else np.int32))), shape=(len(vocab), N))
idf = np.zeros(len(vocab))
for w, t in vocab.items(): idf[t] = math.log(1 + (N - df[w] + .5) / (df[w] + .5))
del tfs, rows_, cols_, vals_
print("bm25 built", len(vocab), "terms %.0fs" % (time.time() - T0), flush=True)

def topk(score, q, depth):
    """score: dense N vector; exclude q; candidates with score>0 (A) or all (B); order (-score, id index)."""
    s = score.copy(); s[q] = -np.inf
    k = min(depth, N - 1)
    part = np.argpartition(-s, k)[:k + 50] if k + 50 < N else np.arange(N)
    part = part[np.isfinite(s[part])]
    order = np.lexsort((part, -s[part]))
    return [(ids[j], float(s[j])) for j in part[order][:depth]]
def run_A(q):
    qi = ix[q["query_id"]]; t = [vocab[w] for w in set(bm_tokens(q["query_text"])) if w in vocab]
    if not t: return []
    s = np.asarray(W[t].multiply(idf[t][:, None]).sum(axis=0)).ravel()
    s[qi] = 0
    nz = np.flatnonzero(s > 0)
    if not len(nz): return []
    order = np.lexsort((nz, -s[nz]))
    return [(ids[j], float(s[j])) for j in nz[order][:DEPTH]]
def run_B(q):
    qi = ix[q["query_id"]]
    return topk(M @ M[qi], qi, DEPTH)
tvalid = np.flatnonzero(~np.isnan(ts)); tord = tvalid[np.argsort(ts[tvalid], kind="stable")]; tv = ts[tord]
def window(qi):
    t0 = ts[qi]
    if np.isnan(t0): return np.array([], dtype=int)
    lo, hi = np.searchsorted(tv, t0 - RADIUS), np.searchsorted(tv, t0 + RADIUS, side="right")
    w = tord[lo:hi]
    return w[w != qi]
def route_time(q):
    qi = ix[q["query_id"]]; w = window(qi)
    if not len(w): return []
    sc = 1 - np.abs(ts[w] - ts[qi]) / RADIUS
    order = np.lexsort((w, -sc))[:POOL]
    return [(ids[w[j]], float(sc[j])) for j in order]
def fuse_minmax(parts):
    sc = collections.defaultdict(float)
    for p in parts:
        if not p: continue
        hi, lo = max(s for _, s in p), min(s for _, s in p)
        for i, s in p: sc[i] += (s - lo) / (hi - lo) if hi > lo else 1.0
    return sorted(sc.items(), key=lambda x: (-x[1], x[0]))
def rrf(lists, k=60):
    sc = collections.defaultdict(float)
    for L in lists:
        for r, (i, _) in enumerate(L): sc[i] += 1 / (k + r + 1)
    return sorted(sc.items(), key=lambda x: (-x[1], x[0]))
def metr(L, truth):
    idl = [i for i, _ in L]; o = {}
    for k in KS:
        h = len(set(idl[:k]) & truth); o["P@%d" % k] = h / k; o["R@%d" % k] = h / len(truth) if truth else None; o["hit@%d" % k] = int(h > 0)
    return o

# ---- analytic nulls (oracle-informed: use the truth's majority origin)
def hit_null(n, t, k):
    if n <= 0 or t <= 0: return 0.0
    k = min(k, n)
    if n - t < k: return 1.0
    return 1.0 - math.exp(math.lgamma(n - t + 1) - math.lgamma(k + 1) - math.lgamma(n - t - k + 1) - (math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)))
def null_metrics(q):
    qi = ix[q["query_id"]]; tr = [ix[t] for t in q["truth"]]; oc = q["truth_origin"]
    S = np.flatnonzero(origin == oc); S = S[S != qi]
    inS = {int(x) for x in S}; tS = sum(1 for t in tr if t in inS); nS = len(S)
    Sw = np.intersect1d(S, window(qi)); nW = len(Sw); tW = sum(1 for t in tr if t in set(Sw.tolist()))
    out = {}
    for name, n, t in (("null_origin", nS, tS), ("null_origin_window", nW, tW)):
        m = {}
        for k in KS:
            kk = min(k, n) if n else 0
            m["P@%d" % k] = (t / n) if n else 0.0
            m["R@%d" % k] = (kk * t / n) / len(tr) if n else 0.0
            m["hit@%d" % k] = hit_null(n, t, k)
        out[name] = m; out[name + "_sizes"] = {"n": n, "truth_in": t}
    return out

# ---- the edge universe
P = pickle.load(open(EDGES, "rb")); C = pickle.load(open(CAND, "rb"))
names = {f: i for i, f in enumerate(ids)}
def nid(x):
    k = names.get(x)
    if k is None: k = names[x] = len(names)
    return k
S_, D_, TT, BY, GRP, SHD, SRC = [], [], [], [], [], [], []
def add(s, d, t, by, grp, shadow=False, source=None):
    S_.append(nid(s)); D_.append(nid(d)); TT.append(t); BY.append(by or ""); GRP.append(grp); SHD.append(shadow); SRC.append(source or "")
link_grp = {"DISTILLED_FROM": "Ld", "DUPLICATE_OF": "Lu", "RELATES_TO": "Lr"}
der_grp = {"DERIVED_FROM": "DF", "MEMBER_OF_CHAPTER": "CH", "IN_ENCOUNTER": "EN"}
for rid, t, a, b, by, vol, status in P["rels"]:
    if vol == "memory": add(a, b, t, by, "base" if rid.startswith("edge:") else link_grp[t])
    elif vol == "links": add(a, b, t, by, "base")
    elif vol == "context": add(a, b, t, by, "MO")
    elif vol == "derived": add(a, b, t, by, der_grp[t])
    elif vol == "serving":
        sh, src = P["serve"][b]; add(a, b, t, by, "SV", sh, src)
for bid, mem in P["members"].items():
    for m in mem: add(m, bid, "MEMBER_OF", P["brackets"].get(bid), "base")
for fid, tsx in C["candidate_pairs"]:
    add("frag:" + fid, "moment:%r" % (tsx,), "AT_MOMENT", "script", "MOc")
NN = len(names)
S_ = np.array(S_, dtype=np.int64); D_ = np.array(D_, dtype=np.int64); TT = np.array(TT); BY = np.array(BY); GRP = np.array(GRP)
SHD = np.array(SHD, dtype=bool); SRC = np.array(SRC)
COST = np.where(TT == "MEMBER_OF", 2.0, 1.0)
node_names = [None] * NN
for k, v in names.items(): node_names[v] = k
is_dream = np.array([n.startswith(("dream:", "br:part_of:dream")) for n in node_names], dtype=bool)
is_frag = np.zeros(NN, dtype=bool); is_frag[:N] = True
INFO = {"candidates": N, "nodes": NN, "edges_all_groups": int(len(S_)), "edges_by_group": {g: int((GRP == g).sum()) for g in sorted(set(GRP.tolist()))},
        "bm25_terms": len(vocab), "rrf_depth": DEPTH, "npz_read": False, "model_calls": 0}
print("edges", INFO["edges_by_group"], "nodes", NN, "%.0fs" % (time.time() - T0), flush=True)

BASE = {"base"}
SPEC = {"a": set(), "L": {"Ld", "Lr", "Lu"}, "Ld": {"Ld"}, "Lr": {"Lr"}, "Lu": {"Lu"}, "CH": {"CH"}, "EN": {"EN"}, "DF": {"DF"}, "MO": {"MO"}, "MOc": {"MO", "MOc"},
        "SV": {"SV"}, "SVns": {"SV"}, "SVnd": {"SV"}, "SVnsnd": {"SV"}, "F": {"Ld", "Lr", "Lu", "CH", "EN", "DF", "MO", "SV"}}
def arm_mask(name):
    m = np.isin(GRP, list(BASE | SPEC[name]))
    if name in ("SVns", "SVnsnd"): m &= ~((GRP == "SV") & SHD)
    if name in ("SVnd", "SVnsnd"): m &= ~((GRP == "SV") & (SRC == "dream"))
    return m
FAM_DROP = {"TI": lambda: TT == "TRANSFORMED_INTO", "DR": lambda: is_dream[S_] | is_dream[D_], "DP": lambda: is_dream[S_] | is_dream[D_],
            "KP": lambda: TT == "KEPT_FROM", "SRC": lambda: np.zeros(len(S_), dtype=bool)}

class G:
    def __init__(self, sel):
        s, d, w = S_[sel], D_[sel], COST[sel]
        a = np.minimum(s, d); b = np.maximum(s, d); key = a * NN + b
        order = np.argsort(key, kind="stable"); key = key[order]; cs = w[order]
        idx = np.flatnonzero(np.r_[True, key[1:] != key[:-1]])
        mc = np.minimum.reduceat(cs, idx) if len(cs) else cs
        ua, ub = a[order][idx], b[order][idx]
        r = np.r_[ua, ub]; cc = np.r_[ub, ua]; ww = np.r_[mc, mc]
        A = sp.csr_matrix((np.ones(len(r)), (r, cc)), shape=(NN, NN)); deg = np.asarray(A.sum(1)).ravel()
        self.PT = (sp.diags(np.where(deg > 0, 1 / np.maximum(deg, 1), 0)) @ A).T.tocsr(); self.C = sp.csr_matrix((ww, (r, cc)), shape=(NN, NN))
def top_np(idx, vals, k):
    """top k by (-value, node index) over the candidate nodes idx; node index order = id order for fragments."""
    if len(idx) > k:
        thr = np.partition(-vals, k - 1)[k - 1]
        keep = -vals <= thr
        idx, vals = idx[keep], vals[keep]
    order = np.lexsort((idx, -vals))[:k]
    return [(node_names[idx[j]], float(vals[j])) for j in order]
def route_graph(g, q):
    s = ix[q["query_id"]]
    v0 = np.zeros(NN); v0[s] = 1; v = v0.copy()
    for _ in range(3): v = 0.7 * (g.PT @ v) + 0.3 * v0
    v[s] = 0
    nz = np.nonzero(v)[0]; nz = nz[is_frag[nz]]
    dif = top_np(nz, v[nz], POOL) if len(nz) else []
    dist = dijkstra(g.C, directed=False, indices=s, limit=6.0)
    fin = np.nonzero(np.isfinite(dist))[0]; fin = fin[(fin != s) & is_frag[fin]]
    br = top_np(fin, 1 / (1 + dist[fin]), POOL) if len(fin) else []
    return dif, br

# ---- run
AB = {}
for q in Q:
    AB[q["qid"]] = (run_A(q), run_B(q), route_time(q), null_metrics(q))
print("A, B, T, nulls done %.0fs" % (time.time() - T0), flush=True)
res = {}
for arm in SPEC:
    t1 = time.time(); base = arm_mask(arm); GR = {}
    rows = []
    for q in Q:
        fam = q["family"]
        if fam not in GR: GR[fam] = G(base & ~FAM_DROP[fam]())
        truth = set(q["truth"]); A, B, Th, nul = AB[q["qid"]]
        difh, brh = route_graph(GR[fam], q)
        Dh = fuse_minmax([Th, difh, brh])
        L = {"A": A, "B": B, "D_hold": Dh, "E_hold": rrf([A, B, Dh]), "T_time": Th, "G_diffusion_hold": difh, "G_bridge_hold": brh}
        rows.append({"qid": q["qid"], "family": fam, "class": q["class"], "n_truth": len(truth), "m": {k: metr(v, truth) for k, v in L.items()},
                     "top10": {k: [i for i, _ in L[k][:10]] for k in ("A", "B", "D_hold", "E_hold", "T_time")},
                     "graph_fires": bool(difh or brh)})
    res[arm] = {"rows": rows, "edges_selected": int(base.sum())}
    print(arm, "edges", int(base.sum()), "%.0fs" % (time.time() - t1), flush=True)
nulls = {q["qid"]: AB[q["qid"]][3] for q in Q}
json.dump({"info": INFO, "arms": res, "nulls": nulls, "spec": {k: sorted(v) for k, v in SPEC.items()}}, open(OUT, "w"))
print("done %.0fs" % (time.time() - T0))
