"""J-4650 / musings R1.3 of docs/staged/living_substrate.md: does keeping a SCAR (failure history as a traversal cost
that does not delete the edge) beat RESET (failed edges simply zeroed) on LATER traversal?  Synthetic only: numpy/scipy,
no Du store, no core import, no model call.

Pre-registered before the first run (nothing below is tuned after a run):
  Graph: N=200 nodes, 8 planted communities of 25, ~8 out-edges per node (80% within community).
  [Amended after the 5-seed smoke, before the 200-rep run: the smoke showed a no-trap control is policy-invariant
  (uniform fail prob makes success3 identical for every arm), so it tests nothing. Control family is now: the same
  trap graph and history, but the failure probabilities used at EVALUATION are permuted across edges, so history is
  uninformative about the future (past failures do not predict later failures).]
  Edge types: ordinary (fail prob 0.15, prior attractiveness N(0.7,0.3)); TRAP (fraction 0.20 in family "trap";
  fail prob 0.85, prior attractiveness N(1.0,0.3), i.e. traps LOOK better).  Family "control": see amendment.
  History (identical event stream for every arm): 3000 uniform 3-hop exploration walks, each edge traversal has an
  observed outcome (fail with the edge's fail prob; a failed hop ends the walk).  Then a LATE phase: 3000 more uniform
  walks whose outcomes are NOT observed (popularity-only reuse, the way a weight is re-reinforced by use).
  Weight w_e starts at the prior attractiveness*2 and gains +1 per traversal in both phases.
  Arms:
    BASE   score = log1p(w)                                  (failures ignored)
    RESET  as BASE but on an observed failure w_e := 0       (failed path zeroed; it can regrow from late reuse)
    SCAR   as BASE plus per-edge cost c_e (+1 on failure, -0.3 on success, floor 0); score = log1p(w) - 1.0*c_e
           (edge never deleted, w untouched)
    SHUF   SCAR with c permuted across edges within the replicate (information null)
  Task (evaluated exactly, no sampling): from every node, a 3-hop walk choosing out-edges by softmax(score/0.3);
  primary metric = mean probability the walk completes with no failing hop (success3).  Secondary = mean probability
  the first hop uses a trap edge (trap_use), the "re-tries a failed route" rate.
  K = 200 replicates (seeds 0..199); smoke run on seeds 0..4 first.
  PASS ("scar helps") requires, on family trap, paired over K replicates (one-sided Wilcoxon p<0.01 each):
     SCAR - BASE >= 0.03 success3, SCAR - RESET >= 0.02, SCAR - SHUF >= 0.02.
  CONTROL: SCAR - BASE must be < 0.02 on family control (scar must not win where there is nothing to learn).
  Non-ceiling guard: control BASE mean success3 < 0.95 (and trap BASE reported).
  Harness sanity: with no traps and fail prob 0 for all edges every arm must score exactly 1.0 (checked at startup).
Failure is a result; no tuning sweep.
"""
import json
import sys
import time

import numpy as np
from scipy.stats import wilcoxon

N, COMM, DEG, TAU, HOPS = 200, 8, 8, 0.3, 3
TRAIN_WALKS, LATE_WALKS = 3000, 3000
LAM = 1.0


def build(seed, trap_frac, fail_ord=0.15, fail_trap=0.85):
    r = np.random.default_rng(seed)
    comm = np.arange(N) // (N // COMM)
    src, dst = [], []
    for u in range(N):
        for _ in range(DEG):
            if r.random() < 0.8:
                v = r.choice(np.where(comm == comm[u])[0])
            else:
                v = r.integers(N)
            if v != u:
                src.append(u)
                dst.append(int(v))
    src, dst = np.array(src), np.array(dst)
    E = len(src)
    trap = r.random(E) < trap_frac
    fail = np.where(trap, fail_trap, fail_ord)
    prior = np.where(trap, r.normal(1.0, 0.3, E), r.normal(0.7, 0.3, E)).clip(0.05)
    return r, src, dst, trap, fail, prior


def out_index(src):
    return [np.where(src == u)[0] for u in range(N)]


def walks(r, src, dst, out, n):
    """n uniform walks of HOPS hops: list of edge-id lists (each pre-sampled uniformly)."""
    res = []
    for _ in range(n):
        u = int(r.integers(N))
        w = []
        for _ in range(HOPS):
            e = out[u]
            if len(e) == 0:
                break
            k = int(e[r.integers(len(e))])
            w.append(k)
            u = int(dst[k])
        res.append(w)
    return res


def evaluate(score, src, dst, out, fail, trap):
    v = np.ones(N)
    for _ in range(HOPS):
        nv = np.zeros(N)
        for u in range(N):
            e = out[u]
            if len(e) == 0:
                continue
            s = score[e] / TAU
            p = np.exp(s - s.max())
            p /= p.sum()
            nv[u] = np.sum(p * (1 - fail[e]) * v[dst[e]])
        v = nv
    trap_use = []
    for u in range(N):
        e = out[u]
        if len(e) == 0:
            continue
        s = score[e] / TAU
        p = np.exp(s - s.max())
        p /= p.sum()
        trap_use.append(np.sum(p * trap[e]))
    return float(v.mean()), float(np.mean(trap_use))


def replicate(seed, trap_frac, fail_ord=0.15, fail_trap=0.85, perm_eval=False):
    r, src, dst, trap, fail, prior = build(seed, trap_frac, fail_ord, fail_trap)
    out = out_index(src)
    E = len(src)
    w0 = prior * 2
    hist = walks(r, src, dst, out, TRAIN_WALKS)
    late = walks(r, src, dst, out, LATE_WALKS)
    # pre-sample outcomes once so every arm sees the identical event stream
    events = []
    for wk in hist:
        ev = []
        for k in wk:
            bad = r.random() < fail[k]
            ev.append((k, bad))
            if bad:
                break
        events.append(ev)
    wB, wR, wS = w0.copy(), w0.copy(), w0.copy()
    cS = np.zeros(E)
    for ev in events:
        for k, bad in ev:
            wB[k] += 1
            wS[k] += 1
            if bad:
                wR[k] = 0.0
                cS[k] += 1.0
            else:
                wR[k] += 1
                cS[k] = max(0.0, cS[k] - 0.3)
    for wk in late:  # popularity-only reuse, outcomes unseen
        for k in wk:
            wB[k] += 1
            wR[k] += 1
            wS[k] += 1
    cSh = cS[r.permutation(E)]
    sc = {"BASE": np.log1p(wB), "RESET": np.log1p(wR), "SCAR": np.log1p(wS) - LAM * cS,
          "SHUF": np.log1p(wS) - LAM * cSh}
    if perm_eval:
        pe = r.permutation(E)
        fail, trap = fail[pe], trap[pe]
    return {a: evaluate(s, src, dst, out, fail, trap) for a, s in sc.items()}


def pw(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return 1.0 if np.allclose(a, b) else float(wilcoxon(a, b, alternative="greater").pvalue)


def sanity():
    res = replicate(99, 0.0, fail_ord=0.0)
    ok = all(abs(v[0] - 1.0) < 1e-9 for v in res.values())
    print("harness sanity (no failures -> every arm success3 == 1.0):", ok)
    return ok


def run(reps, out):
    t0 = time.time()
    if not sanity():
        print("HARNESS WRONG: stop")
        return
    S = {}
    for fam, tf in (("trap", 0.20), ("control", 0.20)):
        R = [replicate(sd, tf, perm_eval=(fam == "control")) for sd in range(reps)]
        S[fam] = {a: [x[a][0] for x in R] for a in ("BASE", "RESET", "SCAR", "SHUF")}
        S[fam + "_trapuse"] = {a: [x[a][1] for x in R] for a in ("BASE", "RESET", "SCAR", "SHUF")}
    m = lambda f, a: float(np.mean(S[f][a]))
    d = lambda f, a, b: float(np.mean(np.array(S[f][a]) - np.array(S[f][b])))
    res = {"reps": reps}
    for fam in ("trap", "control"):
        res[fam] = {a: m(fam, a) for a in ("BASE", "RESET", "SCAR", "SHUF")}
        res[fam + "_trap_use"] = {a: float(np.mean(S[fam + "_trapuse"][a])) for a in ("BASE", "RESET", "SCAR", "SHUF")}
    res["trap_SCAR_minus_BASE"], res["p_vs_BASE"] = d("trap", "SCAR", "BASE"), pw(S["trap"]["SCAR"], S["trap"]["BASE"])
    res["trap_SCAR_minus_RESET"], res["p_vs_RESET"] = d("trap", "SCAR", "RESET"), pw(S["trap"]["SCAR"], S["trap"]["RESET"])
    res["trap_SCAR_minus_SHUF"], res["p_vs_SHUF"] = d("trap", "SCAR", "SHUF"), pw(S["trap"]["SCAR"], S["trap"]["SHUF"])
    res["trap_RESET_minus_BASE"] = d("trap", "RESET", "BASE")
    res["control_SCAR_minus_BASE"] = d("control", "SCAR", "BASE")
    res["PASS_trap"] = bool(res["trap_SCAR_minus_BASE"] >= 0.03 and res["p_vs_BASE"] < 0.01
                            and res["trap_SCAR_minus_RESET"] >= 0.02 and res["p_vs_RESET"] < 0.01
                            and res["trap_SCAR_minus_SHUF"] >= 0.02 and res["p_vs_SHUF"] < 0.01)
    res["PASS_control"] = bool(res["control_SCAR_minus_BASE"] < 0.02)
    res["PASS_nonceiling"] = bool(res["control"]["BASE"] < 0.95)
    res["VERDICT"] = "YES" if (res["PASS_trap"] and res["PASS_control"] and res["PASS_nonceiling"]) else "NO / VOID (see which)"
    res["seconds"] = round(time.time() - t0, 1)
    json.dump(res, open(out, "w", encoding="utf-8"), indent=2)
    print(json.dumps(res, indent=1))
    print("wrote", out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--out", default="docs/lab/substrate_scar_J-4650_results.json")
    a = ap.parse_args()
    run(a.reps, a.out)
