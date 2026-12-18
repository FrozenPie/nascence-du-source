"""Offline lab: do Gemini's topology / dynamics / curvature ideas say anything the existing gauges don't?

READ-ONLY. Touches no live store: the monologue log is read as text, memory.db is opened mode=ro.
Writes only a cache + report under the scratchpad/docs/reviews.  Nothing here is imported by Du.

Parts
  A  persistent homology (H1) of windows of the thought stream  vs  the cosine rumination flag (0.82)
  B  dynamic mode decomposition of the same windows (synthetic recovery first, then real vs shuffled)
  C  Ollivier-Ricci curvature on memory_edges  vs  community structure (do negative edges bridge?)

Run: python scripts/_lab_gemini_geometry.py [--n 8000] [--cache DIR]
"""
import argparse, json, os, sys, time, sqlite3, random
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RNG = np.random.default_rng(7)
random.seed(7)
OUT = []


def say(s=""):
    print(s, flush=True)
    OUT.append(str(s))


# ---------------------------------------------------------------- data
def load_thoughts(n):
    rows = []
    with open(os.path.join(ROOT, "data", "monologue_log.jsonl"), encoding="utf-8") as f:
        for line in f:
            try:
                d = json.loads(line)
            except Exception:
                continue
            t = (d.get("thought") or "").strip()
            if t:
                rows.append((d.get("ts", 0), t, d.get("train_id")))
    return rows[-n:]


def embed(texts, cache):
    p = os.path.join(cache, "thought_emb.npz")
    if os.path.exists(p):
        z = np.load(p, allow_pickle=True)
        if list(z["texts"]) == texts:
            return z["E"]
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2", device="cpu")
    E = m.encode(texts, batch_size=128, normalize_embeddings=True, show_progress_bar=False)
    np.savez(p, texts=np.array(texts, dtype=object), E=E)
    return E


# ---------------------------------------------------------------- part A: homology
def h1_max_persistence(X):
    from ripser import ripser
    D = np.clip(1.0 - X @ X.T, 0, None)          # cosine distance
    np.fill_diagonal(D, 0)
    dg = ripser(D, distance_matrix=True, maxdim=1)["dgms"][1]
    if len(dg) == 0:
        return 0.0, 0
    pers = dg[:, 1] - dg[:, 0]
    return float(pers.max()), int((pers > 0.05).sum())


def rumination_stats(X, back=8, thr=0.82):
    """existing-gauge proxy: fraction of thoughts whose cosine to any of the previous `back` is >= thr,
    and the mean consecutive cosine."""
    hits = 0
    for i in range(1, len(X)):
        lo = max(0, i - back)
        if float((X[lo:i] @ X[i]).max()) >= thr:
            hits += 1
    cons = float(np.mean(np.sum(X[1:] * X[:-1], axis=1)))
    return hits / max(1, len(X) - 1), cons


def spearman(a, b):
    from scipy.stats import spearmanr
    r = spearmanr(a, b)
    return float(r.statistic), float(r.pvalue)


def part_a(E, texts, W=40, stride=20):
    say("\n== A. Persistent homology (H1) vs cosine rumination flag ==")
    # dedup consecutive-or-not exact repeats so a verbatim loop cannot masquerade as an orbit
    seen, keep = set(), []
    for i, t in enumerate(texts):
        k = t[:120]
        if k not in seen:
            seen.add(k)
            keep.append(i)
    Ed = E[keep]
    say(f"thoughts {len(texts)}  distinct-by-first-120-chars {len(keep)}")
    res = []
    for s in range(0, len(Ed) - W, stride):
        X = Ed[s:s + W]
        pm, nb = h1_max_persistence(X)
        rf, cons = rumination_stats(X)
        Xs = X[RNG.permutation(W)]
        pm_s, _ = h1_max_persistence(Xs)       # order-shuffled: H1 of a point cloud ignores order, so == pm (sanity)
        res.append((pm, nb, rf, cons))
    R = np.array(res)
    say(f"windows {len(R)} (W={W}, stride={stride}); H1 max-persistence: median {np.median(R[:,0]):.3f}  "
        f"p90 {np.percentile(R[:,0],90):.3f}  max {R[:,0].max():.3f};  windows with >=1 bar>0.05: {(R[:,1]>0).mean():.2%}")
    r, p = spearman(R[:, 0], R[:, 2])
    say(f"Spearman(H1 persistence, rumination-flag fraction) = {r:+.3f} (p={p:.2g})")
    r2, p2 = spearman(R[:, 0], R[:, 3])
    say(f"Spearman(H1 persistence, mean consecutive cosine) = {r2:+.3f} (p={p2:.2g})")
    q = np.percentile(R[:, 0], 75)
    hi = R[:, 0] >= q
    quiet = R[:, 2] == 0
    say(f"top-quartile H1 windows: {hi.sum()};  of those, rumination flag silent (0 hits): {(hi & quiet).sum()} "
        f"({(hi & quiet).sum()/max(1,hi.sum()):.0%}).  Flag silent overall: {quiet.mean():.0%}")
    # null: random-direction clouds with the same covariance spectrum is overkill; use gaussian null in PCA space
    nulls = []
    for _ in range(60):
        s = RNG.integers(0, len(Ed) - W)
        X = Ed[s:s + W]
        U, S, Vt = np.linalg.svd(X - X.mean(0), full_matrices=False)
        Z = RNG.standard_normal((W, W)) * S / np.sqrt(W)      # same spectrum, no structure
        Y = Z @ Vt
        Y /= np.linalg.norm(Y, axis=1, keepdims=True)
        nulls.append(h1_max_persistence(Y)[0])
    say(f"spectrum-matched gaussian null H1 max-persistence: median {np.median(nulls):.3f} p90 {np.percentile(nulls,90):.3f} "
        f"(real median {np.median(R[:,0]):.3f})")
    # train-level: trains with the highest H1
    return R


def part_a_trains(rows, E):
    say("\n-- A2. per-train H1 (trains of >=12 thoughts) --")
    by = {}
    for i, (_, _, tid) in enumerate(rows):
        if tid is not None:
            by.setdefault(tid, []).append(i)
    vals = []
    for tid, idx in by.items():
        if len(idx) >= 12:
            X = E[idx]
            pm, nb = h1_max_persistence(X)
            rf, cons = rumination_stats(X)
            vals.append((pm, rf, cons, len(idx), tid))
    if not vals:
        say("no trains with >=12 thoughts in range")
        return
    V = np.array([v[:4] for v in vals])
    say(f"{len(vals)} trains; H1 median {np.median(V[:,0]):.3f}; Spearman(H1, flag-frac) "
        f"{spearman(V[:,0],V[:,1])[0]:+.3f}; Spearman(H1, length) {spearman(V[:,0],V[:,3])[0]:+.3f}")
    top = sorted(vals, reverse=True)[:3]
    for pm, rf, cons, n, tid in top:
        say(f"  highest H1: train {tid} n={n} H1={pm:.3f} flag-frac={rf:.2f} consec-cos={cons:.2f}")


# ---------------------------------------------------------------- part B: DMD
def dmd_modes(X, r=6):
    """X: (T, d). returns eigenvalues of the rank-r DMD operator."""
    Xc = X - X.mean(0)
    U, S, Vt = np.linalg.svd(Xc.T, full_matrices=False)       # d x T
    r = min(r, len(S))
    Z = (U[:, :r].T @ Xc.T)                                    # r x T
    A = Z[:, 1:] @ np.linalg.pinv(Z[:, :-1])
    return np.linalg.eigvals(A)


def dmd_summary(lams):
    osc = [(abs(l), 2 * np.pi / abs(np.angle(l))) for l in lams if abs(np.angle(l)) > 0.15]
    best = max(osc, key=lambda t: t[0]) if osc else (0.0, 0.0)
    return best


def part_b(E):
    say("\n== B. DMD / Koopman modes ==")
    d = E.shape[1]
    # synthetic recovery: two poles alternating with known period P, plus noise
    say("synthetic recovery (planted oscillation, window 60, d=384):")
    for P in (4, 8, 16):
        for noise in (0.5, 1.5, 3.0):
            ok = []
            for _ in range(20):
                a, b = RNG.standard_normal(d), RNG.standard_normal(d)
                T = np.arange(60)
                X = (np.cos(2 * np.pi * T / P)[:, None] * a + np.sin(2 * np.pi * T / P)[:, None] * b) + noise * RNG.standard_normal((60, d))
                rad, per = dmd_summary(dmd_modes(X))
                ok.append((rad, per))
            ok = np.array(ok)
            good = np.mean(np.abs(ok[:, 1] - P) < 0.15 * P)
            say(f"  period {P:2d} noise {noise}: recovered within 15% in {good:.0%} of runs; median radius {np.median(ok[:,0]):.2f}")
    # real vs shuffled
    W = 60
    rad, per, rad_s, per_s = [], [], [], []
    for s in range(0, len(E) - W, 40):
        X = E[s:s + W]
        r_, p_ = dmd_summary(dmd_modes(X))
        rad.append(r_); per.append(p_)
        r2, p2 = dmd_summary(dmd_modes(X[RNG.permutation(W)]))
        rad_s.append(r2); per_s.append(p2)
    rad, per, rad_s, per_s = map(np.array, (rad, per, rad_s, per_s))
    say(f"real windows {len(rad)} (W={W}): strongest oscillatory-mode radius median {np.median(rad):.2f} p90 {np.percentile(rad,90):.2f}")
    say(f"order-shuffled null:                   median {np.median(rad_s):.2f} p90 {np.percentile(rad_s,90):.2f}")
    say(f"fraction with radius>=0.9: real {np.mean(rad>=0.9):.1%} vs shuffled {np.mean(rad_s>=0.9):.1%}; "
        f"radius>1.0: real {np.mean(rad>1.0):.1%} vs shuffled {np.mean(rad_s>1.0):.1%}")
    if (rad >= 0.9).any():
        pp = per[rad >= 0.9]
        say(f"periods of persistent oscillatory modes (thoughts): median {np.median(pp):.1f}, p10-p90 {np.percentile(pp,10):.1f}-{np.percentile(pp,90):.1f}")


# ---------------------------------------------------------------- part C: Ollivier-Ricci
def part_c(n_edges=1500):
    say("\n== C. Ollivier-Ricci curvature on memory_edges ==")
    import networkx as nx
    from scipy.optimize import linprog
    c = sqlite3.connect("file:" + os.path.join(ROOT, "data", "memory", "nascence.db").replace("\\", "/") + "?mode=ro", uri=True)
    rows = c.execute("select src_kind||':'||src_id, dst_kind||':'||dst_id, edge_type from memory_edges").fetchall()
    G = nx.Graph()
    et = {}
    for a, b, t in rows:
        if a != b:
            G.add_edge(a, b)
            et.setdefault((a, b), t); et.setdefault((b, a), t)
    say(f"graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} undirected edges, "
        f"max degree {max(dict(G.degree()).values())}, components {nx.number_connected_components(G)}")
    alpha = 0.5

    def mu(x):
        nb = list(G.neighbors(x))
        d = {x: alpha}
        for y in nb:
            d[y] = d.get(y, 0) + (1 - alpha) / len(nb)
        return d

    def kappa(u, v):
        mu_u, mu_v = mu(u), mu(v)
        su, sv = list(mu_u), list(mu_v)
        # distances between supports (<=3 via neighbourhood BFS bounded to 3)
        dist = np.zeros((len(su), len(sv)))
        for i, a in enumerate(su):
            lens = nx.single_source_shortest_path_length(G, a, cutoff=3)
            for j, b in enumerate(sv):
                dist[i, j] = lens.get(b, 4)
        m, n = len(su), len(sv)
        A_eq, b_eq = [], []
        for i in range(m):
            row = np.zeros(m * n); row[i * n:(i + 1) * n] = 1; A_eq.append(row); b_eq.append(mu_u[su[i]])
        for j in range(n):
            row = np.zeros(m * n); row[j::n] = 1; A_eq.append(row); b_eq.append(mu_v[sv[j]])
        r = linprog(dist.ravel(), A_eq=np.array(A_eq), b_eq=np.array(b_eq), bounds=(0, None), method="highs")
        return 1 - r.fun   # d(u,v)=1 for an edge

    edges = list(G.edges())
    random.shuffle(edges)
    # skip mega-hubs for tractability but report how many
    deg = dict(G.degree())
    todo = [e for e in edges if deg[e[0]] <= 150 and deg[e[1]] <= 150][:n_edges]
    t0 = time.time()
    ks = []
    for u, v in todo:
        ks.append((kappa(u, v), u, v))
    say(f"computed {len(ks)} edges (degree<=150 endpoints) in {time.time()-t0:.0f}s")
    K = np.array([k[0] for k in ks])
    say(f"curvature: min {K.min():+.2f} p10 {np.percentile(K,10):+.2f} median {np.median(K):+.2f} p90 {np.percentile(K,90):+.2f} max {K.max():+.2f};  "
        f"negative {np.mean(K<-0.05):.0%}, near-zero {np.mean(abs(K)<=0.05):.0%}, positive {np.mean(K>0.05):.0%}")
    # by edge type
    by = {}
    for (k, u, v) in ks:
        by.setdefault(et[(u, v)], []).append(k)
    for t, vs in sorted(by.items(), key=lambda kv: -len(kv[1])):
        if len(vs) >= 15:
            say(f"  {t:22s} n={len(vs):4d} median kappa {np.median(vs):+.2f}  neg {np.mean(np.array(vs)<-0.05):.0%}")
    # community structure: do negative edges cross communities more?
    from networkx.algorithms.community import louvain_communities
    comms = louvain_communities(G, seed=7)
    cid = {n: i for i, cs in enumerate(comms) for n in cs}
    cross = np.array([cid[u] != cid[v] for _, u, v in ks])
    neg = K < -0.05
    pos = K > 0.05
    say(f"Louvain communities: {len(comms)};  edges crossing communities: overall {cross.mean():.1%}, "
        f"among negative-kappa {cross[neg].mean() if neg.any() else float('nan'):.1%}, among positive-kappa {cross[pos].mean() if pos.any() else float('nan'):.1%}")
    # control: is curvature just degree? (hub-and-spoke edges are trivially negative)
    mind = np.array([min(deg[u], deg[v]) for _, u, v in ks])
    maxd = np.array([max(deg[u], deg[v]) for _, u, v in ks])
    say(f"Spearman(kappa, max endpoint degree) = {spearman(K, maxd)[0]:+.2f};  (kappa, min endpoint degree) = {spearman(K, mind)[0]:+.2f}")
    core_ = mind >= 2
    say(f"edges with both endpoints degree>=2: {core_.sum()};  negative among them {np.mean(K[core_]<-0.05):.0%}; "
        f"cross-community among negative {cross[core_&neg].mean() if (core_&neg).any() else float('nan'):.1%} "
        f"vs among positive {cross[core_&pos].mean() if (core_&pos).any() else float('nan'):.1%}")
    # echo: how much of positive-curvature mass is a clique of dream/transform edges?
    say("(interpretation: negative edges bridging communities more than positive ones = curvature adds real bridge information beyond degree)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=8000)
    ap.add_argument("--cache", default=os.path.join(os.environ.get("TEMP", "."), "geom_lab"))
    ap.add_argument("--parts", default="abc")
    a = ap.parse_args()
    os.makedirs(a.cache, exist_ok=True)
    say(f"# Gemini geometry lab  ({time.strftime('%Y-%m-%d %H:%M')})  read-only; n={a.n}")
    if "a" in a.parts or "b" in a.parts:
        rows = load_thoughts(a.n)
        E = embed([r[1] for r in rows], a.cache)
        texts = [r[1] for r in rows]
        if "a" in a.parts:
            part_a(E, texts)
            part_a_trains(rows, E)
        if "b" in a.parts:
            seen, keep = set(), []
            for i, t in enumerate(texts):
                if t[:120] not in seen:
                    seen.add(t[:120]); keep.append(i)
            part_b(E[keep])
    if "c" in a.parts:
        part_c()
    rep = os.path.join(ROOT, "docs", "reviews", "gemini_geometry_lab_2026-11-21.md")
    with open(rep, "w", encoding="utf-8") as f:
        f.write("```\n" + "\n".join(OUT) + "\n```\n")
    say(f"\nreport -> {rep}")
