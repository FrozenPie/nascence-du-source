"""Experiment C of docs/staged/living_substrate.md: recovery after disturbance (follow-up to F-5446 / F-5447).

Question: when a disturbance silences a large part of the network for a while, do plastic-spring features add
retrieval value ON TOP OF a multi-timescale weight baseline (the "in addition to, not replacing" framing)?

Disturbance = an OUTAGE: for a random 60% of edges (the lesioned set), every event inside the outage window is
dropped (the edge simply stops reporting). The latent strengths, truth and burstiness are the v2 ones (truth = top
11% by FINAL strength, bursts m=4, w=5 for every edge). Nothing in the generator is shaped like a spring.

Pre-registered before the first run (rules identical to scripts/lab_substrate_additive_v3.py):
  Outage windows per history h: 0:[100,200) 1:[150,300) 2:[250,400) 3:[0,200) 4:[200,350).
  CONTROL family = same data, NO outage (lesion set empty).
  Arms/features/training seeds/test seeds/metric exactly as v3 (BASE, PLUS, SHUF; recall@10).
  ADD pass: PLUS-BASE >= 0.010 with one-sided paired Wilcoxon p<0.01 AND PLUS-SHUF >= 0.010, in >= 3 of 5 histories.
  Control: PLUS-BASE < 0.010.   Non-ceiling: control BASE mean recall@10 < 0.95.
Diagnostic only: outage cost = control BASE minus history BASE (how much the outage hurts the baseline).
"""
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit("scripts", 1)[0] + "scripts")
import lab_substrate_hysteresis as lab  # noqa: E402
import lab_substrate_hysteresis_v2 as v2  # noqa: E402
import lab_substrate_additive_v3 as v3  # noqa: E402

WINDOWS = {0: (100.0, 200.0), 1: (150.0, 300.0), 2: (250.0, 400.0), 3: (0.0, 200.0), 4: (200.0, 350.0)}
LESION_FRAC = 0.60


def build_replicate_v4(seed, family):
    rng = np.random.default_rng(seed)
    m, inc = lab.make_network(rng)
    tie = rng.random(m)
    z1 = rng.standard_normal(m)
    z2 = v2.RHO * z1 + np.sqrt(1 - v2.RHO ** 2) * rng.standard_normal(m)
    truth = np.zeros(m, dtype=bool)
    truth[np.argsort(-z2)[: int(lab.FRAC_TRUE * m)]] = True
    hists, truths, noises = [], [], []
    for h in range(lab.N_HIST):
        t, mk = v2.gen_events(rng, z1, z2, 4, 5.0)
        if family == "history":
            lesion = rng.random(m) < LESION_FRAC
            a, b = WINDOWS[h]
            mk = mk & ~(lesion[:, None] & (t >= a) & (t < b))
        hists.append((t, mk)); truths.append(truth)
        noises.append(rng.standard_normal(t.shape))
    return m, inc, tie, hists, truths, noises


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--train-reps", type=int, default=50)
    ap.add_argument("--out", default="docs/lab/substrate_outage_v4_results.json")
    a = ap.parse_args()
    v2.build_replicate_v2 = build_replicate_v4      # v3.dataset resolves this at call time
    v3.run(a.reps, a.train_reps, a.out)
