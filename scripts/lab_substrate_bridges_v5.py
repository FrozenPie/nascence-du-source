"""Experiment B' of docs/staged/living_substrate.md: do many WEAK links jointly reveal a bridge that the STRONGEST
single route misses? (musings R1.4 mycelial growth, R2.5 percolation.)  Pure synthetic, numpy only.

Setup: 300 nodes, 6 hidden communities of 50. A sparse weighted observed graph: in-community pairs link with prob
p_in and weight Exp(1.5), cross pairs link with prob 0.01 and weight Exp(0.8). Task: for each query node rank all
NON-neighbours; truth = non-neighbours in the same hidden community. Metric: precision@10 (mean over queries).

Arms (all standard graph quantities, deliberately; the claim under test is the aggregation rule):
  MAX   strongest single 2-hop route: max_k min(A_ik, A_kj)           (the 'follow the strongest relation' view)
  SUM   all weak 2-hop routes together: (A @ A)_ij                    (the 'percolation / many weak links' view)
  CN    unweighted common-neighbour count
  KATZ  weak routes up to 4 hops: 0.1 A^2 + 0.01 A^3 + 0.001 A^4
  RAND  random order (floor)

Pre-registered before the first run:
  Conditions c = 0..4 vary p_in = 0.04, 0.06, 0.08, 0.10, 0.12 (density of observed in-community links).
  K = 200 graphs per condition (seeds 0..199); paired over graphs.
  BRIDGE pass: SUM - MAX >= 0.02 precision@10 with one-sided paired Wilcoxon p < 0.01 in >= 3 of 5 conditions.
  SHUFFLED-STRUCTURE NULL (guards 'attractive but meaningless clusters'): same graphs with community labels
  destroyed (p_cross = p_in, weights identical); every arm must stay within 0.02 of RAND. If any arm exceeds RAND
  by >= 0.02 on the null, the harness leaks structure and the run is void.
  Diagnostics, not tests: KATZ - SUM, CN vs SUM.
"""
import json
import sys
import time

import numpy as np
from scipy.stats import wilcoxon

N, C = 300, 6
P_IN_SET = (0.04, 0.06, 0.08, 0.10, 0.12)
P_OUT = 0.01
TOPK = 10


def make_graph(rng, p_in, null=False):
    comm = np.repeat(np.arange(C), N // C)
    iu, ju = np.triu_indices(N, 1)
    same = comm[iu] == comm[ju]
    p = np.where(same, p_in, p_in if null else P_OUT)
    keep = rng.random(iu.size) < p
    # null: weights must not leak the hidden labels either (smoke run caught this: arms beat RAND on the null)
    w = np.where(same | null, rng.exponential(1.5, iu.size), rng.exponential(0.8, iu.size))
    A = np.zeros((N, N))
    A[iu[keep], ju[keep]] = w[keep]
    A = A + A.T
    return A, comm


def scores(A):
    B = (A > 0).astype(float)
    A2 = A @ A
    out = {"SUM": A2, "CN": B @ B}
    mx = np.zeros((N, N))
    for k in range(N):
        mx = np.maximum(mx, np.minimum(A[:, k:k + 1], A[k:k + 1, :]))
    out["MAX"] = mx
    A3 = A2 @ A
    out["KATZ"] = 0.1 * A2 + 0.01 * A3 + 0.001 * (A3 @ A)
    return out


def precision_at_k(S, A, comm, jitter, null_truth):
    adj = A > 0
    cand = ~adj & ~np.eye(N, dtype=bool)
    truth = (comm[:, None] == comm[None, :]) & cand
    sc = np.where(cand, S + 1e-9 * jitter, -np.inf)
    top = np.argpartition(-sc, TOPK, axis=1)[:, :TOPK]
    hits = np.take_along_axis(truth, top, axis=1).sum(1)
    rows = truth.sum(1) > 0
    return float((hits[rows] / TOPK).mean())


def run_condition(p_in, seeds, null=False):
    res = {a: [] for a in ("MAX", "SUM", "CN", "KATZ", "RAND")}
    for sd in seeds:
        rng = np.random.default_rng(sd + (100000 if null else 0) + int(p_in * 1000) * 7919)
        A, comm = make_graph(rng, p_in, null)
        jit = rng.random((N, N))
        sc = scores(A)
        sc["RAND"] = np.zeros((N, N))
        for a in res:
            res[a].append(precision_at_k(sc[a], A, comm, jit, null))
    return res


def pw(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return 1.0 if np.allclose(a, b) else float(wilcoxon(a, b, alternative="greater").pvalue)


def main(reps=200, out="docs/lab/substrate_bridges_v5_results.json"):
    t0 = time.time()
    seeds = range(reps)
    rows, null_rows, wins = [], [], 0
    for c, p_in in enumerate(P_IN_SET):
        r = run_condition(p_in, seeds)
        row = {"cond": c, "p_in": p_in, **{a: float(np.mean(v)) for a, v in r.items()}}
        row["SUM_minus_MAX"] = row["SUM"] - row["MAX"]
        row["p_SUM_gt_MAX"] = pw(r["SUM"], r["MAX"])
        row["KATZ_minus_SUM"] = row["KATZ"] - row["SUM"]
        row["CN_minus_SUM"] = row["CN"] - row["SUM"]
        row["won"] = bool(row["SUM_minus_MAX"] >= 0.02 and row["p_SUM_gt_MAX"] < 0.01)
        wins += row["won"]
        rows.append(row)
        rn = run_condition(p_in, seeds, null=True)
        nrow = {"cond": c, "p_in": p_in, **{a: float(np.mean(v)) for a, v in rn.items()}}
        nrow["max_arm_minus_RAND"] = max(nrow[a] - nrow["RAND"] for a in ("MAX", "SUM", "CN", "KATZ"))
        null_rows.append(nrow)
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()}, flush=True)
    null_ok = bool(max(r["max_arm_minus_RAND"] for r in null_rows) < 0.02)
    s = {"conditions": rows, "null": null_rows, "BRIDGE_histories_won": wins, "BRIDGE_pass": bool(wins >= 3),
         "NULL_pass": null_ok, "VERDICT": "YES" if wins >= 3 and null_ok else "NO / VOID (see which)",
         "seconds": round(time.time() - t0, 1)}
    json.dump(s, open(out, "w", encoding="utf-8"), indent=2)
    print({k: s[k] for k in ("BRIDGE_histories_won", "BRIDGE_pass", "NULL_pass", "VERDICT", "seconds")})
    print("null max arm-RAND per cond:", [round(r["max_arm_minus_RAND"], 4) for r in null_rows])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--out", default="docs/lab/substrate_bridges_v5_results.json")
    a = ap.parse_args()
    main(a.reps, a.out)
