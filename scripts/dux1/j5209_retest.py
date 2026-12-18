"""J-5209 Part 2: the one held-out retest on the fixed conversion. J-5178 design (methods A, B, D, E, FROZEN questions, same code and settings),
graph = the validated Part 1 conversion, arms and controls as pre-registered in docs/lab/J-5209_data/PREREG.md.
Usage: python j5209_retest.py EDGES_PICKLE CAND_PICKLE DB_COPY_FILE OUT_JSON
Read-only: lab volumes, the pickles, a DB copy. No model call except the local CPU MiniLM embedder that j5178_run.py uses (obs and hyp vectors)."""
import collections, hashlib, json, math, os, pickle, sqlite3, sys, time
os.environ.setdefault("HF_HUB_OFFLINE", "1")
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
from j5178_common import Corpus, toks, STOP

EDGES_PKL, CAND_PKL, DB, OUT = sys.argv[1:5]
VOL = "docs/lab/dux1_phase0/volumes"; QF = "docs/lab/J-5178_data/questions_frozen.json"
raw = open(QF, encoding="utf-8").read()
assert hashlib.sha256(raw.encode()).hexdigest() == open(QF.replace(".json", ".sha256")).read().split()[0], "frozen file changed"
Q = json.loads(raw)["questions"]
T0 = time.time()
c = Corpus(VOL)
KS = (5, 10, 20); RADIUS = 3600.0; POOL = 200
import warnings; warnings.filterwarnings("ignore")
from sentence_transformers import SentenceTransformer
model = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", device="cpu")
need = [i for i in c.ids if i not in c.emb]
vec = dict(c.emb)
for i0 in range(0, len(need), 256):
    b = need[i0:i0 + 256]
    for r, v in zip(b, model.encode([c.text[r] for r in b], normalize_embeddings=True)):
        vec[r] = v.astype(np.float64)
cand_ids = {t: [i for i in c.ids if c.typ[i] == t] for t in ("frag", "obs", "hyp")}
INFO = {"stored_vectors_used": len(c.emb), "recomputed_minilm_vectors": len(need), "npz_read": False}

# ---------------- A, B, T (verbatim J-5178 code)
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
M = {t: np.vstack([vec[i] for i in cand_ids[t]]) for t in ("frag", "obs")}
def run_B(q):
    qv = vec[q["query_id"]]; s = M[q["cand_type"]] @ qv; ids = cand_ids[q["cand_type"]]
    return sorted(((ids[k], float(s[k])) for k in range(len(ids)) if ids[k] != q["query_id"]), key=lambda x: (-x[1], x[0]))
tsl = sorted((c.ts[i], i) for i in c.ids if c.ts.get(i) is not None); tv = np.array([x[0] for x in tsl])
def route_time(q):
    t0 = c.ts.get(q["query_id"])
    if t0 is None: return []
    lo, hi = np.searchsorted(tv, t0 - RADIUS), np.searchsorted(tv, t0 + RADIUS, side="right")
    out = [(i, 1 - abs(t - t0) / RADIUS) for t, i in tsl[lo:hi] if i != q["query_id"] and c.typ[i] == q["cand_type"]]
    return sorted(out, key=lambda x: (-x[1], x[0]))[:POOL]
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
    ids = [i for i, _ in L]; o = {}
    for k in KS:
        h = len(set(ids[:k]) & truth); o["P@%d" % k] = h / k; o["R@%d" % k] = h / len(truth) if truth else None; o["hit@%d" % k] = int(h > 0)
    return o

# ---------------- the edge universe
P = pickle.load(open(EDGES_PKL, "rb"))
CAND = pickle.load(open(CAND_PKL, "rb"))
lab = sqlite3.connect("file:%s?mode=ro" % os.path.join(VOL, "projection.sqlite").replace("\\", "/"), uri=True)
lab_rows = lab.execute("SELECT e.src,e.dst,e.t,e.by,r.volume FROM edge e LEFT JOIN rec r ON r.id=e.rel_id AND r.current=1").fetchall()
lab.close()
names = {}
def nid(x):
    k = names.get(x)
    if k is None:
        k = names[x] = len(names)
    return k
S, Dd, TT, BY, GRP, SHD, SRC = [], [], [], [], [], [], []
def add(s, d, t, by, grp, shadow=False, source=None):
    S.append(nid(s)); Dd.append(nid(d)); TT.append(t); BY.append(by or ""); GRP.append(grp); SHD.append(shadow); SRC.append(source or "")
for i in c.ids: nid(i)
for s, d, t, by, vol in lab_rows:
    add(s, d, t, by, "lab_all")                                    # R0: every lab edge
    if vol in ("world", "links", "concepts"): add(s, d, t, by, "lab_nonmem")
link_grp = {"DISTILLED_FROM": "dist", "DUPLICATE_OF": "dup", "RELATES_TO": "rel"}
der_grp = {"DERIVED_FROM": "dfrom", "MEMBER_OF_CHAPTER": "chap", "IN_ENCOUNTER": "encr"}
for rid, t, a, b, by, vol, status in P["rels"]:
    if vol == "memory":
        g = "edge" if rid.startswith("edge:") else link_grp[t]
        add(a, b, t, by, g)
    elif vol == "links": add(a, b, t, by, "rule")
    elif vol == "context": add(a, b, t, by, "atm")
    elif vol == "derived": add(a, b, t, by, der_grp[t])
    elif vol == "serving":
        sh, src = P["serve"][b]
        add(a, b, t, by, "served", sh, src)
for bid, mem in P["members"].items():
    for m in mem: add(m, bid, "MEMBER_OF", P["brackets"].get(bid), "edge")
for fid, ts in CAND["candidate_pairs"]:
    add("frag:" + fid, "moment:%r" % (ts,), "AT_MOMENT", "script", "atm_cand")
N = len(names)
S = np.array(S, dtype=np.int64); Dd = np.array(Dd, dtype=np.int64); TT = np.array(TT); BY = np.array(BY); GRP = np.array(GRP)
SHD = np.array(SHD, dtype=bool); SRC = np.array(SRC)
COST = np.where(TT == "MEMBER_OF", 2.0, 1.0)
node_names = [None] * N
for k, v in names.items(): node_names[v] = k
is_dream = np.array([n.startswith(("dream:", "br:part_of:dream")) for n in node_names], dtype=bool)
is_outfrag = np.array([n.startswith("frag:") and n not in c.text for n in node_names], dtype=bool)
typ_code = np.zeros(N, dtype=np.int8)
for i, t in c.typ.items(): typ_code[names[i]] = {"frag": 1, "obs": 2, "hyp": 3}[t]
CODE = {"frag": 1, "obs": 2, "hyp": 3}
INFO["nodes"] = N; INFO["edges_all_groups"] = int(len(S))
INFO["edges_by_group"] = {g: int((GRP == g).sum()) for g in sorted(set(GRP.tolist()))}
print("edges", INFO["edges_by_group"], "nodes", N, "%.0fs" % (time.time() - T0), flush=True)

BASE = {"edge", "lab_nonmem"}
SPEC = {
    "R0": {"groups": {"lab_all"}},
    "a0": {"groups": {"edge"}},
    "a": {"groups": {"dist", "dup", "rel", "rule"}},
    "a_off": {"groups": {"rule"}},
    "d_dist": {"groups": {"rule", "dist"}}, "d_rel": {"groups": {"rule", "rel"}}, "d_dup": {"groups": {"rule", "dup"}},
    "d_clean": {"groups": {"dist", "rel", "rule"}},
    "b": {"groups": {"dist", "dup", "rel", "rule", "atm"}},
    "b_in": {"groups": {"dist", "dup", "rel", "rule", "atm", "atm_cand"}},
    "b_X": {"groups": {"dist", "dup", "rel", "rule", "atm"}, "X": True},
    "c": {"groups": {"dist", "dup", "rel", "rule", "served"}},
    "c_ns": {"groups": {"dist", "dup", "rel", "rule", "served"}, "no_shadow": True},
    "c_nd": {"groups": {"dist", "dup", "rel", "rule", "served"}, "no_dream": True},
    "c_nsnd": {"groups": {"dist", "dup", "rel", "rule", "served"}, "no_shadow": True, "no_dream": True},
    "e": {"groups": {"dist", "dup", "rel", "rule", "dfrom", "chap", "encr"}},
    "f": {"groups": {"dist", "dup", "rel", "rule", "atm", "served", "dfrom", "chap", "encr"}},
    "a_sc": {"groups": {"dist", "dup", "rel", "rule"}, "closed": True},
    "a0_sc": {"groups": {"edge"}, "closed": True},
    "f_sc": {"groups": {"dist", "dup", "rel", "rule", "atm", "served", "dfrom", "chap", "encr"}, "closed": True},
}
def arm_mask(name):
    sp_ = SPEC[name]
    if name == "R0": return GRP == "lab_all"
    m = np.isin(GRP, list(BASE | sp_["groups"]))
    if sp_.get("no_shadow"): m &= ~((GRP == "served") & SHD)
    if sp_.get("no_dream"): m &= ~((GRP == "served") & (SRC == "dream"))
    if sp_.get("closed"): m &= ~(is_outfrag[S] | is_outfrag[Dd])
    return m
FAM_DROP = {"H": lambda: TT == "SUPPORTS", "DR": lambda: is_dream[S] | is_dream[Dd], "DP": lambda: is_dream[S] | is_dream[Dd],
            "OB": lambda: np.isin(TT, ["OBSERVATION_OF", "SAME_IN", "DISPUTED"]), "DAN": lambda: BY == "script", "CTL": lambda: np.zeros(len(S), dtype=bool)}

class G:
    def __init__(self, sel):
        s, d, w = S[sel], Dd[sel], COST[sel]
        a = np.minimum(s, d); b = np.maximum(s, d); key = a * N + b
        order = np.argsort(key, kind="stable"); key = key[order]; cs = w[order]
        idx = np.flatnonzero(np.r_[True, key[1:] != key[:-1]])
        mc = np.minimum.reduceat(cs, idx) if len(cs) else cs
        ua, ub = a[order][idx], b[order][idx]
        r = np.r_[ua, ub]; cc = np.r_[ub, ua]; ww = np.r_[mc, mc]
        A = sp.csr_matrix((np.ones(len(r)), (r, cc)), shape=(N, N)); deg = np.asarray(A.sum(1)).ravel()
        self.PT = (sp.diags(np.where(deg > 0, 1 / np.maximum(deg, 1), 0)) @ A).T.tocsr(); self.C = sp.csr_matrix((ww, (r, cc)), shape=(N, N))
        self.pairs = int(len(ua))
def route_graph(g, q):
    s = names[q["query_id"]]; tc = CODE[q["cand_type"]]
    v0 = np.zeros(N); v0[s] = 1; v = v0.copy()
    for _ in range(3): v = 0.7 * (g.PT @ v) + 0.3 * v0
    v[s] = 0
    nz = np.nonzero(v)[0]; nz = nz[typ_code[nz] == tc]
    dif = [(node_names[k], float(v[k])) for k in nz]
    dist = dijkstra(g.C, directed=False, indices=s, limit=6.0)
    fin = np.nonzero(np.isfinite(dist))[0]; fin = fin[(fin != s) & (typ_code[fin] == tc)]
    br = [(node_names[k], 1 / (1 + dist[k])) for k in fin]
    f = lambda L: sorted(L, key=lambda x: (-x[1], x[0]))[:POOL]
    return f(dif), f(br)

# ---------------- X_ctx route (secondary): equal felt-coordinate values from fragment_context
XCOLS = ("place", "standpoint", "weather", "light_band", "daylight", "cat_at", "held", "sounds", "smells")
cn = sqlite3.connect("file:%s?mode=ro" % DB.replace("\\", "/"), uri=True)
pool_frag = [i[5:] for i in cand_ids["frag"]]
CTX = {}
for i0 in range(0, len(pool_frag), 400):
    part = pool_frag[i0:i0 + 400]
    for r in cn.execute("SELECT fragment_id,%s FROM fragment_context WHERE fragment_id IN (%s)" % (",".join(XCOLS), ",".join("?" * len(part))), part):
        CTX["frag:" + r[0]] = r[1:]
INFO["pool_fragments_with_context_row"] = len(CTX)
# flagged edges touching the pool (count only)
flag_ids = {r[0] for r in cn.execute("SELECT edge_id FROM memory_edge_flags")}
fl = 0
for i0 in range(0, len(pool_frag), 400):
    part = pool_frag[i0:i0 + 400]
    for (eid,) in cn.execute("SELECT edge_id FROM memory_edges WHERE (src_kind='fragment' AND src_id IN (%s)) OR (dst_kind='fragment' AND dst_id IN (%s))" % (",".join("?" * len(part)), ",".join("?" * len(part))), part + part):
        fl += int(eid in flag_ids)
INFO["flagged_edges_touching_pool"] = fl
cn.close()
def route_X(q):
    if q["cand_type"] != "frag" or q["query_id"] not in CTX: return []
    qc = CTX[q["query_id"]]; t0 = c.ts.get(q["query_id"]); out = []
    for i in cand_ids["frag"]:
        if i == q["query_id"] or i not in CTX: continue
        sc = sum(1 for a, b in zip(qc, CTX[i]) if a is not None and a == b)
        if sc: out.append((i, sc + (1 - min(abs(c.ts[i] - t0), 1e6) / 1e6)))
    return sorted(out, key=lambda x: (-x[1], x[0]))[:POOL]

# ---------------- run
AB = {}
for q in Q:
    A = run_A(q); B = run_B(q); AB[q["qid"]] = (A, B, route_time(q), route_X(q))
res = {}
for arm in SPEC:
    t1 = time.time()
    base = arm_mask(arm); GR = {}
    def graph(fam, hold):
        k = fam if hold else "full"
        if k not in GR: GR[k] = G(base & ~FAM_DROP[fam]()) if hold else G(base)
        return GR[k]
    rows = []
    for q in Q:
        truth = set(q["truth"]); A, B, Th, Xr = AB[q["qid"]]
        difh, brh = route_graph(graph(q["family"], True), q); diff_, brf = route_graph(graph(q["family"], False), q)
        Dh = fuse_minmax([Th, difh, brh]); Df = fuse_minmax([Th, diff_, brf])
        L = {"A": A, "B": B, "D_hold": Dh, "D_full": Df, "E_hold": rrf([A, B, Dh]), "E_full": rrf([A, B, Df]), "T_time": Th,
             "G_diffusion_hold": difh, "G_bridge_hold": brh, "G_diffusion_full": diff_, "G_bridge_full": brf}
        if SPEC[arm].get("X"):
            DhX = fuse_minmax([Th, difh, brh, Xr]); L["D_hold_X"] = DhX; L["E_hold_X"] = rrf([A, B, DhX]); L["X_ctx"] = Xr
        row = {"qid": q["qid"], "family": q["family"], "class": q["class"], "n_truth": len(truth),
               "m": {k: metr(v, truth) for k, v in L.items()},
               "top10": {k: [i for i, _ in v[:10]] for k, v in L.items() if k in ("A", "B", "D_hold", "E_hold", "T_time", "D_hold_X")},
               "fires": {"A": len(A) > 0, "B_top1cos": B[0][1], "D_graph_hold": bool(difh or brh), "D_graph_full": bool(diff_ or brf), "D_time": bool(Th), "X": bool(Xr)}}
        rows.append(row)
    res[arm] = {"rows": rows, "edges_selected": int(base.sum()), "pairs_full_graph": GR["full"].pairs if "full" in GR else None}
    print(arm, "edges", int(base.sum()), "%.0fs" % (time.time() - t1), flush=True)
json.dump({"info": INFO, "arms": res, "spec": {k: {kk: (sorted(vv) if isinstance(vv, set) else vv) for kk, vv in v.items()} for k, v in SPEC.items()}}, open(OUT, "w"), indent=0)
print("done %.0fs" % (time.time() - T0))
