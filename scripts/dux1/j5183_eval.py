"""J-5183: score methods A,B,D_hold,E,T,G_dif,G_bridge on the J-5182 pooled candidates with the GPT-relayed frozen labels, per family. Read-only; no core import."""
import collections, hashlib, json, math, os, random, re, sys, warnings
os.environ.setdefault("HF_HUB_OFFLINE", "1")
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
from j5178_common import Corpus, toks, STOP
warnings.filterwarnings("ignore")
D = "docs/lab/J-5178_followup"; VOL = "docs/lab/dux1_phase0/volumes"
raw = open(D + "/labels_frozen.json", "rb").read()
assert hashlib.sha256(raw).hexdigest() == open(D + "/labels_frozen.json.sha256").read().split()[0], "labels changed"
LAB = json.loads(raw)["labels"]; PROV = json.load(open(D + "/hidden_provenance.json"))["questions"]
c = Corpus(VOL); E = c.edges
from sentence_transformers import SentenceTransformer
model = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", device="cpu")
vec = dict(c.emb); need = [i for i in c.ids if i not in vec]
for i0 in range(0, len(need), 256):
    b = need[i0:i0 + 256]
    for r, v in zip(b, model.encode([c.text[r] for r in b], normalize_embeddings=True)): vec[r] = v.astype(np.float64)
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
M = {t: np.vstack([vec[i] for i in cand_ids[t]]) for t in cand_ids}
def run_A(q): return bm[q["ct"]].search(c.text[q["qid_"]], q["qid_"])
def run_B(q):
    s = M[q["ct"]] @ vec[q["qid_"]]; ids = cand_ids[q["ct"]]
    return sorted(((ids[k], float(s[k])) for k in range(len(ids)) if ids[k] != q["qid_"]), key=lambda x: (-x[1], x[0]))
DREAM = lambda s, d: any(x.startswith(("dream:", "br:part_of:dream")) for x in (s, d))
FAM_DROP = {"H": lambda s, d, t, b: t == "SUPPORTS", "DR": lambda s, d, t, b: DREAM(s, d), "DP": lambda s, d, t, b: DREAM(s, d),
            "OB": lambda s, d, t, b: t in ("OBSERVATION_OF", "SAME_IN", "DISPUTED"),
            "HO": lambda s, d, t, b: t in ("OBSERVATION_OF", "HYPOTHESIS_ABOUT", "SAME_IN", "DISPUTED"),
            "CT": lambda s, d, t, b: t in ("CORRESPONDENCE_WITH", "WROTE_TO", "RECEIVED_FROM"),
            "OK": lambda s, d, t, b: t in ("OBSERVATION_OF", "SAME_IN", "DISPUTED"),
            "SU": lambda s, d, t, b: t == "SUPERSEDES", "CTL": lambda s, d, t, b: False}
class Graph:
    def __init__(self, drop):
        pair = {}
        for s, d, t, b in E:
            if drop(s, d, t, b): continue
            k = (min(s, d), max(s, d)); pair[k] = min(pair.get(k, 9), 2.0 if t == "MEMBER_OF" else 1.0)
        self.nodes = sorted({x for k in pair for x in k}); self.ix = {n: i for i, n in enumerate(self.nodes)}
        r = [self.ix[k[0]] for k in pair] + [self.ix[k[1]] for k in pair]; cc = [self.ix[k[1]] for k in pair] + [self.ix[k[0]] for k in pair]
        n = len(self.nodes); w = list(pair.values()) * 2
        A = sp.csr_matrix((np.ones(len(r)), (r, cc)), shape=(n, n)); deg = np.asarray(A.sum(1)).ravel()
        self.PT = (sp.diags(np.where(deg > 0, 1 / np.maximum(deg, 1), 0)) @ A).T.tocsr(); self.C = sp.csr_matrix((w, (r, cc)), shape=(n, n))
GR = {}
tsl = sorted((c.ts[i], i) for i in c.ids if c.ts.get(i) is not None); tv = np.array([x[0] for x in tsl])
def route_time(q):
    t0 = c.ts.get(q["qid_"])
    if t0 is None: return []
    lo, hi = np.searchsorted(tv, t0 - 3600.0), np.searchsorted(tv, t0 + 3600.0, side="right")
    out = [(i, 1 - abs(t - t0) / 3600.0) for t, i in tsl[lo:hi] if i != q["qid_"] and c.typ[i] == q["ct"]]
    return sorted(out, key=lambda x: (-x[1], x[0]))[:200]
def route_graph(q):
    f = q["family"]
    if f not in GR: GR[f] = Graph(FAM_DROP[f])
    g = GR[f]; s = g.ix.get(q["qid_"])
    if s is None: return [], []
    v0 = np.zeros(len(g.nodes)); v0[s] = 1; v = v0.copy()
    for _ in range(3): v = 0.7 * (g.PT @ v) + 0.3 * v0
    v[s] = 0; dif = [(g.nodes[k], float(v[k])) for k in np.nonzero(v)[0] if c.typ.get(g.nodes[k]) == q["ct"]]
    dist = dijkstra(g.C, directed=False, indices=s, limit=6.0)
    br = [(g.nodes[k], 1 / (1 + dist[k])) for k in np.nonzero(np.isfinite(dist))[0] if k != s and c.typ.get(g.nodes[k]) == q["ct"]]
    srt = lambda L: sorted(L, key=lambda x: (-x[1], x[0]))[:200]
    return srt(dif), srt(br)
def fuse(parts):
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

# ---- structural relation (stored edges) ----
dream_of = collections.defaultdict(set); part_of = collections.defaultdict(set); obj_of = collections.defaultdict(set)
hyp_obj = {}; person = collections.defaultdict(set); sup = collections.defaultdict(set); supports = set(); direct = collections.defaultdict(set)
for s, d, t, b in E:
    direct[s].add(d); direct[d].add(s)
    if t == "DREAMT_FROM": dream_of[d].add(s)
    elif t == "PART_OF": part_of[s].add(d)
    elif t == "OBSERVATION_OF": obj_of[s].add(d)
    elif t == "HYPOTHESIS_ABOUT": hyp_obj[s] = d
    elif t in ("CORRESPONDENCE_WITH", "WROTE_TO", "RECEIVED_FROM"): person[s].add(d)
    elif t == "SUPERSEDES": sup[s].add(d); sup[d].add(s)
    elif t == "SUPPORTS": supports.add((s, d))
def kind(o): return re.sub(r"(_[0-9a-f]{6}|_\d+)$", "", o)
def comp(x):
    seen = {x}; st = [x]
    while st:
        for y in sup[st.pop()]:
            if y not in seen: seen.add(y); st.append(y)
    return seen
def stored(f, q, x):
    if f == "H": return (x, q) in supports
    if f == "DR": return bool(dream_of[q] & dream_of[x])
    if f == "DP": return bool(part_of[q] & part_of[x])
    if f == "OB": return bool(obj_of[q] & obj_of[x])
    if f == "HO": return hyp_obj.get(q) in obj_of[x]
    if f == "CT": return bool(person[q] & person[x])
    if f == "OK": return any(kind(a) == kind(b2) and a != b2 for a in obj_of[q] for b2 in obj_of[x])
    if f == "SU": return x in comp(q)
    return x in direct[q]

METH = ["A", "B", "D_hold", "E_hold", "T_time", "G_diffusion", "G_bridge", "A_plus_B"]
QS = []; dups = []
for pq in PROV:
    qid = pq["q"]; f = pq["family"]; q = {"family": f, "qid_": pq["query_id"], "ct": c.typ[pq["candidates"][0]["id"]]}
    A, B = run_A(q), run_B(q); T = route_time(q); dif, br = route_graph(q); Dh = fuse([T, dif, br])
    Ls = {"A": A, "B": B, "D_hold": Dh, "E_hold": rrf([A, B, Dh]), "T_time": T, "G_diffusion": dif, "G_bridge": br, "A_plus_B": fuse([A, B])}
    S = {m: dict(L) for m, L in Ls.items()}
    cands = []
    for x in pq["candidates"]:
        lab = LAB[qid].get(x["c"])
        cands.append({"c": x["c"], "id": x["id"], "label": lab, "fb": x["found_by"], "stored": bool(stored(f, q["qid_"], x["id"])), "direct": x["id"] in direct[q["qid_"]],
                      "score": {m: S[m].get(x["id"], 0.0) for m in METH}})
    txt = [c.text[x["id"]] for x in pq["candidates"]]
    cnt = collections.Counter(txt); nd = sum(1 for t in txt if cnt[t] > 1 or t == c.text[q["qid_"]])
    if nd: dups.append((qid, nd))
    chars = sum(map(len, txt)) + len(c.text[q["qid_"]])
    QS.append({"q": qid, "family": f, "control": pq["is_control"], "n": len(cands), "chars": chars, "cands": cands, "q_id": q["qid_"]})

def frac_topk(scores, rel, k):
    order = sorted(set(scores), reverse=True); left = k; hits = 0.0
    for s in order:
        idx = [i for i, v in enumerate(scores) if v == s]
        take = min(left, len(idx)); hits += sum(rel[i] for i in idx) * take / len(idx); left -= take
        if left <= 0: break
    return hits
KS = (1, 3, 5)
def qmetrics(Q, variant):
    cs = [x for x in Q["cands"] if x["label"] in (("yes", "no") if variant == "a" else ("yes", "no", "unsure"))]
    rel = [1 if x["label"] == "yes" else 0 for x in cs]; ny = sum(rel); out = {"n_lab": len(cs), "n_yes": ny}
    if not cs: return out
    for m in METH + ["random"]:
        sc = [0.0] * len(cs) if m == "random" else [x["score"][m] for x in cs]
        for k in KS:
            ke = min(k, len(cs)); h = frac_topk(sc, rel, ke)
            out["%s|P@%d" % (m, k)] = h / ke
            out["%s|R@%d" % (m, k)] = (h / ny) if ny else None
    return out
rng = random.Random(51830)
def boot(vals, B=2000):
    v = [x for x in vals if x is not None]
    if not v: return None
    ms = sorted(sum(rng.choice(v) for _ in v) / len(v) for _ in range(B))
    return [round(ms[int(.025 * B)], 3), round(ms[int(.975 * B)], 3)]
FAMS = ["H", "DR", "DP", "OB", "HO", "CT", "OK", "SU", "CTL"]
RES = {"labels_sha256": hashlib.sha256(raw).hexdigest(), "per_family": {}, "controls": {}, "structural": {}, "only_D": {}, "notes": {}}
for f in FAMS:
    Qf = [Q for Q in QS if Q["family"] == f]
    lc = collections.Counter(x["label"] for Q in Qf for x in Q["cands"])
    r = {"n_questions": len(Qf), "n_cands": sum(Q["n"] for Q in Qf), "labels": dict(lc), "unsure_rate": round(lc["unsure"] / max(1, sum(lc.values())), 3),
         "q_with_yes_a": sum(1 for Q in Qf if qmetrics(Q, "a")["n_yes"] > 0), "q_with_yes_b": sum(1 for Q in Qf if qmetrics(Q, "b")["n_yes"] > 0), "metrics": {}}
    for v in ("a", "b"):
        QM = [qmetrics(Q, v) for Q in Qf]; mm = {}
        for m in METH + ["random"]:
            for k in KS:
                for kd in "PR":
                    vv = [y for y in (x.get("%s|%s@%d" % (m, kd, k)) for x in QM) if y is not None]
                    mm["%s|%s@%d" % (m, kd, k)] = {"mean": round(sum(vv) / len(vv), 3) if vv else None, "n": len(vv), "ci95": boot(vv) if len(vv) >= 5 else None}
        r["metrics"][v] = mm
    RES["per_family"][f] = r
def top3(Q, m):
    cs = sorted([x for x in Q["cands"] if x["label"] in ("yes", "no")], key=lambda x: (-x["score"][m], x["id"]))[:3]
    return {x["id"] for x in cs if x["score"][m] > 0}
for f in FAMS:
    o = {"yes_only_D": [], "yes_A_or_B_not_D": [], "no_in_D_top3_not_A_B": [], "yes_in_D_top3": 0, "yes_total": 0}
    for Q in [Q for Q in QS if Q["family"] == f]:
        tA, tB, tD = top3(Q, "A"), top3(Q, "B"), top3(Q, "D_hold")
        for x in Q["cands"]:
            if x["label"] == "yes":
                o["yes_total"] += 1
                if x["id"] in tD: o["yes_in_D_top3"] += 1
                if x["id"] in tD and x["id"] not in tA | tB: o["yes_only_D"].append([Q["q"], x["id"]])
                if x["id"] in (tA | tB) and x["id"] not in tD: o["yes_A_or_B_not_D"].append([Q["q"], x["id"]])
            elif x["label"] == "no" and x["id"] in tD and x["id"] not in tA | tB: o["no_in_D_top3_not_A_B"].append([Q["q"], x["id"]])
    RES["only_D"][f] = {k: (len(v) if isinstance(v, list) else v) for k, v in o.items()}; RES["only_D"][f]["examples_only_D"] = o["yes_only_D"][:5]
ctl = [Q for Q in QS if Q["control"]]
cc = {"n_controls": len(ctl), "controls_with_any_yes": sum(1 for Q in ctl if any(x["label"] == "yes" for x in Q["cands"])), "yes_total": sum(1 for Q in ctl for x in Q["cands"] if x["label"] == "yes"),
      "cands_total": sum(Q["n"] for Q in ctl), "unsure_total": sum(1 for Q in ctl for x in Q["cands"] if x["label"] == "unsure"), "by_method_yes_in_top3": {}}
for m in ["A", "B", "D_hold", "E_hold"]:
    cc["by_method_yes_in_top3"][m] = sum(1 for Q in ctl for x in Q["cands"] if x["label"] == "yes" and x["id"] in top3(Q, m))
cc["per_control_q_yes_unsure"] = [[Q["q"], sum(x["label"] == "yes" for x in Q["cands"]), sum(x["label"] == "unsure" for x in Q["cands"])] for Q in ctl]
RES["controls"] = cc
for f in FAMS:
    ys = [(Q["q"], x["id"]) for Q in QS if Q["family"] == f for x in Q["cands"] if x["label"] == "yes" and not x["stored"]]
    ne = [(Q["q"], x["id"]) for Q in QS if Q["family"] == f for x in Q["cands"] if x["label"] == "no" and x["stored"]]
    sy = sum(1 for Q in QS if Q["family"] == f for x in Q["cands"] if x["label"] == "yes" and x["stored"])
    un = sum(1 for Q in QS if Q["family"] == f for x in Q["cands"] if x["label"] == "unsure" and x["stored"])
    RES["structural"][f] = {"yes_no_edge": len(ys), "edge_label_no": len(ne), "yes_and_edge": sy, "unsure_and_edge": un, "examples_yes_no_edge": ys[:5], "examples_edge_no": ne[:5]}
RES["notes"] = {"n_questions": len(QS), "pools_below_10_nonSU": sum(1 for Q in QS if Q["n"] < 10 and Q["family"] != "SU"), "pool_size_counts": dict(collections.Counter(Q["n"] for Q in QS)),
                "pools_over_9000_chars": sum(1 for Q in QS if Q["chars"] > 9000), "pools_dup_text": dups, "unlabelled": sum(1 for Q in QS for x in Q["cands"] if x["label"] is None)}
fb = collections.defaultdict(lambda: [0, 0])
for Q in QS:
    for x in Q["cands"]:
        if x["label"] in ("yes", "no"):
            key = "filler" if "filler" in x["fb"] else "+".join(sorted(x["fb"]))
            fb[key][0] += x["label"] == "yes"; fb[key][1] += 1
RES["notes"]["yes_rate_by_found_by"] = {k: v for k, v in fb.items()}
json.dump(RES, open(D + "/results_eval.json", "w"), indent=1)
print("done")
