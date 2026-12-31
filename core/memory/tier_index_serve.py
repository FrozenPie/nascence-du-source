"""J-6447 (D-1624, F-7664): serve retrieve()'s fast+delta recall from pool_tier_index, building _PoolRow objects
only for the winners instead of one per pool row (~79k per call).

Flag NASCENCE_TIER_INDEX_SERVE=1 (default unset = the old path). The served ids, their order and their scores are
the old path's: same tier slots and spare cascade, same J-6107 farewell skip ids, same 5-newest-episodic step.
build_pool() returns None on any failure (the loader then builds the full row list) and select() returns None on any
failure (retrieve() then materialises the rows and runs its old loop)."""
from __future__ import annotations

import logging
import os
import time
from collections.abc import Mapping

import numpy as np

logger = logging.getLogger(__name__)

ENV = "NASCENCE_TIER_INDEX_SERVE"
_cache: tuple | None = None   # (key, TierIndex, tups copy, rowids, object ids); under store._POOL_LOCK


def enabled() -> bool:
    return os.environ.get(ENV) == "1"


def _index(key, st, prev: tuple | None) -> tuple:
    """The cache entry for this pool state. The pool changes by a few rows on most calls, so arrays are carried
    over from `prev` for every row whose membership tuple is the same object at the same rowid (prev keeps its
    tuples alive, so an id cannot be reused), and only the others are read in Python (~8 ms against ~40)."""
    from . import pool_tier_index as P
    tups = list(st.tups)
    n = len(tups)
    rids = np.fromiter(st.rids, dtype=np.int64, count=n)
    ids = np.fromiter(map(id, tups), dtype=np.int64, count=n)
    if prev is None or not len(prev[3]) or not n:
        return key, P.build_index(tups, key), tups, rids, ids
    _, old, _, old_rids, old_ids = prev
    at = np.minimum(np.searchsorted(old_rids, rids), len(old_rids) - 1)
    same = (old_rids[at] == rids) & (old_ids[at] == ids)
    old_code = np.full(len(old_rids), -1, dtype=np.int8)
    for c, tier in enumerate(P._TIERS):
        old_code[old.tier_pos[tier]] = c
    ts = np.where(same, old.ts[at], 0.0)
    seed = old.seed[at] & same
    code = np.where(same, old_code[at], np.int8(0))
    fallback = P._TIERS.index("episodic")   # retrieve()'s partition fallback for an unknown layer
    for p in np.nonzero(~same)[0].tolist():
        t = tups[p]
        ts[p], seed[p] = t[3], t[4] == "seed"
        code[p] = P._TIERS.index(t[2]) if t[2] in P._TIERS else fallback
    idx = object.__new__(P.TierIndex)
    idx.key, idx.ts, idx.seed = key, ts, seed
    idx.tier_pos = {tier: np.nonzero(code == c)[0] for c, tier in enumerate(P._TIERS)}
    return key, idx, tups, rids, ids


class IndexPool:
    """Stands where retrieve() had its list of _PoolRow: same length, rows built only when asked for."""

    __slots__ = ("tups", "sims", "idx")

    def __init__(self, tups: list, sims: np.ndarray, idx):
        self.tups, self.sims, self.idx = tups, sims, idx

    def __len__(self) -> int:
        return len(self.tups)

    def row(self, p: int):
        from . import store as S
        return S._PoolRow(self.tups[p], float(self.sims[p]))

    def __iter__(self):
        return (self.row(p) for p in range(len(self.tups)))

    def by_fid_view(self) -> "Mapping":
        """fragment_id -> row, rows built on lookup (keyword_shadow's worker thread)."""
        return _ByFid(self)

    def band_counts(self, bands, now: float) -> dict:
        """r_shadow's pool_n_by_band from the timestamp array."""
        uppers = np.array([u for _, u in bands], dtype=np.float64)
        ages = np.maximum(0.0, now - self.idx.ts)
        which = np.minimum(np.searchsorted(uppers, ages, side="right"), len(bands) - 1)
        counts = np.bincount(which, minlength=len(bands))
        return {name: int(c) for (name, _), c in zip(bands, counts)}


class _ByFid(Mapping):
    def __init__(self, pool: IndexPool):
        self._pool = pool
        self._pos = {t[1]: p for p, t in enumerate(pool.tups)}

    def __getitem__(self, fid):
        return self._pool.row(self._pos[fid])

    def __iter__(self):
        return iter(self._pos)

    def __len__(self) -> int:
        return len(self._pos)

    def keys(self):
        return self._pos.keys()


def build_pool(conn, st, sims: np.ndarray, all_keys: list[str]) -> IndexPool | None:
    """Caller holds store._POOL_LOCK. `sims` is the cosine per st.tups entry, NaN = no usable embedding; those
    rows get the keyword-overlap score, as _pool_keyword_fallback gives them."""
    global _cache
    try:
        from . import store as S
        t0 = time.perf_counter()
        key = (st.epoch, st.seq, len(st.tups), st.gen)
        if _cache is None or _cache[0] != key:
            _cache = _index(key, st, _cache)
        _, idx, tups = _cache[:3]
        missing = [S._PoolRow(tups[p], float("nan")) for p in np.nonzero(np.isnan(sims))[0].tolist()]
        if missing:
            S._pool_keyword_fallback(conn, missing, all_keys)
            sims[np.isnan(sims)] = [r._sim for r in missing]
        S._ph_add("tier_index_ms", (time.perf_counter() - t0) * 1000.0)
        return IndexPool(tups, sims, idx)
    except Exception as exc:
        logger.warning("[tier-index serve] pool build failed (%s: %s); building every row this call",
                       type(exc).__name__, exc)
        return None


class Selection:
    __slots__ = ("result_rows", "probe_pool", "recent_episodic", "episodic_tier_n", "skipped")


def select(pool: IndexPool, time_bias: str, skip_ids: set | None, tier_slots: dict | None = None) -> Selection | None:
    """retrieve()'s tier loop and recency step over the index. `skip_ids` are the farewell answers to step aside."""
    try:
        from . import pool_tier_index as P, store as S
        idx, tups, sims = pool.idx, pool.tups, pool.sims
        skip_pos: set = set()
        if skip_ids:
            skip_pos = {p for p, t in enumerate(tups) if t[1] in skip_ids}
        out = Selection()
        out.skipped = [tups[p][1] for p in sorted(skip_pos)]
        out.result_rows, out.probe_pool = [], []
        ep_pos = idx.tier_pos["episodic"]
        if skip_pos:
            ep_pos = ep_pos[~np.isin(ep_pos, np.fromiter(skip_pos, dtype=np.int64))]
        out.episodic_tier_n = len(ep_pos)

        spare = 0
        for tier, n_slots in (tier_slots or S.TIER_SLOTS).items():
            n_slots += spare
            spare = 0
            keep = max(16, n_slots)
            top = P.top_by_tier(idx, sims, tier, "all" if tier == "archive" else time_bias,
                                apply_seed_weight=(tier != "archive"), top=keep + len(skip_pos))
            scored = [(s, pool.row(p)) for s, p in [x for x in top if x[1] not in skip_pos][:keep]]
            for s, r in scored[:8]:
                out.probe_pool.append((s, r["origin"], r["fragment_id"]))
            taken = scored[:n_slots]
            out.result_rows.extend(taken)
            if tier != "episodic":
                spare = n_slots - len(taken)

        seen = {r["fragment_id"] for _, r in out.result_rows}
        out.recent_episodic = []
        for p in ep_pos[np.argsort(-idx.ts[ep_pos], kind="stable")].tolist():
            if tups[p][1] not in seen:
                out.recent_episodic.append(pool.row(p))
                if len(out.recent_episodic) == 5:
                    break
        return out
    except Exception as exc:
        logger.warning("[tier-index serve] select failed (%s: %s); using the full row list this call",
                       type(exc).__name__, exc)
        return None


def recent_world(pool: IndexPool, origins, n: int = 5) -> list:
    """retrieval_probe's newest world-origin rows (same tie order as sorting the whole pool)."""
    pos = np.fromiter((p for p, t in enumerate(pool.tups) if t[4] in origins), dtype=np.int64)
    if not len(pos):
        return []
    return [pool.row(p) for p in pos[np.argsort(-pool.idx.ts[pos], kind="stable")][:n].tolist()]
