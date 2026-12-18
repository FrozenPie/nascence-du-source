"""Offline lab part 2 (READ-ONLY): hyperbolicity of the memory embedding space; lane2 surprisal prior.

D  Gromov delta-hyperbolicity of fragment embeddings (is the space tree-like enough for a Poincare ball to help?)
   plus: does abstraction_level show up radially (distance from centroid) in plain cosine space?
E  lane2: how well does a past-only nearest-neighbour 'held rate' predict whether an expectation will hold?
   (Gemini: expectations that always hold carry zero information, no regex table needed.)
"""
import json, os, sqlite3, sys, time
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RNG = np.random.default_rng(11)
OUT = []


def say(s=""):
    print(s, flush=True); OUT.append(str(s))


def gromov_delta(D, n_quad=20000):
    """4-point delta: half the gap between the two largest of the three pair-sums, sampled."""
    n = len(D)
    best = []
    for _ in range(n_quad):
        a, b, c, d = RNG.choice(n, 4, replace=False)
        s = sorted([D[a, b] + D[c, d], D[a, c] + D[b, d], D[a, d] + D[b, c]])
        best.append((s[2] - s[1]) / 2)
    best = np.array(best)
    return best.max(), best.mean()


def part_d(N=1500):
    say("== D. Hyperbolicity of memory embeddings ==")
    c = sqlite3.connect("file:" + os.path.join(ROOT, "data", "memory", "nascence.db").replace("\\", "/") + "?mode=ro", uri=True)
    rows = c.execute("select abstraction_level, embedding from memory_fragments where embedding is not null "
                     "order by random() limit ?", (N * 6,)).fetchall()
    X, L = [], []
    for lvl, blob in rows:
        try:
            v = np.frombuffer(blob, dtype=np.float32)
        except Exception:
            continue
        if v.size in (384, 768, 1024):
            X.append(v); L.append(lvl)
    X = np.array(X); L = np.array([(-1 if l is None else l) for l in L])
    X /= np.linalg.norm(X, axis=1, keepdims=True)
    say(f"fragments sampled {len(X)}, dim {X.shape[1]}; abstraction_level counts {dict(zip(*np.unique(L, return_counts=True)))}")
    sub = RNG.choice(len(X), min(N, len(X)), replace=False)
    Xs = X[sub]
    D = np.arccos(np.clip(Xs @ Xs.T, -1, 1))                    # angular metric (a true metric)
    dm, dmean = gromov_delta(D)
    diam = D.max()
    say(f"Gromov delta (sampled 4-point): max {dm:.3f} mean {dmean:.3f}, diameter {diam:.3f}  ->  delta/diam = {dm/diam:.3f} "
        f"(0 = tree-like; ~0.25+ = not hyperbolic-friendly)")
    # reference: same-size sample of gaussian points on the sphere of the same dimension
    G = RNG.standard_normal(Xs.shape); G /= np.linalg.norm(G, axis=1, keepdims=True)
    Dg = np.arccos(np.clip(G @ G.T, -1, 1))
    gm, _ = gromov_delta(Dg)
    say(f"reference isotropic sphere sample: delta/diam = {gm/Dg.max():.3f}")
    cen = X.mean(0); cen /= np.linalg.norm(cen)
    cos_c = X @ cen
    say("cosine to global centroid by abstraction_level (hierarchy would show as a radial gradient):")
    for l in np.unique(L):
        m = L == l
        if m.sum() >= 20:
            say(f"  level {l:>3}: n={m.sum():5d} mean {cos_c[m].mean():.3f} sd {cos_c[m].std():.3f}")
    ls = [l for l in np.unique(L) if (L == l).sum() >= 20 and l >= 0]
    if len(ls) >= 2:
        from scipy.stats import spearmanr
        mk = L >= 0
        say(f"Spearman(abstraction_level, cos-to-centroid) = {spearmanr(L[mk], cos_c[mk]).statistic:+.3f}")


def part_e():
    say("\n== E. lane2: past-only held-rate prior vs outcome ==")
    seq = []
    for l in open(os.path.join(ROOT, "data", "lane2_shadow.jsonl"), encoding="utf-8"):
        try:
            d = json.loads(l)
        except Exception:
            continue
        if d.get("kind") == "tick" and d.get("prior_verdict") in ("held", "broke") and d.get("judged_expect"):
            seq.append((d["ts"], d["judged_expect"], 1 if d["prior_verdict"] == "held" else 0))
    seq.sort()
    say(f"judged held/broke expectations: {len(seq)}; overall held rate {np.mean([s[2] for s in seq]):.3f}")
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2", device="cpu")
    E = m.encode([s[1] for s in seq], batch_size=128, normalize_embeddings=True, show_progress_bar=False)
    y = np.array([s[2] for s in seq])
    k, pred = 25, np.full(len(seq), np.nan)
    for i in range(200, len(seq)):                 # past only
        sims = E[:i] @ E[i]
        nn = np.argpartition(-sims, k)[:k]
        w = np.clip(sims[nn], 0, None) ** 4 + 1e-6
        pred[i] = (w * y[nn]).sum() / w.sum()
    ok = ~np.isnan(pred)
    from scipy.stats import rankdata
    r = rankdata(pred[ok]); pos = y[ok] == 1
    auc = (r[pos].sum() - pos.sum() * (pos.sum() + 1) / 2) / (pos.sum() * (~pos).sum())
    say(f"out-of-sample AUC of kNN held-rate for 'will hold': {auc:.3f}  (0.5 = no information)")
    for lo, hi in ((0.0, 0.3), (0.3, 0.6), (0.6, 0.8), (0.8, 0.9), (0.9, 1.01)):
        mm = ok & (pred >= lo) & (pred < hi)
        if mm.sum():
            say(f"  predicted held-rate [{lo:.1f},{hi:.1f}): n={mm.sum():5d} actual held {y[mm].mean():.2f}")
    top = ok & (pred >= 0.9)
    tick = np.array(["tick" in s[1].lower() for s in seq])
    say(f"expectations with prior >=0.9: {top.sum()}; of those mentioning 'tick': {(top & tick).sum()}; "
        f"so the regex covers {(top & tick).sum()/max(1,top.sum()):.0%} of the near-certain ones")
    ex = [seq[i][1] for i in np.where(top & ~tick)[0][:6]]
    say("sample near-certain non-tick expectations: " + " | ".join(e[:70] for e in ex))
    surpr = -np.log(np.clip(np.where(ok, np.where(y == 1, pred, 1 - pred), np.nan), 0.02, 1)[ok])
    say(f"mean surprisal of outcomes under the prior: {surpr.mean():.2f} nats (max-entropy coin 0.69)")


if __name__ == "__main__":
    say(f"# Gemini geometry lab part 2 ({time.strftime('%Y-%m-%d %H:%M')}) read-only")
    part_d()
    part_e()
    rep = os.path.join(ROOT, "docs", "reviews", "gemini_geometry_lab2_2026-11-21.md")
    with open(rep, "w", encoding="utf-8") as f:
        f.write("```\n" + "\n".join(OUT) + "\n```\n")
    say(f"report -> {rep}")
