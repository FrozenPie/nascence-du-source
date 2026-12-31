"""J-5195 step 2 (copy of j5178_run.py with paths, CT/OBL held-out rules and an fe tag): run methods A (word match BM25), B (embedding), D (DuX1 relational routes), E (RRF) on the FROZEN questions.
Reads the lab volumes only. C (Du's recall path) is not run: see the report. Refuses to run if the frozen file changed."""
import collections, hashlib, json, math, os, sys
os.environ.setdefault("HF_HUB_OFFLINE", "1")
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
from j5178_common import Corpus, toks, STOP

VOL = "docs/lab/dux1_phase0/volumes"; QF = "docs/lab/J-5195_data/questions_frozen.json"
raw = open(QF, encoding="utf-8").read()
assert hashlib.sha256(raw.encode()).hexdigest() == open(QF.replace(".json", ".sha256")).read().split()[0], "frozen file changed"
Q = json.loads(raw)["questions"]
c = Corpus(VOL)
KS = (5, 10, 20); RADIUS = 3600.0; POOL = 200
import warnings; warnings.filterwarnings("ignore")
from sentence_transformers import SentenceTransformer
model = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", device="cpu")  # same model as stored vectors (cos 1.0 on 60 checked)
need = [i for i in c.ids if i not in c.emb]
vec = dict(c.emb)
for i0 in range(0, len(need), 256):
    b = need[i0:i0 + 256]
    for r, v in zip(b, model.encode([c.text[r] for r in b], normalize_embeddings=True)): vec[r] = v.astype(np.float64)

cand_ids = {t: [i for i in c.ids if c.typ[i] == t] for t in ("frag", "obs", "hyp")}
# ---- A: BM25
def bm_tokens(s): return [w for w in toks(s) if len(w) >= 4 and w not in STOP]
class BM25:
    def __init__(self, ids):
        self.ids = ids; self.tf = [collections.Counter(bm_tokens(c.text[i])) for i in ids]
        self.len = np.array([sum(t.values()) for t in self.tf], float); self.avg = self.len.mean() or 1
        self.df = collections.Counter(); [self.df.update(t.keys()) for t in self.tf]
        self.inv = collections.defaultdict(list)
        for k, t in enumerate(self.tf):
            for w, n in t.items(): self.inv[w].append((k, n))
    def search(self, q, exclude):
        N = len(self.ids); sc = collections.defaultdict(float)
        for w in set(bm_tokens(q)):
            if w not in self.inv: continue
            idf = math.log(1 + (N - self.df[w] + .5) / (self.df[w] + .5))
            for k, n in self.inv[w]: sc[k] += idf * n * 2.2 / (n + 1.2 * (.25 + .75 * self.len[k] / self.avg))
        out = [(self.ids[k], s) for k, s in sc.items() if self.ids[k] != exclude]
        return sorted(out, key=lambda x: (-x[1], x[0]))
bm = {t: BM25(cand_ids[t]) for t in ("frag", "obs")}
def run_A(q): return bm[q["cand_type"]].search(q["query_text"], q["query_id"])
# ---- B: embedding
M = {t: np.vstack([vec[i] for i in cand_ids[t]]) for t in ("frag", "obs")}
def run_B(q):
    qv = vec[q["query_id"]]; s = M[q["cand_type"]] @ qv; ids = cand_ids[q["cand_type"]]
    return sorted(((ids[k], float(s[k])) for k in range(len(ids)) if ids[k] != q["query_id"]), key=lambda x: (-x[1], x[0]))
# ---- D: graph + time
FAM_DROP = {"H": lambda s, d, t, b: t == "SUPPORTS",
            "DR": lambda s, d, t, b: any(x.startswith(("dream:", "br:part_of:dream")) for x in (s, d)),
            "DP": lambda s, d, t, b: any(x.startswith(("dream:", "br:part_of:dream")) for x in (s, d)),
            "OB": lambda s, d, t, b: t in ("OBSERVATION_OF", "SAME_IN", "DISPUTED"),
            "DAN": lambda s, d, t, b: b == "script", "CTL": lambda s, d, t, b: False,
            "OBL": lambda s, d, t, b: t in (("OBSERVATION_OF", "SAME_IN", "DISPUTED", "SUPPORTS") if os.environ.get("J5195_DROP_SUPPORTS") else ("OBSERVATION_OF", "SAME_IN", "DISPUTED")),
            "CT": lambda s, d, t, b: t in ("CORRESPONDENCE_WITH", "WROTE_TO", "RECEIVED_FROM")}
class Graph:
    def __init__(self, drop):
        pair = {}
        for s, d, t, b in c.edges:
            if drop and drop(s, d, t, b): continue
            cost = 2.0 if t == "MEMBER_OF" else 1.0
            k = (min(s, d), max(s, d)); pair[k] = min(pair.get(k, 9), cost)
        nodes = sorted({x for k in pair for x in k}); self.ix = {n: i for i, n in enumerate(nodes)}; self.nodes = nodes
        r = [self.ix[k[0]] for k in pair] + [self.ix[k[1]] for k in pair]; cc = [self.ix[k[1]] for k in pair] + [self.ix[k[0]] for k in pair]
        n = len(nodes); w = list(pair.values()) * 2
        A = sp.csr_matrix((np.ones(len(r)), (r, cc)), shape=(n, n)); deg = np.asarray(A.sum(1)).ravel()
        self.PT = (sp.diags(np.where(deg > 0, 1 / np.maximum(deg, 1), 0)) @ A).T.tocsr(); self.C = sp.csr_matrix((w, (r, cc)), shape=(n, n))
GR = {}
def graph(fam, hold):
    k = (fam if hold else "full")
    if k not in GR: GR[k] = Graph(FAM_DROP[fam] if hold else None)
    return GR[k]
tsl = sorted((c.ts[i], i) for i in c.ids if c.ts.get(i) is not None); tv = np.array([x[0] for x in tsl])
def route_time(q):
    t0 = c.ts.get(q["query_id"]); 
    if t0 is None: return []
    lo, hi = np.searchsorted(tv, t0 - RADIUS), np.searchsorted(tv, t0 + RADIUS, side="right")
    out = [(i, 1 - abs(t - t0) / RADIUS) for t, i in tsl[lo:hi] if i != q["query_id"] and c.typ[i] == q["cand_type"]]
    return sorted(out, key=lambda x: (-x[1], x[0]))[:POOL]
def route_graph(q, hold):
    g = graph(q["family"], hold); s = g.ix.get(q["query_id"])
    if s is None: return [], []
    v0 = np.zeros(len(g.nodes)); v0[s] = 1; v = v0.copy()
    for _ in range(3): v = 0.7 * (g.PT @ v) + 0.3 * v0
    v[s] = 0; dif = [(g.nodes[k], float(v[k])) for k in np.nonzero(v)[0] if c.typ.get(g.nodes[k]) == q["cand_type"]]
    dist = dijkstra(g.C, directed=False, indices=s, limit=6.0)
    br = [(g.nodes[k], 1 / (1 + dist[k])) for k in np.nonzero(np.isfinite(dist))[0] if k != s and c.typ.get(g.nodes[k]) == q["cand_type"]]
    f = lambda L: sorted(L, key=lambda x: (-x[1], x[0]))[:POOL]
    return f(dif), f(br)
def fuse_minmax(parts):
    sc = collections.defaultdict(float)
    for p in parts:
        if not p: continue
        hi, lo = max(s for _, s in p), min(s for _, s in p)
        for i, s in p: sc[i] += (s - lo) / (hi - lo) if hi > lo else 1.0
    return sorted(sc.items(), key=lambda x: (-x[1], x[0]))
def run_D(q, hold):
    dif, br = route_graph(q, hold); return fuse_minmax([route_time(q), dif, br]), dif, br
def rrf(lists, k=60):
    sc = collections.defaultdict(float)
    for L in lists:
        for r, (i, _) in enumerate(L): sc[i] += 1 / (k + r + 1)
    return sorted(sc.items(), key=lambda x: (-x[1], x[0]))
def metr(L, truth):
    ids = [i for i, _ in L]; o = {}
    for k in KS:
        h = len(set(ids[:k]) & truth); o["P@%d" % k] = h / k; o["R@%d" % k] = h / len(truth) if truth else None; o["hit@%d" % k] = int(h > 0)
    return o
res = []
for q in Q:
    truth = set(q["truth"]); A = run_A(q); B = run_B(q)
    Dh, difh, brh = run_D(q, True); Df, diff_, brf = run_D(q, False); Th = route_time(q)
    L = {"A": A, "B": B, "D_hold": Dh, "D_full": Df, "E_hold": rrf([A, B, Dh]), "E_full": rrf([A, B, Df]),
         "T_time": Th, "G_diffusion_hold": difh, "G_bridge_hold": brh, "G_diffusion_full": diff_, "G_bridge_full": brf}
    row = {"qid": q["qid"], "family": q["family"], "fe": q["fe"], "class": q["class"], "n_truth": len(truth),
           "m": {k: metr(v, truth) for k, v in L.items()}, "top10": {k: [i for i, _ in v[:10]] for k, v in L.items() if k in ("A", "B", "D_hold", "E_hold")}}
    row["fires"] = {"A": len(A) > 0, "B_top1cos": B[0][1], "B": B[0][1] >= 0.6, "D_graph_hold": bool(difh or brh), "D_graph_full": bool(diff_ or brf), "D_time": bool(Th),
                    "A_n": len(A)}
    res.append(row)
json.dump(res, open("docs/lab/J-5195_data/results%s.json" % ("_drop_supports" if os.environ.get("J5195_DROP_SUPPORTS") else ""), "w"), indent=1)
print("ok", len(res))
