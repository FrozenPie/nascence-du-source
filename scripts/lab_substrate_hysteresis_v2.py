"""Experiment A, harder lab (v2) of docs/staged/living_substrate.md. Follow-up to F-5361.

v1 planted the signal (spaced = true, burst = decoy) that the spring's saturation detects by construction, and its
control sat at ceiling. v2 plants NO mechanism-shaped signal:

  * every edge has a latent strength z (log scale) that DRIFTS between two epochs (rho = 0.5); truth = top 11% by
    FINAL strength. Events arrive as a point process whose rate follows the strength of the current epoch.
  * burstiness is a property of the arrival process of EVERY edge (each parent event spawns a random number of
    children inside a short window), independent of truth. Total expected event count per edge is unchanged by
    bursting; bursts only add variance. Nothing says "spaced = real".
  * retrieval is genuinely noisy, so no arm should reach ceiling. CONTROL family = same drifting latent, burstiness
    OFF (plain Poisson arrivals); the spring has nothing to exploit there and must not beat the weight.

Pre-registered, fixed before the first v2 run (thresholds identical to v1; arms, tuning grids, seeds, metric reused
unchanged from scripts/lab_substrate_hysteresis.py):
  T0, T1, T2 as in v1.  CONTROL: best-P minus best-W < 0.03 on the control family.
  NEW guard NONCEILING: mean best-W recall@10 on the control family must be < 0.95, else the control is vacuous
  again and the whole run is void.
  Diagnostic (not a test): P vs Wsat, S vs W.
History family burst settings per history h: (mean extra events per parent m, window w):
  0:(2,2) 1:(4,5) 2:(8,5) 3:(8,20) 4:(4,20).   Control: m = 0 for all five histories.
"""
import json
import sys
import time

import numpy as np

sys.path.insert(0, __file__.rsplit("scripts", 1)[0] + "scripts")
import lab_substrate_hysteresis as lab  # noqa: E402

EPOCH = lab.T_TOTAL / 2
R0 = 1.2            # revised from 4.0 after smoke hit control ceiling (W recall@10 0.98)
SIGMA_Z = 0.6
RHO = 0.5
BURSTS = {0: (2, 2.0), 1: (4, 5.0), 2: (8, 5.0), 3: (8, 20.0), 4: (4, 20.0)}


def pad_from_arrays(eid, t, m):
    order = np.lexsort((t, eid))
    eid, t = eid[order], t[order]
    counts = np.bincount(eid, minlength=m)
    L = max(int(counts.max()), 1)
    starts = np.cumsum(counts) - counts
    rank = np.arange(eid.size) - starts[eid]
    times = np.zeros((m, L))
    mask = np.zeros((m, L), dtype=bool)
    times[eid, rank] = t
    mask[eid, rank] = True
    return times, mask


def gen_events(rng, z1, z2, m_extra, window):
    m = z1.size
    ids, ts = [], []
    for z, lo in ((z1, 0.0), (z2, EPOCH)):
        rate = R0 * np.exp(SIGMA_Z * z) / (1.0 + m_extra)          # parent rate keeps total count unbiased
        n = rng.poisson(rate)
        e = np.repeat(np.arange(m), n)
        tp = lo + rng.random(e.size) * EPOCH
        ids.append(e); ts.append(tp)
        if m_extra > 0 and e.size:
            kids = rng.geometric(1.0 / (1.0 + m_extra), size=e.size) - 1
            ce = np.repeat(e, kids)
            ct = np.repeat(tp, kids) + rng.random(ce.size) * window
            ids.append(ce); ts.append(np.minimum(ct, lab.T_TOTAL - 1e-6))
    eid, t = np.concatenate(ids), np.concatenate(ts)
    if eid.size == 0:
        eid, t = np.array([0]), np.array([0.0])
    return pad_from_arrays(eid.astype(np.int64), t, m)


def build_replicate_v2(seed, family):
    rng = np.random.default_rng(seed)
    m, inc = lab.make_network(rng)
    tie = rng.random(m)
    z1 = rng.standard_normal(m)
    z2 = RHO * z1 + np.sqrt(1 - RHO ** 2) * rng.standard_normal(m)
    truth = np.zeros(m, dtype=bool)
    truth[np.argsort(-z2)[: int(lab.FRAC_TRUE * m)]] = True
    hists, truths, noises = [], [], []
    for h in range(lab.N_HIST):
        m_extra, w = BURSTS[h] if family == "history" else (0, 1.0)
        t, mk = gen_events(rng, z1, z2, m_extra, w)
        hists.append((t, mk)); truths.append(truth)
        noises.append(rng.standard_normal(t.shape))
    return m, inc, tie, hists, truths, noises


def main(reps=200, tune_reps=30, out="docs/lab/substrate_hysteresis_v2_results.json"):
    lab.build_replicate = build_replicate_v2        # tune()/confirm() resolve this global at call time
    t0 = time.time()
    tune_seeds = list(range(1000, 1000 + tune_reps))
    conf_seeds = list(range(reps))
    ch = lab.tune("history", tune_seeds)
    cc = lab.tune("control", tune_seeds)
    print("tuned (history):", {k: (v[0], round(v[1], 3)) for k, v in ch.items()}, flush=True)
    hr = lab.confirm("history", conf_seeds, ch)
    cr = lab.confirm("control", conf_seeds, cc)
    s = lab.summarise(hr, cr, ch, cc)
    s["CONTROL_mean_W_recall10"] = float(np.mean([c["W"] for c in s["CONTROL_per_history"]]))
    s["NONCEILING_pass"] = bool(s["CONTROL_mean_W_recall10"] < 0.95)
    s["VERDICT"] = ("YES" if s["T0_pass"] and s["T1_pass"] and s["T2_pass"] and s["CONTROL_pass"]
                    and s["NONCEILING_pass"] else "NO / VOID (see which test failed)")
    s["seconds"] = round(time.time() - t0, 1)
    s["config"] = {"reps": reps, "tune_reps": tune_reps, "R0": R0, "sigma_z": SIGMA_Z, "rho": RHO, "bursts": BURSTS}
    with open(out, "w", encoding="utf-8") as f:
        json.dump(s, f, indent=2)
    keys = ("T0_pass", "T1_pass", "T1_p", "T2_pass", "T2_histories_won", "CONTROL_pass", "CONTROL_max_P_minus_W",
            "CONTROL_mean_W_recall10", "NONCEILING_pass", "VERDICT", "seconds")
    print(json.dumps({k: s[k] for k in keys}, indent=2))
    for row in s["T2_per_history"]:
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()})
    print("wrote", out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--tune-reps", type=int, default=30)
    ap.add_argument("--out", default="docs/lab/substrate_hysteresis_v2_results.json")
    a = ap.parse_args()
    main(a.reps, a.tune_reps, a.out)
