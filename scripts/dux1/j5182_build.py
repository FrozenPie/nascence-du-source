"""J-5182: draft the founder labelling sheet (no answer keys, no evaluation). Read-only on the DuX1 lab volumes.
Methods A (BM25), B (embedding), D_hold (time + diffusion + bridge, family answer edges removed) are used ONLY to pool candidates.
Output: docs/lab/J-5178_followup/{labelling_sheet.md,hidden_provenance.json,build_stats.json}."""
import collections, hashlib, json, math, os, random, re, sys, warnings
os.environ.setdefault("HF_HUB_OFFLINE", "1")
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
from j5178_common import Corpus, toks, STOP
warnings.filterwarnings("ignore")

SEED = "J-5182"; VOL = "docs/lab/dux1_phase0/volumes"; OUTD = "docs/lab/J-5178_followup"
POOL_TARGET = 10; POOL_MIN = 8; CHAR_BUDGET = 9000; MAXQ_CHARS = 3000
c = Corpus(VOL); E = c.edges
rk = lambda x: hashlib.sha256((SEED + x).encode()).hexdigest()
frozen = json.load(open("docs/lab/J-5178_data/questions_frozen.json", encoding="utf-8"))["questions"]

# ---------- families ----------
fams = []
def fam(f, rid, ctype, rule): fams.append(dict(family=f, query_id=rid, cand_type=ctype, rule=rule))
cap = {"H": 9, "DR": 12, "DP": 8, "OB": 8}
cnt = collections.Counter()
for q in frozen:
    f = q["family"]
    if f in cap and cnt[f] < cap[f]:
        cnt[f] += 1; fam(f, q["query_id"], q["cand_type"], "J-5178 frozen question %s: %s" % (q["qid"], q["truth_rule"]))
obj_obs = collections.defaultdict(list)
for s, d, t, b in E:
    if t == "OBSERVATION_OF" and s in c.text: obj_obs[d].append(s)
hyps = sorted(h for h in c.typ if c.typ[h] == "hyp")
hyp_obj = {s: d for s, d, t, b in E if t == "HYPOTHESIS_ABOUT"}
ho = sorted((h for h in hyps if h in hyp_obj and len(obj_obs.get(hyp_obj[h], [])) >= 3), key=rk)[:6]
for h in ho:
    fam("HO", h, "obs", "NEW. Hypothesis with a HYPOTHESIS_ABOUT edge to an object that has >=3 stored OBSERVATION_OF observations; query = the hypothesis; asks for observations of that object. 6 of the qualifying hypotheses chosen by sha256 rank, seed J-5182.")
corr = sorted({s for s, d, t, b in E if t in ("CORRESPONDENCE_WITH", "WROTE_TO") and d == "person:travis" and s in c.text}, key=rk)
for x in corr[:10]:
    fam("CT", x, "frag", "NEW. Fragment with a CORRESPONDENCE_WITH or WROTE_TO edge to person:travis (a message between Du and Travis); asks for other fragments in the same exchange with that person. 10 of the %d such fragments chosen by sha256 rank, seed J-5182." % len(corr))
def kind(o): return re.sub(r"(_[0-9a-f]{6}|_\d+)$", "", o)
kinds = collections.defaultdict(list)
for o in obj_obs: kinds[kind(o)].append(o)
okq = sorted((rk(k), k, objs) for k, objs in kinds.items() if len(objs) >= 3)
for _, k, objs in okq[:10]:
    o = sorted(objs, key=rk)[0]; q = sorted(obj_obs[o], key=rk)[0]
    fam("OK", q, "obs", "NEW. Observation of an object whose id kind prefix '%s' (object id minus trailing hex/number) is shared by >=3 distinct objects with stored observations; asks for observations of OTHER objects of the same kind. One query per kind, 10 kinds chosen by sha256 rank of the kind, seed J-5182." % k)
sup = sorted({s for s, d, t, b in E if t == "SUPERSEDES" and s.startswith("hyp:")} | {d for s, d, t, b in E if t == "SUPERSEDES" and d.startswith("hyp:")})
for h in sorted((x for x in sup if x in c.text), key=rk)[:5]:
    fam("SU", h, "hyp", "NEW. Hypothesis that is either end of a SUPERSEDES edge (Du revised or replaced a hypothesis); asks which other hypotheses revise, replace or continue it. Pool is the other 8 hypotheses (all of them; there are only 9).")
touched = set()
for s, d, t, b in E: touched.update((s, d))
free = sorted((x for x in c.ids if c.typ[x] == "frag" and x not in touched), key=rk)
fq = {q["query_id"] for q in frozen}
for x in [x for x in free if x not in fq][:10]:
    fam("CTL", x, "frag", "CONTROL. Fragment with no stored edge of any kind, so no stored link answers it; chosen by sha256 rank, seed J-5182.")
fams = [f for f in fams if len(c.text[f["query_id"]]) <= MAXQ_CHARS]
print("families", dict(collections.Counter(f["family"] for f in fams))); sys.stdout.flush()

# ---------- methods (copied from j5178_run, used for pooling only) ----------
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
        self.df = collections.Counter()
        for t in self.tf: self.df.update(t.keys())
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
def run_A(q): return bm[q["cand_type"]].search(c.text[q["query_id"]], q["query_id"])
def run_B(q):
    s = M[q["cand_type"]] @ vec[q["query_id"]]; ids = cand_ids[q["cand_type"]]
    return sorted(((ids[k], float(s[k])) for k in range(len(ids)) if ids[k] != q["query_id"]), key=lambda x: (-x[1], x[0]))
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
    t0 = c.ts.get(q["query_id"])
    if t0 is None: return []
    lo, hi = np.searchsorted(tv, t0 - 3600.0), np.searchsorted(tv, t0 + 3600.0, side="right")
    out = [(i, 1 - abs(t - t0) / 3600.0) for t, i in tsl[lo:hi] if i != q["query_id"] and c.typ[i] == q["cand_type"]]
    return sorted(out, key=lambda x: (-x[1], x[0]))[:200]
def route_graph(q):
    f = q["family"]
    if f not in GR: GR[f] = Graph(FAM_DROP[f])
    g = GR[f]; s = g.ix.get(q["query_id"])
    if s is None: return [], []
    v0 = np.zeros(len(g.nodes)); v0[s] = 1; v = v0.copy()
    for _ in range(3): v = 0.7 * (g.PT @ v) + 0.3 * v0
    v[s] = 0; dif = [(g.nodes[k], float(v[k])) for k in np.nonzero(v)[0] if c.typ.get(g.nodes[k]) == q["cand_type"]]
    dist = dijkstra(g.C, directed=False, indices=s, limit=6.0)
    br = [(g.nodes[k], 1 / (1 + dist[k])) for k in np.nonzero(np.isfinite(dist))[0] if k != s and c.typ.get(g.nodes[k]) == q["cand_type"]]
    srt = lambda L: sorted(L, key=lambda x: (-x[1], x[0]))[:200]
    return srt(dif), srt(br)
def fuse(parts):
    sc = collections.defaultdict(float)
    for p in parts:
        if not p: continue
        hi, lo = max(s for _, s in p), min(s for _, s in p)
        for i, s in p: sc[i] += (s - lo) / (hi - lo) if hi > lo else 1.0
    return sorted(sc.items(), key=lambda x: (-x[1], x[0]))
def run_D(q):
    dif, br = route_graph(q); return fuse([route_time(q), dif, br])

# ---------- pooling ----------
NA, NB, ND = 3, 2, 2
items = []
for f in fams:
    qid = f["query_id"]; ct = f["cand_type"]; chosen = collections.OrderedDict()
    def take(name, L, n):
        got = 0
        for r, (i, _) in enumerate(L):
            if i == qid: continue
            if i in chosen: chosen[i][name] = r + 1; continue
            if got >= n: break
            chosen[i] = {name: r + 1}; got += 1
    if f["family"] == "SU":
        for i in cand_ids["hyp"]:
            if i != qid: chosen[i] = {"all_hyps": 1}
    else:
        take("A", run_A(f), NA); take("B", run_B(f), NB); take("D_hold", run_D(f), ND)
    rest = [i for i in cand_ids[ct] if i != qid and i not in chosen]
    random.Random(SEED + qid).shuffle(rest)
    k = 0
    while len(chosen) < POOL_TARGET and f["family"] != "SU" and k < len(rest):
        chosen[rest[k]] = {"filler": 1}; k += 1
    ids = list(chosen)
    def tot(): return sum(len(c.text[i]) for i in ids) + len(c.text[qid])
    while tot() > CHAR_BUDGET and len(ids) > POOL_MIN:
        fill = [i for i in ids if "filler" in chosen[i]]
        ids.remove(fill[-1] if fill else ids[-1])
    if len(ids) < POOL_MIN or any(not c.text[i].strip() for i in ids): continue
    random.Random(SEED + "shuf" + qid).shuffle(ids)
    f["pool"] = ids; f["prov"] = {i: chosen[i] for i in ids}
    items.append(f)
print("after pooling", dict(collections.Counter(f["family"] for f in items)), len(items))

# ---------- order, text ----------
items.sort(key=lambda f: rk("ord" + f["query_id"] + f["family"]))
QTXT = {
 "H": "The query is a hypothesis Du wrote. Which of these records are observations Du could reasonably have used as evidence for it?",
 "HO": "The query is a hypothesis Du wrote about some thing in his world. Which of these records are observations of that same thing?",
 "DR": "The query is a memory that went into one of Du's dreams. Which of these records belong to the same dream (same episode, scene or thread)?",
 "DP": "The query is a memory that is part of a dream scene. Which of these records belong to the same dream scene?",
 "OB": "The query is an observation of one particular object. Which of these records are observations of that same object?",
 "OK": "The query is an observation of one particular object. Which of these records are observations of a different object of the same kind (for example another shell, or another plant)?",
 "CT": "The query is a message or note tied to a conversation between Du and Travis. Which of these records belong to that same exchange with the same person?",
 "SU": "The query is one of Du's hypotheses. Which of these other hypotheses revise, replace or continue it (same line of thought)?",
 "CTL": "Which of these records belong with the query record (same episode, same subject, or same thing)? If none do, mark all no.",
}
for n, f in enumerate(items, 1): f["q"] = "Q%03d" % n
N = len(items); chunks = [items[i:i + 10] for i in range(0, N, 10)]
L = ["# Labelling sheet, J-5182 (draft for the founder)", "",
     "Mark every candidate **yes / no / unsure** in chat, for example: `Q001 c1 yes, c2 no, c3 unsure ...`. Answer only from the record text. Questions are in mixed order. Record text is shown whole. Some questions may have no valid candidate: that is allowed (mark all no). Instructions and time estimate: README.md.", "",
     "%d questions in %d chunks of up to 10." % (N, len(chunks)), ""]
for ci, ch in enumerate(chunks, 1):
    L += ["", "<!-- ===== CHUNK %d of %d: %s to %s ===== -->" % (ci, len(chunks), ch[0]["q"], ch[-1]["q"]), "", "# CHUNK %d of %d (%s to %s)" % (ci, len(chunks), ch[0]["q"], ch[-1]["q"]), ""]
    for f in ch:
        L += ["## %s" % f["q"], "", "**Question:** " + QTXT[f["family"]], "", "**Query record id:** `%s`" % f["query_id"], "", "**Query record (full text):**", "", "> " + c.text[f["query_id"]].replace("\n", "\n> "), "", "**Candidates:**", ""]
        for k, i in enumerate(f["pool"], 1):
            L += ["- **c%d** (yes / no / unsure):" % k, "", "  > " + c.text[i].replace("\n", "\n  > "), ""]
        L += ["---", ""]
open(os.path.join(OUTD, "labelling_sheet.md"), "w", encoding="utf-8").write("\n".join(L))
prov = {"seed": SEED, "pool_rule": "up to %d from A (BM25), %d from B (embedding), %d from D_hold (time+diffusion+bridge, family answer edges removed), then random fillers of the same record type up to %d; de-duplicated; shuffled with Random(seed+'shuf'+query_id). SU: all other 8 hypotheses. If total text > %d chars, fillers then last picks are dropped down to %d candidates (never shortened). Question order: sha256 rank of seed+'ord'+query+family." % (NA, NB, ND, POOL_TARGET, CHAR_BUDGET, POOL_MIN),
        "questions": [{"q": f["q"], "family": f["family"], "is_control": f["family"] == "CTL", "query_id": f["query_id"], "rule": f["rule"],
                       "candidates": [{"c": "c%d" % k, "id": i, "found_by": f["prov"][i]} for k, i in enumerate(f["pool"], 1)]} for f in items]}
json.dump(prov, open(os.path.join(OUTD, "hidden_provenance.json"), "w"), indent=1)
chars = [sum(len(c.text[i]) for i in f["pool"]) + len(c.text[f["query_id"]]) for f in items]
st = {"n": N, "by_family": dict(collections.Counter(f["family"] for f in items)), "pool_sizes": dict(collections.Counter(len(f["pool"]) for f in items)),
      "total_words": sum(len(c.text[i].split()) for f in items for i in f["pool"] + [f["query_id"]]), "total_candidates": sum(len(f["pool"]) for f in items), "chars_max": max(chars), "chars_mean": sum(chars) // N}
json.dump(st, open(os.path.join(OUTD, "build_stats.json"), "w"), indent=1); print(st)
