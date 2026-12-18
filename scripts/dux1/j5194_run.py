"""J-5194 run: the J-5178 methods on the synthetic volumes, truth read from the frozen file (hash checked first).
A BM25, B embedding (offline MiniLM if present, else deterministic hashing), T time window, G diffusion + bridge,
D fused time+graph, E rank fusion A+B+D. Variants: graph held-out / full; time normal / scrambled / equalised.
  python scripts/dux1/j5194_run.py       (writes docs/lab/J-5194_data/results.json and tables.md)
"""
import collections, hashlib, json, math, os, random, sys
os.environ.setdefault("HF_HUB_OFFLINE", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
from j5178_common import Corpus, toks, STOP

D = "docs/lab/J-5194_data"; VOL = D + "/volumes"; QF = D + "/truth_frozen.json"
raw = open(QF, encoding="utf-8").read()
assert hashlib.sha256(raw.encode()).hexdigest() == open(D + "/truth_frozen.sha256").read().split()[0], "frozen truth changed"
Q = json.loads(raw)["questions"]
c = Corpus(VOL)
RADIUS, POOL = 3600.0, 200
EMB = "minilm"
try:
    import warnings; warnings.filterwarnings("ignore")
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", device="cpu")
    enc = lambda texts: model.encode(texts, normalize_embeddings=True)
except Exception:
    EMB = "hashing"
    def enc(texts):
        out = np.zeros((len(texts), 512))
        for r, t in enumerate(texts):
            ws = toks(t)
            for w in ws + [a + "_" + b for a, b in zip(ws, ws[1:])]:
                h = int(hashlib.md5(w.encode()).hexdigest(), 16); out[r, h % 512] += 1 if (h >> 9) & 1 else -1
        return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)
vec = dict(zip(c.ids, enc([c.text[i] for i in c.ids]).astype(np.float64)))
cand_ids = {t: [i for i in c.ids if c.typ[i] == t] for t in ("frag", "obs", "hyp")}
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
        return sorted(((self.ids[k], s) for k, s in sc.items() if self.ids[k] != exclude), key=lambda x: (-x[1], x[0]))
bm = {t: BM25(cand_ids[t]) for t in ("frag", "obs", "hyp")}
M = {t: np.vstack([vec[i] for i in cand_ids[t]]) for t in ("frag", "obs", "hyp")}
def run_A(q): return bm[q["cand"]].search(c.text[q["query"]], q["query"])
def run_B(q):
    s = M[q["cand"]] @ vec[q["query"]]; ids = cand_ids[q["cand"]]
    return sorted(((ids[k], float(s[k])) for k in range(len(ids)) if ids[k] != q["query"]), key=lambda x: (-x[1], x[0]))
# edges the question's own answer is made of (dropped in the held-out graph); by edge type, not by id shape
DROP = {"OB": {"OBSERVATION_OF", "SAME_IN", "DISPUTED"}, "HS": {"SUPPORTS"}, "HV": {"SUPERSEDES"},
        "DP": {"PART_OF", "MEMBER_OF", "DREAMT_FROM"}, "DR": {"DREAMT_FROM"}, "CO": {"ANSWERS"},
        "UN_near": {"KEPT_FROM"}, "UN_far": {"KEPT_FROM"}, "DUP": set(), "CTL": set()}
class Graph:
    def __init__(self, drop):
        pair = {}
        for s, d, t, b in c.edges:
            if t in drop: continue
            k = (min(s, d), max(s, d)); pair[k] = min(pair.get(k, 9), 2.0 if t == "MEMBER_OF" else 1.0)
        nodes = sorted({x for k in pair for x in k}); self.ix = {n: i for i, n in enumerate(nodes)}; self.nodes = nodes
        r = [self.ix[k[0]] for k in pair] + [self.ix[k[1]] for k in pair]; cc = [self.ix[k[1]] for k in pair] + [self.ix[k[0]] for k in pair]
        n = len(nodes); w = list(pair.values()) * 2
        A = sp.csr_matrix((np.ones(len(r)), (r, cc)), shape=(n, n)); deg = np.asarray(A.sum(1)).ravel()
        self.PT = (sp.diags(np.where(deg > 0, 1 / np.maximum(deg, 1), 0)) @ A).T.tocsr(); self.C = sp.csr_matrix((w, (r, cc)), shape=(n, n))
GR = {}
def graph(fam, hold):
    k = (tuple(sorted(DROP[fam])) if hold else ())
    if k not in GR: GR[k] = Graph(set(k))
    return GR[k]
def make_time(tsmap):
    tsl = sorted((tsmap[i], i) for i in c.ids); tv = np.array([x[0] for x in tsl])
    def route_time(q):
        t0 = tsmap[q["query"]]; lo, hi = np.searchsorted(tv, t0 - RADIUS), np.searchsorted(tv, t0 + RADIUS, side="right")
        out = [(i, 1 - abs(t - t0) / RADIUS) for t, i in tsl[lo:hi] if i != q["query"] and c.typ[i] == q["cand"]]
        return sorted(out, key=lambda x: (-x[1], x[0]))[:POOL]
    return route_time
rs = random.Random(5194); shuf = [c.ts[i] for i in c.ids]; rs.shuffle(shuf)
TIME = {"normal": make_time(dict(c.ts)), "scrambled": make_time(dict(zip(c.ids, shuf))), "equalised": make_time({i: 0.0 for i in c.ids})}
def route_graph(q, hold):
    g = graph(q["family"], hold); s = g.ix.get(q["query"])
    if s is None: return [], []
    v0 = np.zeros(len(g.nodes)); v0[s] = 1; v = v0.copy()
    for _ in range(3): v = 0.7 * (g.PT @ v) + 0.3 * v0
    v[s] = 0; dif = [(g.nodes[k], float(v[k])) for k in np.nonzero(v)[0] if c.typ.get(g.nodes[k]) == q["cand"]]
    dist = dijkstra(g.C, directed=False, indices=s, limit=6.0)
    br = [(g.nodes[k], 1 / (1 + dist[k])) for k in np.nonzero(np.isfinite(dist))[0] if k != s and c.typ.get(g.nodes[k]) == q["cand"]]
    f = lambda L: sorted(L, key=lambda x: (-x[1], x[0]))[:POOL]
    return f(dif), f(br)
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
    ids = [i for i, _ in L]; h3 = len(set(ids[:3]) & truth); h5 = len(set(ids[:5]) & truth)
    return {"P3": h3 / 3, "R5": (h5 / len(truth)) if truth else None, "hit5": int(h5 > 0)}
res = []
for q in Q:
    truth = set(q["truth"]); A = run_A(q); B = run_B(q); L = {"A": A, "B": B}
    for hold in (True, False):
        dif, br = route_graph(q, hold); h = "hold" if hold else "full"
        L["Gd_" + h] = dif; L["Gb_" + h] = br
        for tv in ("normal", "scrambled", "equalised"):
            T = TIME[tv](q); Dd = fuse_minmax([T, dif, br]); L["T_" + tv] = T
            L["D_%s_%s" % (h, tv)] = Dd; L["E_%s_%s" % (h, tv)] = rrf([A, B, Dd])
    row = {"qid": q["qid"], "family": q["family"], "n_truth": len(truth), "m": {k: metr(v, truth) for k, v in L.items()},
           "fires": {"A": len(A) > 0, "B": B[0][1] >= 0.6, "B_top1": B[0][1], "G_hold": bool(L["Gd_hold"] or L["Gb_hold"]),
                     "G_full": bool(L["Gd_full"] or L["Gb_full"]), "T_normal": bool(L["T_normal"])}}
    res.append(row)
json.dump({"embedding": EMB, "rows": res}, open(D + "/results.json", "w"), indent=1)
# ---- tables
rnd = random.Random(5194)
def ci(v):
    if len(v) < 2: return None, None
    bs = sorted(sum(rnd.choice(v) for _ in v) / len(v) for _ in range(2000)); return bs[50], bs[1949]
def cell(rows, m, met, withci=True):
    v = [r["m"][m][met] for r in rows if r["m"][m][met] is not None]; mu = sum(v) / len(v)
    if not withci: return "%.2f" % mu
    lo, hi = ci(v); return "%.2f [%.2f,%.2f]" % (mu, lo, hi)
FAMS = ["OB", "HS", "HV", "DP", "DR", "CO", "DUP", "UN_near", "UN_far"]
out = ["embedding: %s; n questions %d" % (EMB, len(res))]
def table(title, cols, met, ci_on=True):
    out.append("\n### %s (%s)\n| family (n) | %s |\n|---|%s" % (title, met, " | ".join(n for n, _ in cols), "---|" * len(cols)))
    for f in FAMS:
        rows = [r for r in res if r["family"] == f]
        out.append("| %s (%d) | %s |" % (f, len(rows), " | ".join(cell(rows, m, met, ci_on) for _, m in cols)))
base = [("A word", "A"), ("B emb", "B")]
table("held-out graph, normal time", base + [("T time", "T_normal"), ("G diffusion", "Gd_hold"), ("G bridge", "Gb_hold"), ("D", "D_hold_normal"), ("E", "E_hold_normal")], "R5")
table("held-out graph, normal time", base + [("T time", "T_normal"), ("G diffusion", "Gd_hold"), ("G bridge", "Gb_hold"), ("D", "D_hold_normal"), ("E", "E_hold_normal")], "P3", False)
table("held-out graph, SCRAMBLED time", [("T", "T_scrambled"), ("D", "D_hold_scrambled"), ("E", "E_hold_scrambled")], "R5")
table("held-out graph, SCRAMBLED time", [("T", "T_scrambled"), ("D", "D_hold_scrambled"), ("E", "E_hold_scrambled")], "P3", False)
table("held-out graph, EQUALISED time", [("T", "T_equalised"), ("D", "D_hold_equalised"), ("E", "E_hold_equalised")], "R5", False)
table("FULL graph (answer edges present; circular), scrambled time", [("G diffusion", "Gd_full"), ("G bridge", "Gb_full"), ("D", "D_full_scrambled"), ("E", "E_full_scrambled")], "R5")
table("FULL graph, scrambled time", [("G diffusion", "Gd_full"), ("G bridge", "Gb_full"), ("D", "D_full_scrambled"), ("E", "E_full_scrambled")], "P3", False)
ct = [r for r in res if r["family"] == "CTL"]
out.append("\n### controls (n=%d, nothing linked): fires" % len(ct))
for k in ("A", "B", "G_hold", "G_full", "T_normal"): out.append("- %s %d/%d" % (k, sum(r["fires"][k] for r in ct), len(ct)))
out.append("- B top-1 cosine mean %.2f min %.2f" % (sum(r["fires"]["B_top1"] for r in ct) / len(ct), min(r["fires"]["B_top1"] for r in ct)))
open(D + "/tables.md", "w", encoding="utf-8").write("\n".join(out)); print("\n".join(out))
