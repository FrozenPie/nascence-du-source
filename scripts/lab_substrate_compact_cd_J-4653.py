"""J-4653 (docs/staged/living_substrate.md): the spring as COMPACT STORAGE (a) and as a CHANGE DETECTOR (b).
Synthetic only: numpy/scipy/sklearn, no Du store, no core import, no model call.

Pre-registered before the first run (written in this header; no tuning afterwards, failure is a result):

PART A, compactness. Reuses the v2 unplanted drifting-latent generator and edge features of lab_substrate_additive_v3.py.
  Logistic regression per arm, trained on seeds 1000..1049 (5 histories pooled), scored on seeds 0..199, recall@10.
  Weight arms use k in {1,2,3,4} of the four decayed weights (0.002,0.02,0.1,0.5); for each k the BEST subset by test
  score is reported (this favours the weights; a spring win is therefore conservative).
  Spring arms: S1 = ONE scalar (plastic shift s at the middle spring cell 0.5,0.05,2); S1best = best single s over the
  three cells; S2 = (s,c) at the middle cell; S6 = all six spring features. Mixed: W1best+S1 (2 variables).
  Pooled recall = mean over the 5 histories. Target = 0.95 * pooled recall of BASE (all 4 weights).
  A_PASS = S1 pooled >= target AND best-W1 pooled < target AND S1 shuffled across edges < target
           (one spring scalar does what one weight cannot, and it is the information, not the parameter).
  A_report = smallest k reaching target for the weight family and for the spring family.
  Control family (no bursts) is run too; non-ceiling guard: control BASE mean recall@10 < 0.95 else VOID.

PART B, change detection. One edge, T=400 steps, per-step event count Poisson(r0*mult), amplitude 1+0.1*N(0,1) per event.
  r0 = 0.1. Shift at hidden tau ~ U[150,250] (integer) multiplying the rate by K in {2,3,5} (3 shift conditions) and a
  no-shift NULL. Detectors (alarm when statistic > h, first crossing):
    SPR  : spring state s+c (plastic shift plus scar), cell (0.5,0.05,2), elastic relax 0.5, one scalar per edge
    SPRs : spring s only, same cell
    WD1  : decayed weight fast(0.1) minus slow(0.02), each multiplied by its decay (rate-normalised EWMA difference)
    WD2  : decayed weight fast(0.5) minus slow(0.02), same normalisation
    CUSUM: one-sided Poisson CUSUM on step counts, known r0, nominal alternative r1 = 2*r0 (fixed, not the true K)
  Every threshold h is calibrated on separate null seeds (1000 runs, seeds 5000+) so the false-alarm probability over the
  whole run is 5%, then FIXED. Evaluation: 400 fresh runs per shift condition and 400 null runs (seeds 0..).
  Metrics: false-alarm rate on the null (must fall in [0.02,0.09], else that detector's calibration is void),
  pre-shift false alarm rate in shift runs (scored as a miss, delay = 150), detection rate within 150 steps after tau,
  mean delay (non-detections count 150).
  B_PASS = for >= 2 of the 3 shift conditions: best spring (SPR or SPRs) mean delay <= 0.80 * min(WD1,WD2) mean delay AND
  one-sided paired Wilcoxon p < 0.01 vs the better weight difference, with null false-alarm rate within [0.02,0.09].
  Spring vs CUSUM is reported separately (CUSUM is the reference; no pass bar).
  Amendment after smoke (before any real run): statistics are ignored for t < 120 (BURN) for every detector, because the
  empty-slow-weight start-up transient, not the null noise, set the weight-difference thresholds. Applies equally to all.
  Second smoke-found fix (before any real run): the raw weight difference is negative at steady state and falls under
  a shift (stationary weight = rate/decay, slow > fast), so it was a strawman; weights are rate-normalised (x decay).
  Non-ceiling guard for B: the better weight difference must have mean delay >= 3 steps and detection rate < 0.99 at K=2.
"""
import itertools
import json
import sys
import time

import numpy as np
from scipy.stats import wilcoxon

sys.path.insert(0, __file__.rsplit("scripts", 1)[0] + "scripts")

MID = (0.5, 0.05, 2.0)
LAMBDA_E = 0.5


# ------------------------------------------------------------------ Part A
def part_a(reps, train_reps):
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    import lab_substrate_hysteresis as lab
    import lab_substrate_additive_v3 as a3
    res = {}
    for fam in ("history", "control"):
        train = a3.dataset(range(1000, 1000 + train_reps), fam)
        test = a3.dataset(range(reps), fam)

        def cols(b, s, spec):
            return np.stack([b[:, i] if kind == "w" else s[:, i] for kind, i in spec], axis=1)

        def evalspec(spec, shuffle=False, seed=11):
            rng = np.random.default_rng(seed)
            X = np.vstack([cols(b, s, spec) for sd, h, b, s, tr, inc, tie in train])
            y = np.concatenate([tr for sd, h, b, s, tr, inc, tie in train])
            sc = StandardScaler().fit(X)
            clf = LogisticRegression(C=1.0, max_iter=300).fit(sc.transform(X), y)
            per = [[] for _ in range(lab.N_HIST)]
            for sd, h, b, s, tr, inc, tie in test:
                x = cols(b, s, spec)
                if shuffle:
                    x = x[rng.permutation(x.shape[0])]
                per[h].append(lab.recall_at_k(clf.decision_function(sc.transform(x)), tr, inc, tie)[10])
            return [float(np.mean(p)) for p in per]

        # spring feature columns: 0,1 = (s,c) cell0 ; 2,3 = (s,c) MID cell ; 4,5 = (s,c) cell2
        arms = {"BASE4": evalspec([("w", i) for i in range(4)])}
        wsub = {}
        for k in (1, 2, 3):
            best = None
            for sub in itertools.combinations(range(4), k):
                r = evalspec([("w", i) for i in sub])
                if best is None or np.mean(r) > np.mean(best[1]):
                    best = (sub, r)
            wsub[k] = list(best[0])
            arms["Wbest%d" % k] = best[1]
        arms["S1"] = evalspec([("s", 2)])
        arms["S1best"] = max((evalspec([("s", i)]) for i in (0, 2, 4)), key=np.mean)
        arms["S1c_only"] = evalspec([("s", 3)])
        arms["S2"] = evalspec([("s", 2), ("s", 3)])
        arms["S6"] = evalspec([("s", i) for i in range(6)])
        arms["W1best+S1"] = evalspec([("w", wsub[1][0]), ("s", 2)])
        arms["S1_SHUF"] = evalspec([("s", 2)], shuffle=True)
        pooled = {k: float(np.mean(v)) for k, v in arms.items()}
        res[fam] = {"per_history": arms, "pooled": pooled, "best_weight_subsets": wsub}
        print(fam, {k: round(v, 4) for k, v in pooled.items()}, flush=True)
    h = res["history"]["pooled"]
    target = 0.95 * h["BASE4"]
    wk = {1: "Wbest1", 2: "Wbest2", 3: "Wbest3", 4: "BASE4"}
    w_min = next((k for k in (1, 2, 3, 4) if h[wk[k]] >= target), None)
    s_min = next((k for k, nm in ((1, "S1"), (2, "S2"), (6, "S6")) if h[nm] >= target), None)
    cb = res["control"]["pooled"]["BASE4"]
    return {"target_95pct_of_BASE4": target, "weights_min_k": w_min, "spring_min_k": s_min,
            "A_PASS": bool(h["S1"] >= target and h["Wbest1"] < target and h["S1_SHUF"] < target),
            "CONTROL_BASE_recall10": cb, "NONCEILING_pass": bool(cb < 0.95), "families": res}


# ------------------------------------------------------------------ Part B
T = 400
R0 = 0.1
WIN = 150
BURN = 120   # smoke-found harness fix: start-up transient (empty slow weight) set the weight-difference thresholds; ignore t<120 for ALL detectors
DETS = ("SPR", "SPRs", "WD1", "WD2", "CUSUM")


def gen_run(rng, K, with_shift):
    tau = int(rng.integers(150, 251)) if with_shift else None
    rate = np.full(T, R0)
    if with_shift:
        rate[tau:] = R0 * K
    n = rng.poisson(rate)
    amp = np.array([np.sum(1.0 + 0.1 * rng.standard_normal(k)) if k else 0.0 for k in n])
    return n, amp, tau


def stats_run(n, amp):
    p, rho, yy = MID
    x = s = c = 0.0
    S_s = np.zeros(T); S_sc = np.zeros(T)
    w = {0.5: 0.0, 0.1: 0.0, 0.02: 0.0}
    wd1 = np.zeros(T); wd2 = np.zeros(T)
    cus = np.zeros(T); cu = 0.0
    r1 = 2 * R0
    for t in range(T):
        x *= np.exp(-LAMBDA_E); s *= np.exp(-rho); c *= np.exp(-rho)
        for d in w:
            w[d] *= np.exp(-d)
        a = amp[t]
        if n[t]:
            room = max(yy - x, 0.0)
            g = min(a, room); over = max(a - room, 0.0)
            x += g; s += p * g; c += over
            for d in w:
                w[d] += a
        S_s[t] = s; S_sc[t] = s + c
        wd1[t] = 0.1 * w[0.1] - 0.02 * w[0.02]; wd2[t] = 0.5 * w[0.5] - 0.02 * w[0.02]
        cu = max(0.0, cu + n[t] * np.log(r1 / R0) - (r1 - R0))
        cus[t] = cu
    return {"SPR": S_sc, "SPRs": S_s, "WD1": wd1, "WD2": wd2, "CUSUM": cus}


def first_cross(stat, h):
    idx = np.nonzero(stat[BURN:] > h)[0]
    return None if len(idx) == 0 else int(idx[0]) + BURN


def part_b(n_eval, n_cal):
    cal = {d: [] for d in DETS}
    for i in range(n_cal):
        n, amp, _ = gen_run(np.random.default_rng(5000 + i), 1, False)
        st = stats_run(n, amp)
        for d in DETS:
            cal[d].append(st[d][BURN:].max())
    H = {d: float(np.quantile(cal[d], 0.95)) for d in DETS}
    fa = {d: 0 for d in DETS}
    for i in range(n_eval):
        n, amp, _ = gen_run(np.random.default_rng(i), 1, False)
        st = stats_run(n, amp)
        for d in DETS:
            fa[d] += first_cross(st[d], H[d]) is not None
    null_fa = {d: fa[d] / n_eval for d in DETS}
    cond = {}
    for K in (2, 3, 5):
        delays = {d: [] for d in DETS}; detect = {d: 0 for d in DETS}; pre = {d: 0 for d in DETS}
        for i in range(n_eval):
            n, amp, tau = gen_run(np.random.default_rng(100000 * K + i), K, True)
            st = stats_run(n, amp)
            for d in DETS:
                f = first_cross(st[d], H[d])
                if f is not None and f < tau:
                    pre[d] += 1
                    delays[d].append(WIN)
                elif f is not None and f - tau <= WIN:
                    delays[d].append(f - tau); detect[d] += 1
                else:
                    delays[d].append(WIN)
        cond[K] = {d: {"mean_delay": float(np.mean(delays[d])), "detect_rate": detect[d] / n_eval,
                       "pre_shift_false_alarm": pre[d] / n_eval} for d in DETS}
        cond[K]["_delays"] = {d: delays[d] for d in DETS}
    return H, null_fa, cond


def pw(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return 1.0 if np.allclose(a, b) else float(wilcoxon(a, b, alternative="less").pvalue)


def run(reps, train_reps, n_eval, n_cal, out):
    t0 = time.time()
    A = part_a(reps, train_reps) if reps > 0 else None
    print("part A done", round(time.time() - t0, 1), flush=True)
    H, null_fa, cond = part_b(n_eval, n_cal)
    wins = 0; rows = {}
    for K, c in cond.items():
        d = c.pop("_delays")
        wbest = "WD1" if c["WD1"]["mean_delay"] <= c["WD2"]["mean_delay"] else "WD2"
        sbest = "SPR" if c["SPR"]["mean_delay"] <= c["SPRs"]["mean_delay"] else "SPRs"
        ratio = c[sbest]["mean_delay"] / max(c[wbest]["mean_delay"], 1e-9)
        p = pw(d[sbest], d[wbest])
        ok = bool(ratio <= 0.80 and p < 0.01 and 0.02 <= null_fa[sbest] <= 0.09)
        wins += ok
        rows[K] = {"detectors": c, "best_spring": sbest, "best_weight": wbest, "delay_ratio_spring_over_weight": ratio,
                   "p_spring_faster": p, "win": ok,
                   "spring_over_cusum_ratio": c[sbest]["mean_delay"] / max(c["CUSUM"]["mean_delay"], 1e-9)}
    k2 = rows[2]["detectors"][rows[2]["best_weight"]]
    B = {"thresholds": H, "null_false_alarm": null_fa, "conditions": rows, "B_wins": wins, "B_PASS": bool(wins >= 2),
         "NONCEILING_pass": bool(k2["mean_delay"] >= 3 and k2["detect_rate"] < 0.99)}
    res = {"A": A, "B": B, "seconds": round(time.time() - t0, 1),
           "config": {"reps": reps, "train_reps": train_reps, "n_eval": n_eval, "n_cal": n_cal}}
    json.dump(res, open(out, "w", encoding="utf-8"), indent=2)
    if A:
        print("A:", {k: A[k] for k in ("target_95pct_of_BASE4", "weights_min_k", "spring_min_k", "A_PASS",
                                       "CONTROL_BASE_recall10", "NONCEILING_pass")})
    print("B null FA:", {k: round(v, 3) for k, v in null_fa.items()})
    for K, r in rows.items():
        print("B K=%d" % K, {d: (round(v["mean_delay"], 1), round(v["detect_rate"], 2)) for d, v in r["detectors"].items()},
              "ratio", round(r["delay_ratio_spring_over_weight"], 3), "p", round(r["p_spring_faster"], 4), "win", r["win"])
    print("B_PASS", B["B_PASS"], "NONCEILING_B", B["NONCEILING_pass"], "wrote", out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--train-reps", type=int, default=50)
    ap.add_argument("--n-eval", type=int, default=400)
    ap.add_argument("--n-cal", type=int, default=1000)
    ap.add_argument("--out", default="docs/lab/substrate_compact_cd_J-4653_results.json")
    a = ap.parse_args()
    run(a.reps, a.train_reps, a.n_eval, a.n_cal, a.out)
