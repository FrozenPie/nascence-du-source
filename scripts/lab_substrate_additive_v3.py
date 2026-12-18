"""Experiment A3 of docs/staged/living_substrate.md: is spring state ADDITIVE to weights?  (founder, 2026-11-21:
"in addition to sometimes, not replacing"; follow-up to F-5446 where the spring did not REPLACE a tuned weight.)

Question: given a strong multi-timescale weight baseline, does adding plastic-spring features (plastic shift s,
scar c, at three spring settings) improve held-out retrieval?  Same unplanted v2 data generator, same metric.

Pre-registered before the first run:
  Arms (logistic regression on per-edge features, trained on tuning seeds 1000..1049, all 5 histories pooled,
  evaluated on fresh seeds 0..199, scored by recall@10 per history):
    BASE  = log1p of decayed weights at 4 decay rates (0.002, 0.02, 0.1, 0.5)          [multi-timescale weights]
    PLUS  = BASE + spring features: s and c at spring cells (0.2,0.01,1) (0.5,0.05,2) (1.0,0.002,4)
    SHUF  = BASE + the same spring features shuffled ACROSS edges within each replicate (information null)
  ADD pass:  PLUS - BASE >= 0.010 recall@10 and one-sided paired Wilcoxon p < 0.01 in >= 3 of 5 histories,
             AND PLUS - SHUF >= 0.010 in the same histories (the gain must come from spring information,
             not from extra parameters).
  Control family (no bursts): PLUS - BASE must be < 0.010 (spring has nothing to add when no bursts exist).
  Non-ceiling guard: control BASE mean recall@10 < 0.95.
No tuning sweep is used; every setting above is fixed here.
"""
import json
import sys
import time

import numpy as np
from scipy.stats import wilcoxon
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, __file__.rsplit("scripts", 1)[0] + "scripts")
import lab_substrate_hysteresis as lab  # noqa: E402
import lab_substrate_hysteresis_v2 as v2  # noqa: E402

W_DECAYS = [(0.002,), (0.02,), (0.1,), (0.5,)]
P_SET = [(0.2, 0.01, 1.0), (0.5, 0.05, 2.0), (1.0, 0.002, 4.0)]


def edge_features(t, mk, nz):
    o = lab.run_arms(t, mk, nz, W_DECAYS, [(0.02, 2.0)], P_SET, with_e=False)
    base = np.stack([np.log1p(np.maximum(o["W"][c], 0)) for c in W_DECAYS], axis=1)
    spr = []
    for c in P_SET:
        s_, c_ = o["_S_parts"][c]
        spr += [s_, c_]
    return base, np.stack(spr, axis=1)


def dataset(seeds, family, shuffle_rng=None):
    rows = []
    for sd in seeds:
        m, inc, tie, hists, truths, noises = v2.build_replicate_v2(sd, family)
        for h, ((t, mk), tr, nz) in enumerate(zip(hists, truths, noises)):
            b, s = edge_features(t, mk, nz)
            rows.append((sd, h, b, s, tr, inc, tie))
    return rows


def fit(rows, use_spring, shuffle=False, rng=None):
    X, y = [], []
    for sd, h, b, s, tr, inc, tie in rows:
        sp = s
        if shuffle:
            sp = s[rng.permutation(s.shape[0])]
        X.append(np.hstack([b, sp]) if use_spring else b)
        y.append(tr)
    X, y = np.vstack(X), np.concatenate(y)
    sc = StandardScaler().fit(X)
    clf = LogisticRegression(C=1.0, max_iter=300).fit(sc.transform(X), y)
    return sc, clf


def score(model, b, s, use_spring, shuffle=False, rng=None):
    sc, clf = model
    sp = s[rng.permutation(s.shape[0])] if shuffle else s
    X = np.hstack([b, sp]) if use_spring else b
    return clf.decision_function(sc.transform(X))


def evaluate(rows, models, rng):
    res = {a: {h: [] for h in range(lab.N_HIST)} for a in ("BASE", "PLUS", "SHUF")}
    for sd, h, b, s, tr, inc, tie in rows:
        res["BASE"][h].append(lab.recall_at_k(score(models["BASE"], b, s, False), tr, inc, tie)[10])
        res["PLUS"][h].append(lab.recall_at_k(score(models["PLUS"], b, s, True), tr, inc, tie)[10])
        res["SHUF"][h].append(lab.recall_at_k(score(models["SHUF"], b, s, True, True, rng), tr, inc, tie)[10])
    return res


def pw(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return 1.0 if np.allclose(a, b) else float(wilcoxon(a, b, alternative="greater").pvalue)


def run(reps=200, train_reps=50, out="docs/lab/substrate_additive_v3_results.json"):
    t0 = time.time()
    rng = np.random.default_rng(7)
    out_s = {}
    for fam in ("history", "control"):
        train = dataset(range(1000, 1000 + train_reps), fam)
        models = {"BASE": fit(train, False), "PLUS": fit(train, True), "SHUF": fit(train, True, True, rng)}
        test = dataset(range(reps), fam)
        res = evaluate(test, models, rng)
        per = []
        for h in range(lab.N_HIST):
            B, P, S = (np.array(res[a][h]) for a in ("BASE", "PLUS", "SHUF"))
            per.append({"history": h, "BASE": float(B.mean()), "PLUS": float(P.mean()), "SHUF": float(S.mean()),
                        "PLUS_minus_BASE": float((P - B).mean()), "p_PLUS_gt_BASE": pw(P, B),
                        "PLUS_minus_SHUF": float((P - S).mean()), "p_PLUS_gt_SHUF": pw(P, S)})
        out_s[fam] = per
    wins = sum(1 for r in out_s["history"] if r["PLUS_minus_BASE"] >= 0.01 and r["p_PLUS_gt_BASE"] < 0.01
               and r["PLUS_minus_SHUF"] >= 0.01)
    ctrl_max = max(r["PLUS_minus_BASE"] for r in out_s["control"])
    ctrl_base = float(np.mean([r["BASE"] for r in out_s["control"]]))
    s = {"history": out_s["history"], "control": out_s["control"], "ADD_histories_won": wins,
         "ADD_pass": bool(wins >= 3), "CONTROL_max_PLUS_minus_BASE": ctrl_max,
         "CONTROL_pass": bool(ctrl_max < 0.01), "CONTROL_BASE_mean": ctrl_base,
         "NONCEILING_pass": bool(ctrl_base < 0.95), "seconds": round(time.time() - t0, 1)}
    s["VERDICT"] = "YES" if s["ADD_pass"] and s["CONTROL_pass"] and s["NONCEILING_pass"] else "NO / VOID (see which)"
    json.dump(s, open(out, "w", encoding="utf-8"), indent=2)
    for k in ("ADD_histories_won", "ADD_pass", "CONTROL_max_PLUS_minus_BASE", "CONTROL_pass", "CONTROL_BASE_mean",
              "NONCEILING_pass", "VERDICT", "seconds"):
        print(k, s[k])
    for r in s["history"]:
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    print("wrote", out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--train-reps", type=int, default=50)
    ap.add_argument("--out", default="docs/lab/substrate_additive_v3_results.json")
    a = ap.parse_args()
    run(a.reps, a.train_reps, a.out)
