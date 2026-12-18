"""J-5161 (F-5989): per-tier index arrays for the recall pool, so partitioning and scoring are numpy gathers.

ADDITIVE and NOT WIRED into retrieve(): retrieve() does not import this module yet. Today the fast+delta path
builds one _PoolRow per pool row (~18 ms at 69k rows), partitions them by tier in a Python loop (~19 ms) and
scores each tier with np.fromiter plus a per-row seed loop (~58 ms). This module keeps the tier ids, timestamps
and seed flags as arrays built ONCE per membership state (keyed by the pool change-log position), and
`top_by_tier` returns the same top-k (score, pool position) pairs as store._score_tier_vec, in the same order,
so a caller only has to build _PoolRow objects for the few winners.

Pure functions over arrays, no SQL, no model, no file I/O. Equivalence with _score_tier_vec is checked offline by
scripts/_test_J5161_pool_tier_index.py."""
from __future__ import annotations

import time
from typing import Literal

import numpy as np

_TIERS = ("archive", "semantic", "episodic", "working")


class TierIndex:
    """Arrays parallel to the pool membership tuples (rowid, fragment_id, layer, timestamp, origin, has_emb)."""
    __slots__ = ("key", "ts", "seed", "tier_pos")

    def __init__(self, tups: list, key=None):
        n = len(tups)
        self.key = key
        self.ts = np.fromiter((t[3] for t in tups), dtype=np.float64, count=n)
        self.seed = np.fromiter((t[4] == "seed" for t in tups), dtype=bool, count=n)
        layer = [t[2] if t[2] in _TIERS else "episodic" for t in tups]   # same fallback as retrieve()'s partition
        arr = np.array(layer, dtype=object) if n else np.array([], dtype=object)
        self.tier_pos = {k: np.nonzero(arr == k)[0] for k in _TIERS}


def build_index(tups: list, key=None) -> TierIndex:
    return TierIndex(tups, key)


def top_by_tier(idx: TierIndex, sims: np.ndarray, tier: str,
                time_bias: Literal["recent", "distant", "all"], apply_seed_weight: bool = True,
                top: int = 16, now: float | None = None) -> list[tuple[float, int]]:
    """Same maths and tie order as store._score_tier_vec; returns (score, pool position) pairs, best first."""
    from core.memory import store as _s
    pos = idx.tier_pos[tier]
    if len(pos) == 0:
        return []
    now = time.time() if now is None else now
    ts = idx.ts[pos]
    age_days = (now - ts) / 86400.0
    if time_bias == "recent":
        recency = 1.0 + 0.2 * np.maximum(0.0, 1.0 - age_days / 7.0)
    elif time_bias == "distant":
        recency = 1.0 + 0.1 * np.minimum(age_days / 7.0, 1.0)
    else:
        recency = np.ones(len(pos), dtype=np.float64)
    score = np.asarray(sims, dtype=np.float64)[pos] * recency
    if apply_seed_weight:
        m = idx.seed[pos]
        if m.any():
            drop = (_s._SEED_WEIGHT_START - _s._SEED_WEIGHT_FLOOR) / _s._SEED_DECAY_DAYS * np.minimum(age_days[m], _s._SEED_DECAY_DAYS)
            score[m] *= (_s._SEED_WEIGHT_START - drop)
    order = np.argsort(-score, kind="stable")[:top]
    return [(float(score[i]), int(pos[i])) for i in order]
