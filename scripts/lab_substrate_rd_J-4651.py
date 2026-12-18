"""Substrate lab J-4651 (musings R2.3 reaction-diffusion, R2.4 phase separation) of docs/staged/living_substrate.md.

Question: on a synthetic weighted graph with hidden communities, do territories that EMERGE from reaction-diffusion
(RD) or competitive-diffusion phase separation (PS) recover the hidden communities better than standard baselines
(label propagation LP, spectral clustering SC), and do they stay at chance on a shuffled-edge null (the
"attractive but meaningless clusters" guard)?  Metric: adjusted Rand index (ARI) vs hidden labels.
Synthetic only: numpy/scipy/sklearn.  No Du store, no core import, no model call.

Pre-registered BEFORE the first run (a change after a run is a new experiment; no tuning on the confirmatory seeds):
  Graph: N=300, K=6 equal blocks of 50, weighted SBM, p_in / p_out set in GRAPH below, edge weights lognormal(0,0.5),
         within-block weights x1.0.  Seeds: smoke 1000..1004 (difficulty may be set here ONLY to satisfy the
         guards below, never to favour an arm); confirmatory seeds 0..199.
  Arms:
    RD  Turing-type activator/inhibitor on the symmetric-normalised Laplacian,
        du = u - u^3 - v - Du*L u ; dv = eps*(u - v) - Dv*L v ; Du=0.1, Dv=5, eps=0.25, dt=0.05, 1500 steps,
        M=16 random initial fields; node signature = final u over the 16 fields; k-means (K known) -> labels.
    PS  K-component competitive diffusion (soft phase separation): phi (N x K) random start near 1/K;
        each step phi <- phi - dt*D*L phi, then sharpen phi <- phi^1.3 renormalised; D=1.0, dt=0.2, 400 steps;
        territory = argmax.  (A replicator-diffusion model, NOT a full Cahn-Hilliard; stated plainly.)
    LP  asynchronous weighted label propagation (networkx asyn_lpa_communities), K not given.
    SC  spectral clustering on the weight matrix (sklearn, precomputed affinity), K given.
  Null: degree- and weight-preserving rewire (double edge swaps, 10*E attempts) of the same graph, hidden labels
        unchanged.  Every arm re-run on it.
  Pass criteria (all fixed here):
    BEAT  : mean ARI(arm) - max(mean ARI(LP), mean ARI(SC)) >= 0.02 on the real graph AND one-sided paired
            Wilcoxon p < 0.01 over the 200 replicates (per arm; RD and PS judged separately).
    NULL  : mean ARI(arm) on the shuffled null < 0.05 for every arm (incl. baselines, harness sanity).
    RECOVER: mean ARI(arm real) - mean ARI(arm null) >= 0.20  (the arm finds structure at all).
    Non-ceiling guard: best-baseline mean ARI on the real graph < 0.95; VOID if > ceiling.
    Floor guard: best-baseline mean ARI > 0.20, else the task is impossible and the run is VOID.
  Verdict per arm: BEAT+NULL+RECOVER -> YES ; RECOVER+NULL but not BEAT -> "competitive, not better" if within 0.05 of
  best baseline else "worse" ; NULL failed -> "meaningless clusters".  No tuning sweep.
"""
import json
import sys
import time

import numpy as np
import networkx as nx
from scipy.stats import wilcoxon
from sklearn.cluster import KMeans, SpectralClustering
from sklearn.metrics import adjusted_rand_score as ari

N, K = 300, 6
GRAPH = dict(p_in=0.20, p_out=0.05, wsig=0.5)  # set on smoke seeds 1000..1003 only (SC ~0.70; 0.30/0.03 hit ceiling)


def make_graph(seed):
    rng = np.random.default_rng(seed)
    lab = np.repeat(np.arange(K), N // K)
    same = lab[:, None] == lab[None, :]
    P = np.where(same, GRAPH["p_in"], GRAPH["p_out"])
    A = np.triu(rng.random((N, N)) < P, 1)
    W = np.where(A, rng.lognormal(0, GRAPH["wsig"], (N, N)), 0.0)
    W = W + W.T
    return W, lab


def rewire(W, seed):
    """degree- and weight-preserving double edge swaps: destroys community structure, keeps degree sequence."""
    rng = np.random.default_rng(seed + 777)
    iu, ju = np.nonzero(np.triu(W, 1))
    E = [(int(a), int(b)) for a, b in zip(iu, ju)]
    wts = [W[a, b] for a, b in E]
    present = set(E) | {(b, a) for a, b in E}
    m = len(E)
    for _ in range(10 * m):
        i, j = rng.integers(0, m, 2)
        if i == j:
            continue
        (a, b), (c, d) = E[i], E[j]
        if rng.random() < 0.5:
            c, d = d, c
        if len({a, b, c, d}) < 4 or (a, d) in present or (c, b) in present:
            continue
        present -= {(a, b), (b, a), (c, d), (d, c)}
        present |= {(a, d), (d, a), (c, b), (b, c)}
        E[i], E[j] = (a, d), (c, b)
    R = np.zeros_like(W)
    for (a, b), w in zip(E, wts):
        R[a, b] = R[b, a] = w
    return R


def sym_lap(W):
    d = W.sum(1)
    d[d == 0] = 1.0
    s = 1.0 / np.sqrt(d)
    return np.eye(len(W)) - s[:, None] * W * s[None, :]


def arm_rd(W, rng, M=16, steps=1500, Du=0.1, Dv=5.0, eps=0.25, dt=0.05):
    L = sym_lap(W)
    u = rng.normal(0, 0.1, (len(W), M))
    v = rng.normal(0, 0.1, (len(W), M))
    for _ in range(steps):
        du = u - u ** 3 - v - Du * (L @ u)
        dv = eps * (u - v) - Dv * (L @ v)
        u, v = u + dt * du, v + dt * dv
    u = np.nan_to_num(u)
    return KMeans(K, n_init=5, random_state=int(rng.integers(1 << 30))).fit_predict(u)


def arm_ps(W, rng, steps=400, D=1.0, dt=0.2, gamma=1.3):
    L = sym_lap(W)
    phi = 1.0 / K + rng.normal(0, 0.02, (len(W), K))
    phi = np.clip(phi, 1e-6, None)
    phi /= phi.sum(1, keepdims=True)
    for _ in range(steps):
        phi = np.clip(phi - dt * D * (L @ phi), 1e-9, None)
        phi = phi ** gamma
        phi /= phi.sum(1, keepdims=True)
    return phi.argmax(1)


def arm_lp(W, rng):
    G = nx.from_numpy_array(W)
    comms = nx.community.asyn_lpa_communities(G, weight="weight", seed=int(rng.integers(1 << 30)))
    out = np.zeros(len(W), int)
    for i, c in enumerate(comms):
        out[list(c)] = i
    return out


def arm_sc(W, rng):
    W2 = W + 1e-6
    np.fill_diagonal(W2, 0)
    return SpectralClustering(K, affinity="precomputed", random_state=int(rng.integers(1 << 30)),
                              assign_labels="kmeans").fit_predict(W2)


ARMS = {"RD": arm_rd, "PS": arm_ps, "LP": arm_lp, "SC": arm_sc}


def replicate(seed):
    W, lab = make_graph(seed)
    Wn = rewire(W, seed)
    rng = np.random.default_rng(seed + 31)
    row = {}
    for name, f in ARMS.items():
        row[name] = ari(lab, f(W, rng))
        row[name + "_null"] = ari(lab, f(Wn, rng))
    return row


def pw(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return 1.0 if np.allclose(a, b) else float(wilcoxon(a, b, alternative="greater").pvalue)


def run(seeds, out):
    t0 = time.time()
    rows = []
    for i, sd in enumerate(seeds):
        rows.append(replicate(sd))
        if i % 20 == 0:
            print("rep", i, round(time.time() - t0), "s", flush=True)
    col = {k: np.array([r[k] for r in rows]) for k in rows[0]}
    mean = {k: float(v.mean()) for k, v in col.items()}
    best_base = max(mean["LP"], mean["SC"])
    best_name = "LP" if mean["LP"] >= mean["SC"] else "SC"
    base_per_rep = np.maximum(col["LP"], col["SC"])
    res = {"n_reps": len(rows), "graph": GRAPH, "mean_ari": mean, "best_baseline": best_name,
           "best_baseline_mean": best_base}
    res["guard_nonceiling"] = bool(best_base < 0.95)
    res["guard_floor"] = bool(best_base > 0.20)
    res["null_pass_all"] = bool(all(mean[a + "_null"] < 0.05 for a in ARMS))
    arms = {}
    for a in ("RD", "PS"):
        beat = (mean[a] - best_base) >= 0.02 and pw(col[a], base_per_rep) < 0.01
        rec = (mean[a] - mean[a + "_null"]) >= 0.20
        nul = mean[a + "_null"] < 0.05
        if not (res["guard_nonceiling"] and res["guard_floor"]):
            v = "VOID (guard)"
        elif beat and nul and rec:
            v = "YES"
        elif not nul:
            v = "meaningless clusters (null failed)"
        elif rec and mean[a] >= best_base - 0.05:
            v = "competitive, not better"
        elif rec:
            v = "worse than baselines"
        else:
            v = "does not recover structure"
        arms[a] = {"BEAT": bool(beat), "RECOVER": bool(rec), "NULL": bool(nul),
                   "diff_vs_best_baseline": mean[a] - best_base, "p_gt_best_baseline": pw(col[a], base_per_rep),
                   "verdict": v}
    res["arms"] = arms
    res["seconds"] = round(time.time() - t0, 1)
    json.dump(res, open(out, "w", encoding="utf-8"), indent=2)
    print(json.dumps({k: res[k] for k in res if k != "graph"}, indent=1))
    print("wrote", out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--out", default="docs/lab/substrate_rd_J-4651_results.json")
    a = ap.parse_args()
    if a.smoke:
        run(range(1000, 1005), "docs/lab/substrate_rd_J-4651_smoke.json")
    else:
        run(range(a.reps), a.out)
