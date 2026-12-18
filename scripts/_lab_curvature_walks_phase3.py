"""Phase 3 of docs/staged/tiny_bonsai_tricks_benchmark.md: does curvature-weighted traversal of memory_edges change what a walk reaches?

READ-ONLY (memory.db opened mode=ro, no write). Offline replay of random walks over the real edge graph.
Policies (all weight each outgoing edge, then sample):
  uniform        1
  neg_curv       exp(-B*kappa)   prefer bridges (negative Ollivier-Ricci)
  pos_curv       exp(+B*kappa)   prefer cliques (control: the opposite)
  inv_degree     1/deg(target)   DEGREE CONTROL - curvature is ~degree (rho -0.64 in lab 1), so this is the bar neg_curv must beat
  hub_pref       deg(target)
Measures per walk (L steps from a random fragment-anchored seed): distinct Louvain communities reached, share of walks leaving the
seed's community, distinct nodes, revisits, and for fragment nodes the embedding spread + mean cosine to the seed (relevance kept?).
kappa for edges touching a degree>HUBCAP node is not computed (LP too large): they get kappa = HUBK (hubs are strongly negative in lab 1).
"""
import os, sqlite3, random, time, sys
import numpy as np
import networkx as nx
from scipy.optimize import linprog

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
random.seed(3); RNG = np.random.default_rng(3)
HUBCAP, HUBK, ALPHA, B, L, NSEED = 150, -0.5, 0.5, 4.0, 8, 400
OUT = []


def say(s=""):
    print(s, flush=True); OUT.append(str(s))


db = sqlite3.connect("file:" + os.path.join(ROOT, "data", "memory", "nascence.db").replace("\\", "/") + "?mode=ro", uri=True)
rows = db.execute("select src_kind, src_id, dst_kind, dst_id from memory_edges").fetchall()
G = nx.Graph()
for sk, si, dk, di in rows:
    a, b = f"{sk}:{si}", f"{dk}:{di}"
    if a != b:
        G.add_edge(a, b)
deg = dict(G.degree())
say(f"graph {G.number_of_nodes()} nodes {G.number_of_edges()} edges")

_mu = {}
def mu(x):
    if x not in _mu:
        nb = list(G.neighbors(x)); d = {x: ALPHA}
        for y in nb:
            d[y] = d.get(y, 0) + (1 - ALPHA) / len(nb)
        _mu[x] = d
    return _mu[x]

_kc = {}
def kappa(u, v):
    k = (u, v) if u < v else (v, u)
    if k in _kc:
        return _kc[k]
    if deg[u] > HUBCAP or deg[v] > HUBCAP:
        _kc[k] = HUBK; return HUBK
    mu_u, mu_v = mu(u), mu(v)
    su, sv = list(mu_u), list(mu_v)
    dist = np.zeros((len(su), len(sv)))
    for i, a in enumerate(su):
        ln = nx.single_source_shortest_path_length(G, a, cutoff=3)
        for j, b in enumerate(sv):
            dist[i, j] = ln.get(b, 4)
    m, n = len(su), len(sv)
    Aeq, beq = [], []
    for i in range(m):
        r = np.zeros(m * n); r[i * n:(i + 1) * n] = 1; Aeq.append(r); beq.append(mu_u[su[i]])
    for j in range(n):
        r = np.zeros(m * n); r[j::n] = 1; Aeq.append(r); beq.append(mu_v[sv[j]])
    res = linprog(dist.ravel(), A_eq=np.array(Aeq), b_eq=np.array(beq), bounds=(0, None), method="highs")
    _kc[k] = float(1 - res.fun)
    return _kc[k]

from networkx.algorithms.community import louvain_communities
comms = louvain_communities(G, seed=3)
cid = {n: i for i, cs in enumerate(comms) for n in cs}
say(f"Louvain communities {len(comms)}; sizes top5 {sorted((len(c) for c in comms), reverse=True)[:5]}")

# fragment embeddings (only fragment nodes carry content)
frag_nodes = [n for n in G.nodes if n.startswith("fragment:")]
def load_emb(ids):
    out = {}
    for i in range(0, len(ids), 500):
        chunk = ids[i:i + 500]
        q = ",".join("?" * len(chunk))
        for fid, blob in db.execute(f"select fragment_id, embedding from memory_fragments where fragment_id in ({q}) and embedding is not null", chunk):
            v = np.frombuffer(blob, dtype=np.float32)
            if v.size == 384:
                out[f"fragment:{fid}"] = v / np.linalg.norm(v)
    return out

seeds = [n for n in frag_nodes if 2 <= deg[n] <= HUBCAP]
random.shuffle(seeds)
seeds = seeds[:NSEED]

def weight(policy, u, v):
    if policy == "uniform": return 1.0
    if policy == "neg_curv": return float(np.exp(-B * kappa(u, v)))
    if policy == "pos_curv": return float(np.exp(B * kappa(u, v)))
    if policy == "inv_degree": return 1.0 / deg[v]
    if policy == "hub_pref": return float(deg[v])

def walk(policy, s):
    path, cur, prev = [s], s, None
    for _ in range(L):
        nb = list(G.neighbors(cur))
        if prev is not None and len(nb) > 1:
            nb = [x for x in nb if x != prev] or nb          # no immediate backtrack
        w = np.array([weight(policy, cur, x) for x in nb]); w = w / w.sum()
        nxt = nb[RNG.choice(len(nb), p=w)]
        prev, cur = cur, nxt
        path.append(cur)
    return path

POL = ["uniform", "neg_curv", "pos_curv", "inv_degree", "hub_pref"]
paths = {}
t0 = time.time()
for p in POL:
    paths[p] = [walk(p, s) for s in seeds]
    say(f"walked {p}: {len(seeds)} x {L} in {time.time()-t0:.0f}s (kappa cache {len(_kc)})")
allfrag = sorted({n for ps in paths.values() for pa in ps for n in pa if n.startswith("fragment:")})
emb = load_emb([n.split(":", 1)[1] for n in allfrag])
say(f"fragment nodes visited {len(allfrag)}, with 384-d embedding {len(emb)}")

say("\npolicy       comms/walk  leave-seed-comm  distinct-nodes  revisit%  frag-spread  cos-to-seed  mean-deg-visited")
for p in POL:
    cm, leave, dn, rv, sp, cs, md = [], [], [], [], [], [], []
    for pa in paths[p]:
        cm.append(len({cid[n] for n in pa})); leave.append(any(cid[n] != cid[pa[0]] for n in pa[1:]))
        dn.append(len(set(pa))); rv.append(1 - len(set(pa)) / len(pa)); md.append(np.mean([deg[n] for n in pa[1:]]))
        fe = [emb[n] for n in pa if n in emb]
        if len(fe) >= 3:
            F = np.array(fe); c = F.mean(0); sp.append(float(1 - np.mean(F @ (c / np.linalg.norm(c)))))
        if pa[0] in emb:
            o = [float(emb[pa[0]] @ emb[n]) for n in pa[1:] if n in emb]
            if o: cs.append(np.mean(o))
    say(f"{p:12s} {np.mean(cm):9.2f}  {np.mean(leave):14.1%}  {np.mean(dn):13.2f}  {np.mean(rv):7.1%}  {np.mean(sp) if sp else float('nan'):10.3f}  {np.mean(cs) if cs else float('nan'):10.3f}  {np.mean(md):10.1f}")
open(os.path.join(ROOT, "docs", "reviews", "curvature_walks_phase3_2026-11-21.md"), "w", encoding="utf-8").write("```\n" + "\n".join(OUT) + "\n```\n")
