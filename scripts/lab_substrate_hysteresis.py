"""Experiment A of docs/staged/living_substrate.md: does a history-dependent (plastic spring) edge model carry
useful information that a plain decayed weight does not?

PURE SYNTHETIC LAB. Imports only numpy/scipy. Touches no Du store, no `core`, no model call, writes only the one
results file named below. Pre-registered tests (plan section 3), fixed before the first run:

  T0  arm E (elastic, no plasticity) final state identical across histories (max diff < 1e-9).
  T1  arm P final-state distance across histories > distance across reseeded identical histories, paired
      Wilcoxon p < 0.01 over K replicates.
  T2  on the history family, best-P beats best-W by >= 0.03 recall@10 (paired over replicates), with the
      per-history test (mean diff >= 0.03 and one-sided paired Wilcoxon p < 0.01) holding in >= 3 of 5 histories.
  CONTROL  on the control family (truth independent of order) best-P must NOT beat best-W by >= 0.03; if it does,
      P is fitting noise and T2 is void.

One pre-declared tuning sweep (27 cells per arm) is run on separate seeds BEFORE the confirmatory run on fresh seeds.
Extra diagnostic arm Wsat (decayed weight with a cap) is reported but is NOT part of T2: it asks whether the
"mechanical" gain is just a two-timescale weight.

Usage:  python scripts/lab_substrate_hysteresis.py [--reps 200] [--tune-reps 30] [--out PATH]
"""
import argparse
import itertools
import json
import sys
import time

import numpy as np
from scipy.stats import wilcoxon

N_NODES = 300
N_COMM = 6
P_IN, P_OUT = 0.30, 0.05
T_TOTAL = 400.0
N_HIST = 5
EV_PER_EDGE = 8
FRAC_TRUE = 0.11
FRAC_DECOY = 0.30   # revised from 0.11 after the smoke run hit a ceiling (all arms ~1.0)
SIGMA = 0.10          # multiplicative amplitude noise per event
LAMBDA_E = 0.5        # elastic relaxation rate
SETTLE = 60.0         # settle time after the final probe (exp(-30) ~ 1e-13)
KS = (5, 10)


# ---------------------------------------------------------------- network
def make_network(rng):
    comm = np.repeat(np.arange(N_COMM), N_NODES // N_COMM)
    iu, ju = np.triu_indices(N_NODES, 1)
    same = comm[iu] == comm[ju]
    keep = rng.random(iu.size) < np.where(same, P_IN, P_OUT)
    ei, ej = iu[keep], ju[keep]
    m = ei.size
    deg = np.bincount(np.concatenate([ei, ej]), minlength=N_NODES)
    dmax = int(deg.max())
    inc = -np.ones((N_NODES, dmax), dtype=np.int64)
    fill = np.zeros(N_NODES, dtype=np.int64)
    for e in range(m):
        for n in (ei[e], ej[e]):
            inc[n, fill[n]] = e
            fill[n] += 1
    return m, inc


# ---------------------------------------------------------------- histories
def _pad(per_edge_times):
    """list (len M) of arrays -> times (M,L) and mask (M,L), each row sorted."""
    L = max((len(t) for t in per_edge_times), default=1)
    L = max(L, 1)
    times = np.zeros((len(per_edge_times), L))
    mask = np.zeros((len(per_edge_times), L), dtype=bool)
    for i, t in enumerate(per_edge_times):
        t = np.sort(t)
        times[i, : len(t)] = t
        mask[i, : len(t)] = True
    return times, mask


def history_family(m, rng, hist):
    """truth = edges with consistent SPACED use; decoys get the same event count as one BURST."""
    perm = rng.permutation(m)
    n_true, n_dec = int(FRAC_TRUE * m), int(FRAC_DECOY * m)
    true_idx, dec_idx, rest = perm[:n_true], perm[n_true:n_true + n_dec], perm[n_true + n_dec:]
    ev = [np.empty(0)] * m
    span = T_TOTAL / EV_PER_EDGE
    for e in true_idx:
        if hist == 3:                       # true use clustered in the first half, still spaced
            base = np.arange(EV_PER_EDGE) * (T_TOTAL / 2 / EV_PER_EDGE)
            ev[e] = base + rng.random(EV_PER_EDGE) * (T_TOTAL / 2 / EV_PER_EDGE)
        elif hist == 4:                     # fully random times
            ev[e] = rng.random(EV_PER_EDGE) * T_TOTAL
        else:                               # evenly spaced with jitter
            ev[e] = np.arange(EV_PER_EDGE) * span + rng.random(EV_PER_EDGE) * span
    start = {0: 380.0, 1: 5.0, 2: 200.0, 3: 380.0}
    for e in dec_idx:
        s0 = rng.random() * (T_TOTAL - 6) if hist == 4 else start[hist]
        ev[e] = s0 + rng.random(EV_PER_EDGE) * 5.0
    for e in rest:
        ev[e] = rng.random(rng.integers(1, 3)) * T_TOTAL
    truth = np.zeros(m, dtype=bool)
    truth[true_idx] = True
    return _pad(ev), truth


def control_family(m, rng, truth_idx=None):
    """truth = edges with MORE events; times uniformly random, so order carries no signal."""
    if truth_idx is None:
        truth_idx = rng.permutation(m)[: int(FRAC_TRUE * m)]
    truth = np.zeros(m, dtype=bool)
    truth[truth_idx] = True
    ev = [rng.random(EV_PER_EDGE if truth[e] else 3) * T_TOTAL for e in range(m)]
    return _pad(ev), truth


# ---------------------------------------------------------------- arms (vectorised over edges)
def run_arms(times, mask, noise, w_cells, wsat_cells, p_cells, with_e=True):
    """Return dict arm -> dict cell -> score vector (or state matrix for E/P distance)."""
    m, L = times.shape
    amp = 1.0 + SIGMA * noise                                   # (M, L) per-event amplitude, fixed per noise seed
    out = {}

    # ---- generic loop: states are dicts of (cells, M) arrays, one loop for every cell of one arm
    def loop(init, relax, event):
        st = init
        tprev = np.zeros(m)
        for j in range(L):
            tj = np.where(mask[:, j], times[:, j], tprev)
            dt = tj - tprev
            relax(st, dt)
            ev = mask[:, j]
            event(st, ev, amp[:, j])
            tprev = tj
        # final probe at T_TOTAL on every edge, then settle
        dt = T_TOTAL - tprev
        relax(st, dt)
        return st

    # W : decayed weight
    d = np.array([c[0] for c in w_cells])[:, None]
    st = loop({"w": np.zeros((len(w_cells), m))},
              lambda s, dt: s.__setitem__("w", s["w"] * np.exp(-d * dt)),
              lambda s, ev, a: s.__setitem__("w", s["w"] + ev * a))
    out["W"] = {tuple(c): st["w"][i] for i, c in enumerate(w_cells)}

    # Wsat : decayed weight with a cap (diagnostic)
    d = np.array([c[0] for c in wsat_cells])[:, None]
    cap = np.array([c[1] for c in wsat_cells])[:, None]
    st = loop({"w": np.zeros((len(wsat_cells), m))},
              lambda s, dt: s.__setitem__("w", s["w"] * np.exp(-d * dt)),
              lambda s, ev, a: s.__setitem__("w", np.minimum(cap, s["w"] + ev * a)))
    out["Wsat"] = {tuple(c): st["w"][i] for i, c in enumerate(wsat_cells)}

    # P / S : plastic spring. state x (elastic), s (plastic rest shift), c (scar)
    pp = np.array([c[0] for c in p_cells])[:, None]
    rho = np.array([c[1] for c in p_cells])[:, None]
    yy = np.array([c[2] for c in p_cells])[:, None]

    def relax_p(s, dt):
        s["x"] = s["x"] * np.exp(-LAMBDA_E * dt)
        s["s"] = s["s"] * np.exp(-rho * dt)
        s["c"] = s["c"] * np.exp(-rho * dt)

    def event_p(s, ev, a):
        room = np.maximum(yy - s["x"], 0.0)
        g = np.minimum(a, room) * ev
        over = np.maximum(a - room, 0.0) * ev
        s["x"] = s["x"] + g
        s["s"] = s["s"] + pp * g
        s["c"] = s["c"] + over

    z = np.zeros((len(p_cells), m))
    st = loop({"x": z.copy(), "s": z.copy(), "c": z.copy()}, relax_p, event_p)
    # settle: elastic part decays away so final state is a function of the plastic memory alone
    st["x"] = st["x"] * np.exp(-LAMBDA_E * SETTLE)
    out["P"] = {tuple(c): st["s"][i] for i, c in enumerate(p_cells)}
    out["_S_parts"] = {tuple(c): (st["s"][i], st["c"][i]) for i, c in enumerate(p_cells)}
    out["_x_after_settle_max"] = float(np.abs(st["x"]).max())

    # E : elastic only, no plasticity (null). state = (elastic displacement after settle, plastic shift)
    if with_e:
        zE = np.zeros((1, m))
        stE = loop({"x": zE.copy(), "s": zE.copy()},
                   lambda s, dt: s.__setitem__("x", s["x"] * np.exp(-LAMBDA_E * dt)),
                   lambda s, ev, a: s.__setitem__("x", s["x"] + ev * a))
        stE["x"] = stE["x"] * np.exp(-LAMBDA_E * SETTLE)
        out["E_state"] = np.concatenate([stE["x"][0], stE["s"][0]])
    return out


# ---------------------------------------------------------------- scoring
def recall_at_k(score, truth, inc, tie, ks=KS):
    """per query node: fraction of its true incident edges inside the top-k incident edges by score."""
    valid = inc >= 0
    e = np.where(valid, inc, 0)
    sc = np.where(valid, score[e] + 1e-9 * tie[e], -np.inf)
    tr = np.where(valid, truth[e], False)
    ntrue = tr.sum(1)
    rows = ntrue > 0
    order = np.argsort(-sc, axis=1)
    trs = np.take_along_axis(tr, order, axis=1)
    res = {}
    for k in ks:
        res[k] = float(((trs[:, :k].sum(1))[rows] / ntrue[rows]).mean())
    return res


def best_cell(cells_scores, truth_list, inc, tie_list):
    """mean recall@10 across histories for each cell -> argmax cell."""
    best, best_v = None, -1.0
    for cell, score_list in cells_scores.items():
        v = np.mean([recall_at_k(sc, tr, inc, ti)[10] for sc, tr, ti in zip(score_list, truth_list, tie_list)])
        if v > best_v:
            best, best_v = cell, v
    return best, best_v


# ---------------------------------------------------------------- grids
W_CELLS = [(d,) for d in np.geomspace(0.0005, 0.5, 27)]
WSAT_CELLS = [(d, c) for d in np.geomspace(0.0005, 0.5, 9) for c in (1.0, 2.0, 4.0)]
P_CELLS = [(p, r, y) for p, r, y in itertools.product((0.2, 0.5, 1.0), (0.002, 0.01, 0.05), (1.0, 2.0, 4.0))]
S_COSTS = (0.25, 0.5, 1.0)


def build_replicate(seed, family):
    rng = np.random.default_rng(seed)
    m, inc = make_network(rng)
    tie = rng.random(m)
    hists, truths, noises = [], [], []
    if family == "history":
        for h in range(N_HIST):
            (t, mk), tr = history_family(m, rng, h)
            hists.append((t, mk)); truths.append(tr)
            noises.append(rng.standard_normal(t.shape))
    else:
        tidx = rng.permutation(m)[: int(FRAC_TRUE * m)]
        for h in range(N_HIST):
            (t, mk), tr = control_family(m, rng, tidx)
            hists.append((t, mk)); truths.append(tr)
            noises.append(rng.standard_normal(t.shape))
    return m, inc, tie, hists, truths, noises


def tune(family, seeds):
    """pick best cell per arm by mean recall@10 over tuning replicates and histories."""
    acc = {"W": {c: [] for c in W_CELLS}, "Wsat": {c: [] for c in WSAT_CELLS},
           "P": {c: [] for c in P_CELLS}}
    sacc = {(c, sc): [] for c in P_CELLS for sc in S_COSTS}
    for sd in seeds:
        m, inc, tie, hists, truths, noises = build_replicate(sd, family)
        for (t, mk), tr, nz in zip(hists, truths, noises):
            o = run_arms(t, mk, nz, W_CELLS, WSAT_CELLS, P_CELLS, with_e=False)
            for arm in ("W", "Wsat", "P"):
                for cell, sc in o[arm].items():
                    acc[arm][tuple(cell)].append(recall_at_k(sc, tr, inc, tie)[10])
            for cell, (s_, c_) in o["_S_parts"].items():
                for scost in S_COSTS:
                    sacc[(tuple(cell), scost)].append(recall_at_k(s_ - scost * c_, tr, inc, tie)[10])
    chosen = {}
    for arm in acc:
        cell = max(acc[arm], key=lambda c: np.mean(acc[arm][c]))
        chosen[arm] = (cell, float(np.mean(acc[arm][cell])))
    cell = max(sacc, key=lambda c: np.mean(sacc[c]))
    chosen["S"] = (cell, float(np.mean(sacc[cell])))
    return chosen


def confirm(family, seeds, chosen):
    wc, wsc, pc = chosen["W"][0], chosen["Wsat"][0], chosen["P"][0]
    (sc_cell, sc_cost) = chosen["S"][0]
    res = {a: [[] for _ in range(N_HIST)] for a in ("W", "Wsat", "P", "S")}
    res10 = {a: [[] for _ in range(N_HIST)] for a in res}
    dist_hist, dist_noise, e_maxdiff, x_after = [], [], [], 0.0
    for sd in seeds:
        m, inc, tie, hists, truths, noises = build_replicate(sd, family)
        p_states, e_states = [], []
        for h, ((t, mk), tr, nz) in enumerate(zip(hists, truths, noises)):
            o = run_arms(t, mk, nz, [wc], [wsc], [pc, sc_cell], with_e=True)
            res["W"][h].append(recall_at_k(o["W"][wc], tr, inc, tie)[5])
            res10["W"][h].append(recall_at_k(o["W"][wc], tr, inc, tie)[10])
            res["Wsat"][h].append(recall_at_k(o["Wsat"][wsc], tr, inc, tie)[5])
            res10["Wsat"][h].append(recall_at_k(o["Wsat"][wsc], tr, inc, tie)[10])
            sp = o["P"][tuple(pc)]
            res["P"][h].append(recall_at_k(sp, tr, inc, tie)[5])
            res10["P"][h].append(recall_at_k(sp, tr, inc, tie)[10])
            s_, c_ = o["_S_parts"][tuple(sc_cell)]
            ssc = s_ - sc_cost * c_
            res["S"][h].append(recall_at_k(ssc, tr, inc, tie)[5])
            res10["S"][h].append(recall_at_k(ssc, tr, inc, tie)[10])
            p_states.append(sp); e_states.append(o["E_state"])
            x_after = max(x_after, o["_x_after_settle_max"])
        # T0 / T1 distances (history family only is meaningful, but computed for both)
        e_maxdiff.append(max(np.abs(a - b).max() for a, b in itertools.combinations(e_states, 2)))
        dh = [np.linalg.norm(a - b) / np.sqrt(m) for a, b in itertools.combinations(p_states, 2)]
        # noise floor: SAME history (0), reseeded amplitude noise
        rng = np.random.default_rng(10_000 + sd)
        t0, mk0 = hists[0]
        reseeded = [run_arms(t0, mk0, rng.standard_normal(t0.shape), [wc], [wsc], [pc], with_e=False)["P"][tuple(pc)]
                    for _ in range(N_HIST)]
        dn = [np.linalg.norm(a - b) / np.sqrt(m) for a, b in itertools.combinations(reseeded, 2)]
        dist_hist.append(float(np.mean(dh))); dist_noise.append(float(np.mean(dn)))
    return {"r5": res, "r10": res10, "dist_hist": dist_hist, "dist_noise": dist_noise,
            "e_maxdiff": e_maxdiff, "x_after": x_after}


def paired_p(a, b, alt="greater"):
    a, b = np.asarray(a), np.asarray(b)
    if np.allclose(a, b):
        return 1.0
    return float(wilcoxon(a, b, alternative=alt).pvalue)


def summarise(hist_res, ctrl_res, chosen_h, chosen_c):
    s = {}
    s["tuned_cells_history"] = {a: repr(chosen_h[a]) for a in chosen_h}
    s["tuned_cells_control"] = {a: repr(chosen_c[a]) for a in chosen_c}
    # T0
    s["T0_max_E_state_diff"] = float(max(hist_res["e_maxdiff"]))
    s["T0_pass"] = bool(s["T0_max_E_state_diff"] < 1e-9)
    # T1
    dh, dn = hist_res["dist_hist"], hist_res["dist_noise"]
    s["T1_mean_dist_across_histories"] = float(np.mean(dh))
    s["T1_mean_dist_noise_floor"] = float(np.mean(dn))
    s["T1_p"] = paired_p(dh, dn)
    s["T1_pass"] = bool(s["T1_p"] < 0.01 and np.mean(dh) > np.mean(dn))
    # T2 on recall@10 (history family) per history
    per_hist, wins = [], 0
    for h in range(N_HIST):
        P, W, Ws, S = (np.array(hist_res["r10"][a][h]) for a in ("P", "W", "Wsat", "S"))
        diff = P - W
        row = {"history": h, "W": float(W.mean()), "Wsat": float(Ws.mean()), "P": float(P.mean()), "S": float(S.mean()),
               "P_minus_W": float(diff.mean()), "p_P_gt_W": paired_p(P, W),
               "P_minus_Wsat": float((P - Ws).mean()), "p_P_gt_Wsat": paired_p(P, Ws),
               "S_minus_W": float((S - W).mean())}
        row["won"] = bool(row["P_minus_W"] >= 0.03 and row["p_P_gt_W"] < 0.01)
        wins += row["won"]
        per_hist.append(row)
    s["T2_per_history"] = per_hist
    s["T2_histories_won"] = wins
    s["T2_pass"] = bool(wins >= 3)
    # control
    ctrl = []
    for h in range(N_HIST):
        P, W = np.array(ctrl_res["r10"]["P"][h]), np.array(ctrl_res["r10"]["W"][h])
        ctrl.append({"history": h, "W": float(W.mean()), "P": float(P.mean()), "P_minus_W": float((P - W).mean())})
    s["CONTROL_per_history"] = ctrl
    s["CONTROL_max_P_minus_W"] = float(max(c["P_minus_W"] for c in ctrl))
    s["CONTROL_pass"] = bool(s["CONTROL_max_P_minus_W"] < 0.03)
    s["VERDICT"] = ("YES" if s["T0_pass"] and s["T1_pass"] and s["T2_pass"] and s["CONTROL_pass"]
                    else "NO / VOID (see which test failed)")
    s["x_after_settle_max"] = hist_res["x_after"]
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--tune-reps", type=int, default=30)
    ap.add_argument("--out", default="docs/lab/substrate_hysteresis_results.json")
    args = ap.parse_args()
    t0 = time.time()
    tune_seeds = list(range(1000, 1000 + args.tune_reps))
    conf_seeds = list(range(args.reps))
    print(f"tuning on seeds {tune_seeds[0]}..{tune_seeds[-1]} (history + control)", flush=True)
    ch = tune("history", tune_seeds)
    cc = tune("control", tune_seeds)
    print("tuned (history):", {k: (v[0], round(v[1], 3)) for k, v in ch.items()}, flush=True)
    print("confirmatory run on seeds 0..%d" % (args.reps - 1), flush=True)
    hr = confirm("history", conf_seeds, ch)
    # control family: use the control family's own tuned W, but P tuned on HISTORY family cells would be unfair;
    # each family is tuned for itself so P gets its best shot at the control.
    cr = confirm("control", conf_seeds, cc)
    summary = summarise(hr, cr, ch, cc)
    summary["seconds"] = round(time.time() - t0, 1)
    summary["config"] = {"N": N_NODES, "reps": args.reps, "tune_reps": args.tune_reps, "histories": N_HIST,
                         "sigma": SIGMA, "lambda_e": LAMBDA_E}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps({k: summary[k] for k in ("T0_pass", "T0_max_E_state_diff", "T1_pass", "T1_p",
                                              "T1_mean_dist_across_histories", "T1_mean_dist_noise_floor",
                                              "T2_pass", "T2_histories_won", "CONTROL_pass",
                                              "CONTROL_max_P_minus_W", "VERDICT", "seconds")}, indent=2))
    for row in summary["T2_per_history"]:
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()})
    print("wrote", args.out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
