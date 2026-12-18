"""lane2_surprisal_prior - SHADOW-ONLY past-outcome prior for a lane2 expectation (2026-11-21, plan tiny_bonsai_tricks_benchmark Phase 4).

What it answers: "of the earlier expectations that read most like this one, how many were judged held?" -> p_held in [0, 1],
and surprisal = -log2(max(p_outcome, 0.02)) for either outcome. A near-certain expectation (p_held >= 0.9) carries almost no
information, which is the case lane2's regexes (`_HEARD_STEADY_SOUNDS`, `_trivial_prediction_flag`) only partly cover.

Evidence (offline lab, F-5472 + correction): on 5,318 judged expectations a past-only kNN prior reached out-of-sample AUC
0.862 for 'will hold' (the existing trivial flag alone: 0.572); 879 expectations had p_held >= 0.9 (96% held), 643 of them
NOT caught by `_trivial_prediction_flag`, and those held 99%.

SHADOW ONLY: the result is logged on the tick row as `surprisal_prior` and never gates, filters or reorders anything.
Fail-open: any problem returns None and the tick is unchanged. The index is a cache file built offline by
`scripts/build_lane2_surprisal_index.py` (no embedding of history inside a tick); at tick time only the one new
expectation is embedded with the memory store's own embedder.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

_DATA = Path(__file__).resolve().parent.parent / "data"
INDEX_PATH = _DATA / "lane2_surprisal_index.npz"
K = 25
POWER = 4.0
MIN_PAST = 200          # below this many indexed outcomes the prior is not reported
_FLOOR = 0.02

_index = None           # (E float32 [n,384], y float32 [n]) or False when unavailable


def _load():
    global _index
    if _index is None:
        try:
            z = np.load(INDEX_PATH)
            E, y = z["E"].astype(np.float32), z["y"].astype(np.float32)
            _index = (E, y) if len(y) >= MIN_PAST else False
        except Exception:
            _index = False
    return _index


def prior_from_vector(v, E, y, k: int = K) -> dict:
    """Pure function (tested): kNN held-rate of vector `v` over indexed (E, y)."""
    sims = E @ v
    kk = min(k, len(sims))
    nn = np.argpartition(-sims, kk - 1)[:kk]
    w = np.clip(sims[nn], 0.0, None) ** POWER + 1e-6
    p = float((w * y[nn]).sum() / w.sum())
    return {"p_held": round(p, 3), "n_past": int(len(y)), "max_sim": round(float(sims[nn].max()), 3),
            "surprisal_if_held": round(-math.log2(max(p, _FLOOR)), 2),
            "surprisal_if_broke": round(-math.log2(max(1.0 - p, _FLOOR)), 2)}


def surprisal_prior_for(expect_next: str):
    """`surprisal_prior` field for a tick row, or None (no index, empty text, embedder unavailable, any error)."""
    try:
        text = (expect_next or "").strip()
        idx = _load()
        if not text or not idx:
            return None
        from core.memory import store as _store
        v = _store._embed(text)
        if v is None:
            return None
        v = np.asarray(v, dtype=np.float32)
        n = float(np.linalg.norm(v))
        if n == 0.0:
            return None
        return prior_from_vector(v / n, idx[0], idx[1])
    except Exception:
        return None
