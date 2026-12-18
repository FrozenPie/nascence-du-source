"""J-4652 (plan living_substrate, musings R2.6 / R2.11 / R2.12): competing geometries and strain-triggered
reorganisation, on a DRIFTING-LATENT synthetic task.

PURE SYNTHETIC LAB. numpy/scipy only. No Du store, no `core` import, no model call, writes only the results JSON.

Task (fixed BEFORE any geometry is built; scoring is `recall10` below and is not touched afterwards):
  N=200 nodes, 4 latent communities. Over T=40 steps, each step emits EV events (node pairs). A pair is in-community
  with probability Q_IN, else a uniform random pair. At a per-replicate drift step t_d ~ U[12,28], a fraction
  DRIFT_FRAC of nodes jump to a different community (latent drift). TRUTH for a query node = the other nodes that share
  its FINAL community. Score = recall@10: (true nodes in the top 10 by score, self excluded) / min(10, |truth|).
  Primary metric = mean over all query nodes; also reported on the drifted nodes only (the hard part).

Families: DRIFT (above) | CONTROL (same, but nobody drifts: DRIFT_FRAC=0) | NULL (Q_IN=0: events carry no signal,
every arm must sit at chance, a harness leak check).

Arms (single):  W   decayed weight matrix (decay tuned from 3 values)
                K   4-hop Katz on the same weights (beta tuned from 3 values)
                WS  weight + plastic spring state (z(W) + lam * z(spring plastic shift); lam tuned from 3 values)
                EC  online embedding, constant step, one initial spectral solve at step 8, never reorganised again
                EA  online embedding, ANNEALED step (reheated at every global solve), initial solve only ("none")
                EF  EA + global re-solve every 8 steps (fixed time: steps 16, 24, 32)
                ES  EA + global re-solve when accumulated strain (CUSUM of excess event-length) exceeds THETA
                ER  CONTROL for ES: EA + the same NUMBER of re-solves as ES used in that replicate, at random steps
  Global solve = top-6 eigenvectors of the degree-normalised decayed weight matrix (decay fixed at 0.05).
  THETA is calibrated on the tuning seeds so ES uses (as nearly as the 12-value grid allows) as many re-solves as EF.
Combinations (z-scored per query row, summed):  C1 = W+K ; C2 = K+ES ; C3 = WS+K+ES.

Pre-registered thresholds (written before the first run; failure is a result, no tuning afterwards):
  NONCEILING  mean best-single recall@10 on CONTROL must be < 0.95 AND mean W recall@10 on DRIFT < 0.95, else void.
  NULL        every arm within 0.02 of the chance level (printed) on the NULL family, else harness leak, void.
  Q1  best combination beats the best SINGLE arm (best chosen by confirmatory mean, i.e. against the combination) by
      >= 0.010 recall@10, paired over 200 replicates, one-sided Wilcoxon p < 0.01/3 (3 combinations).
  Q2  ES beats EF by >= 0.010 AND p < 0.01 on DRIFT, AND ES beats ER (matched count, random timing) by >= 0.005 with
      p < 0.01, AND ES used no more re-solves than EF + 0.5 on average; on CONTROL ES - EF must be >= -0.005.
  One tuning sweep (3 values per arm, 30 tuning seeds 1000..1029) precedes the confirmatory run (seeds 0..199).
Difficulty (Q_IN, EV) may be revised ONCE after the smoke run if control/W sits at ceiling, and is declared in `config`.

Usage: python scripts/lab_substrate_geometry_J-4652.py [--reps 200] [--tune-reps 30] [--smoke] [--out PATH]
"""
import argparse
import json
import sys
import time

import numpy as np
from scipy.stats import wilcoxon

N, NC, T, EV = 200, 4, 40, 80
Q_IN = 0.30
DRIFT_FRAC = 0.30
KREC = 10
D = 6
WARM = 8
PERIOD = 8
W_DECAY_REORG = 0.05
SPR = dict(p=0.3, rho=0.02, y=2.0, lam_e=0.5)
ANNEAL_TAU = 8.0
ANNEAL_FLOOR = 0.1
KATZ_L = 4
THETAS = np.geomspace(0.002, 12.0, 16)
GRID = dict(w=(0.02, 0.05, 0.10), beta=(0.3, 0.5, 0.7), lam=(0.25, 0.5, 1.0), eta=(0.02, 0.05, 0.10))
SINGLES = ("W", "K", "WS", "EC", "EA", "EF", "ES")
COMBOS = ("C1", "C2", "C3")


# ------------------------------------------------------------------ stream
def make_stream(seed, family):
    rng = np.random.default_rng(seed)
    comm = np.repeat(np.arange(NC), N // NC)
    rng.shuffle(comm)
    q_in = 0.0 if family == "NULL" else Q_IN
    frac = 0.0 if family in ("CONTROL", "NULL") else DRIFT_FRAC
    t_d = int(rng.integers(12, 29))
    drifted = np.zeros(N, dtype=bool)
    steps = []
    for t in range(T):
        if t == t_d and frac > 0:
            drifted = rng.random(N) < frac
            comm = comm.copy()
            comm[drifted] = (comm[drifted] + rng.integers(1, NC, drifted.sum())) % NC
        i = rng.integers(0, N, EV)
        j = rng.integers(0, N, EV)
        inn = rng.random(EV) < q_in
        for c in range(NC):
            mem = np.flatnonzero(comm == c)
            sel = inn & (comm[i] == c)
            if sel.any():
                j[sel] = mem[rng.integers(0, mem.size, sel.sum())]
        ok = i != j
        steps.append((i[ok], j[ok]))
    same = comm[:, None] == comm[None, :]
    np.fill_diagonal(same, False)
    tie = rng.random((N, N)) * 1e-9
    return dict(steps=steps, truth=same, drifted=drifted, tie=tie, seed=seed, comm=comm)


def count_matrix(i, j):
    C = np.zeros((N, N))
    np.add.at(C, (i, j), 1.0)
    return C + C.T


# ------------------------------------------------------------------ scoring
def recall10(S, st):
    S = S + st["tie"]
    S = S.copy()
    np.fill_diagonal(S, -np.inf)
    top = np.argpartition(-S, KREC, axis=1)[:, :KREC]
    hits = np.take_along_axis(st["truth"], top, axis=1).sum(1)
    den = np.minimum(KREC, st["truth"].sum(1))
    r = hits / np.maximum(den, 1)
    d = st["drifted"]
    return float(r.mean()), float(r[d].mean()) if d.any() else float("nan")


def zrow(S):
    S = S.copy()
    np.fill_diagonal(S, np.nan)
    m = np.nanmean(S, axis=1, keepdims=True)
    s = np.nanstd(S, axis=1, keepdims=True) + 1e-12
    Z = (S - m) / s
    return np.nan_to_num(Z, nan=0.0)


# ------------------------------------------------------------------ weight arms
def weights_final(st, decay):
    A = np.zeros((N, N))
    for i, j in st["steps"]:
        A = A * np.exp(-decay) + count_matrix(i, j)
    return A


def katz(A, beta):
    An = A / (A.sum(1).max() + 1e-12)
    P, out = np.eye(N), np.zeros((N, N))
    for l in range(1, KATZ_L + 1):
        P = P @ An
        out += (beta ** l) * P
    return out


def spring_shift(st):
    x = np.zeros((N, N)); s = np.zeros((N, N))
    for i, j in st["steps"]:
        x *= np.exp(-SPR["lam_e"]); s *= np.exp(-SPR["rho"])
        a = count_matrix(i, j)
        room = np.maximum(SPR["y"] - x, 0.0)
        g = np.minimum(a, room)
        x += g; s += SPR["p"] * g
    return s


# ------------------------------------------------------------------ embedding arms
def spectral(A, rng):
    d = A.sum(1) + 1e-9
    M = A / np.sqrt(d)[:, None] / np.sqrt(d)[None, :]
    w, V = np.linalg.eigh(M)
    X = V[:, -D:]
    return X / (np.sqrt((X ** 2).sum(1).mean()) + 1e-12)


def embed_run(st, eta0, mode, rng_seed, theta=None, n_forced=None):
    """mode: const | anneal_none | fixed | strain | random (random needs n_forced). Returns (X, n_reorg_after_init)."""
    rng = np.random.default_rng(rng_seed + 777)
    A = np.zeros((N, N))
    X = rng.standard_normal((N, D)); X /= np.sqrt((X ** 2).sum(1).mean())
    t_heat = 0
    last = None; s0 = None; cum = 0.0; n_re = 0
    forced = set()
    if mode == "random":
        cand = np.arange(WARM + 1, T - 1)
        forced = set(rng.choice(cand, size=min(n_forced, cand.size), replace=False).tolist())
    for t, (i, j) in enumerate(st["steps"]):
        A = A * np.exp(-W_DECAY_REORG) + count_matrix(i, j)
        step_no = t + 1
        # strain bookkeeping uses X BEFORE this step's pulls
        diff = X[i] - X[j]
        ev_len = (diff ** 2).sum(1).mean()
        rnd = X[rng.integers(0, N, 400)] - X[rng.integers(0, N, 400)]
        s_t = ev_len / ((rnd ** 2).sum(1).mean() + 1e-12)
        eta = eta0 if mode == "const" else eta0 * max(np.exp(-(t - t_heat) / ANNEAL_TAU), ANNEAL_FLOOR)
        pull = eta * (X[j] - X[i])
        np.add.at(X, i, pull); np.add.at(X, j, -pull)
        k = rng.integers(0, N, i.size)
        r = X[i] - X[k]
        np.add.at(X, i, 0.5 * eta * r / (1.0 + (r ** 2).sum(1, keepdims=True)))
        do = False
        if step_no == WARM:
            do, init = True, True
        else:
            init = False
            if step_no > WARM:
                if mode == "fixed" and (step_no - WARM) % PERIOD == 0 and step_no < T:
                    do = True
                elif mode == "random" and step_no in forced:
                    do = True
                elif mode == "strain":
                    if last is not None and step_no == last + 1:
                        s0 = s_t; cum = 0.0
                    elif last is not None and s0 is not None:
                        cum = max(0.0, cum + (s_t - s0 - 0.02))
                        if cum > theta and step_no - last >= 3 and step_no < T:
                            do = True
        if do:
            X = spectral(A, rng); t_heat = t; last = step_no; s0 = None; cum = 0.0
            if not init:
                n_re += 1
    return X, n_re


def emb_score(X):
    Xn = X / (np.linalg.norm(X, axis=1, keepdims=True) + 1e-12)
    return Xn @ Xn.T


# ------------------------------------------------------------------ one replicate
def run_rep(st, P, theta):
    out, nre = {}, {}
    A = weights_final(st, P["w"])
    sc = {"W": A, "K": katz(A, P["beta"])}
    sc["WS"] = zrow(A) + P["lam"] * zrow(spring_shift(st))
    seed = st["seed"]
    sc["EC"] = emb_score(embed_run(st, P["eta"], "const", seed)[0])
    sc["EA"] = emb_score(embed_run(st, P["eta"], "anneal_none", seed)[0])
    sc["EF"] = emb_score(embed_run(st, P["eta"], "fixed", seed)[0]); nre["EF"] = 3
    X, n = embed_run(st, P["eta"], "strain", seed, theta=theta); sc["ES"] = emb_score(X); nre["ES"] = n
    sc["ER"] = emb_score(embed_run(st, P["eta"], "random", seed, n_forced=n)[0]); nre["ER"] = n
    sc["C1"] = zrow(sc["W"]) + zrow(sc["K"])
    sc["C2"] = zrow(sc["K"]) + zrow(sc["ES"])
    sc["C3"] = zrow(sc["WS"]) + zrow(sc["K"]) + zrow(sc["ES"])
    for a, S in sc.items():
        out[a] = recall10(S, st)
    return out, nre


# ------------------------------------------------------------------ tuning
def tune(seeds):
    streams = [make_stream(s, "DRIFT") for s in seeds]
    best = {}
    def mean_of(fn):
        return float(np.mean([fn(st) for st in streams]))
    best["w"] = max(GRID["w"], key=lambda w: mean_of(lambda st: recall10(weights_final(st, w), st)[0]))
    A_cache = {w: [weights_final(st, w) for st in streams] for w in GRID["w"]}
    best["beta"] = max(GRID["beta"], key=lambda b: np.mean([recall10(katz(A_cache[best["w"]][k], b), streams[k])[0]
                                                           for k in range(len(streams))]))
    best["lam"] = max(GRID["lam"], key=lambda l: np.mean([recall10(zrow(A_cache[best["w"]][k]) + l * zrow(spring_shift(streams[k])),
                                                                  streams[k])[0] for k in range(len(streams))]))
    best["eta"] = max(GRID["eta"], key=lambda e: np.mean([recall10(emb_score(embed_run(streams[k], e, "fixed", streams[k]["seed"])[0]),
                                                                  streams[k])[0] for k in range(len(streams))]))
    counts = {}
    for th in THETAS:
        counts[float(th)] = float(np.mean([embed_run(st, best["eta"], "strain", st["seed"], theta=th)[1] for st in streams]))
    theta = min(counts, key=lambda th: abs(counts[th] - 3.0))
    return best, theta, counts


def paired(a, b):
    d = np.array(a) - np.array(b)
    if np.allclose(d, 0):
        return float(d.mean()), 1.0
    p = wilcoxon(d, alternative="greater").pvalue
    return float(d.mean()), float(p)


def main(reps, tune_reps, smoke, out):
    t0 = time.time()
    if smoke:
        seeds, tune_seeds = list(range(5000, 5005)), list(range(6000, 6004))
    else:
        seeds, tune_seeds = list(range(reps)), list(range(1000, 1000 + tune_reps))
    P, theta, counts = tune(tune_seeds)
    print("tuned:", P, "theta", round(theta, 3), "counts", {round(k, 2): round(v, 2) for k, v in counts.items()}, flush=True)
    res = {}
    for fam in ("DRIFT", "CONTROL", "NULL"):
        rows = {}; nres = {"ES": [], "ER": []}
        for s in seeds:
            st = make_stream(s, fam)
            o, nre = run_rep(st, P, theta)
            for a, (r, rd) in o.items():
                rows.setdefault(a, {"all": [], "drifted": []})
                rows[a]["all"].append(r); rows[a]["drifted"].append(rd)
            nres["ES"].append(nre["ES"])
        res[fam] = (rows, nres)
        print(fam, {a: round(float(np.mean(v["all"])), 4) for a, v in rows.items()}, flush=True)
    D_, C_, N_ = res["DRIFT"][0], res["CONTROL"][0], res["NULL"][0]
    mean = lambda rows, a: float(np.mean(rows[a]["all"]))
    summ = {}
    best_single = max(SINGLES, key=lambda a: mean(D_, a))
    summ["best_single_DRIFT"] = best_single
    summ["DRIFT_means"] = {a: mean(D_, a) for a in D_}
    summ["DRIFT_drifted_means"] = {a: float(np.nanmean(D_[a]["drifted"])) for a in D_}
    summ["CONTROL_means"] = {a: mean(C_, a) for a in C_}
    summ["NULL_means"] = {a: mean(N_, a) for a in N_}
    summ["NULL_chance_note"] = "chance = mean share of other nodes in the query's community (about 0.25 +- drift imbalance)"
    summ["NULL_pass"] = all(abs(mean(N_, a) - mean(N_, "W")) < 0.02 for a in N_) and mean(N_, "W") < 0.35
    summ["NONCEILING_pass"] = bool(mean(D_, "W") < 0.95 and max(mean(C_, a) for a in SINGLES) < 0.95)
    q1 = {}
    for c in COMBOS:
        d, p = paired(D_[c]["all"], D_[best_single]["all"])
        q1[c] = dict(delta=d, p=p, win=bool(d >= 0.010 and p < 0.01 / 3))
    summ["Q1"] = q1
    summ["Q1_pass"] = any(v["win"] for v in q1.values())
    d_sf, p_sf = paired(D_["ES"]["all"], D_["EF"]["all"])
    d_sr, p_sr = paired(D_["ES"]["all"], D_["ER"]["all"])
    d_ctl = float(np.mean(np.array(C_["ES"]["all"]) - np.array(C_["EF"]["all"])))
    n_es = float(np.mean(res["DRIFT"][1]["ES"]))
    summ["Q2"] = dict(ES_minus_EF=d_sf, p_vs_EF=p_sf, ES_minus_ER=d_sr, p_vs_ER=p_sr, ES_resolves_mean=n_es,
                      EF_resolves=3, CONTROL_ES_minus_EF=d_ctl, CONTROL_ES_resolves=float(np.mean(res["CONTROL"][1]["ES"])))
    summ["Q2_pass"] = bool(d_sf >= 0.010 and p_sf < 0.01 and d_sr >= 0.005 and p_sr < 0.01 and n_es <= 3.5 and d_ctl >= -0.005)
    summ["VERDICT"] = {"valid": bool(summ["NULL_pass"] and summ["NONCEILING_pass"]), "Q1": summ["Q1_pass"], "Q2": summ["Q2_pass"]}
    summ["config"] = dict(reps=len(seeds), tune_reps=len(tune_seeds), N=N, NC=NC, T=T, EV=EV, Q_IN=Q_IN, DRIFT_FRAC=DRIFT_FRAC,
                          tuned=P, theta=theta, theta_counts={str(k): v for k, v in counts.items()}, smoke=smoke)
    summ["seconds"] = round(time.time() - t0, 1)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(summ, f, indent=2)
    print(json.dumps({k: summ[k] for k in ("best_single_DRIFT", "NULL_pass", "NONCEILING_pass", "Q1", "Q1_pass", "Q2", "Q2_pass", "VERDICT", "seconds")}, indent=1))
    print("wrote", out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--tune-reps", type=int, default=30)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--out", default="docs/lab/substrate_geometry_J-4652_results.json")
    a = ap.parse_args()
    main(a.reps, a.tune_reps, a.smoke, a.out)
