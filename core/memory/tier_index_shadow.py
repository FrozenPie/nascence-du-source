"""J-5234 (F-6120): shadow check of core.memory.pool_tier_index beside retrieve()'s fast+delta path.

Env flag NASCENCE_TIER_INDEX_SHADOW=1 (default unset = a dict lookup and return). Observe-only: it rebuilds, from the
index, the ordered fragment ids retrieve() would return (tier scoring, spare-slot cascade, dedupe, 5-newest-episodic
guarantee) and compares them with the ids the existing path did select. One row per compared call goes to
data/tier_index_shadow.jsonl (ids only on a mismatch, never text), at most MAX_CALLS per process. The TierIndex is
cached on store._PoolState (st.tindex), keyed by (seq, len(tups), _EMB_GEN); every rebuild clears it.
Nothing here can raise into retrieve()."""
from __future__ import annotations

import json
import logging
import os
import threading
import time
from pathlib import Path

import numpy as np

logger = logging.getLogger(__name__)

ENV = "NASCENCE_TIER_INDEX_SHADOW"
MAX_CALLS = 500
LOG_PATH = Path(__file__).parent.parent.parent / "data" / "tier_index_shadow.jsonl"
_lock = threading.Lock()
_calls = 0
_skipped = 0


def _index_for(all_rows):
    """(TierIndex, cache_hit) for the pool that served this call, or None if the cached pool has moved since."""
    from . import pool_tier_index as P, store as S
    with S._POOL_LOCK:
        st = S._POOL
        live = st.tups
        tups = list(live)
        key = (st.seq, len(tups), st.gen)
        idx = st.tindex
    if len(tups) != len(all_rows) or any(r._t is not t for r, t in zip(all_rows, tups)):
        return None
    if idx is not None and idx.key == key:
        return idx, True
    idx = P.build_index(tups, key)
    with S._POOL_LOCK:
        if S._POOL.tups is live and (S._POOL.seq, len(live), S._POOL.gen) == key:
            S._POOL.tindex = idx
    return idx, False


def shadow_ids(idx, sims, all_rows, time_bias, now=None, tier_slots=None) -> list:
    """The ordered fragment ids retrieve() builds, computed from the index (mirrors its tier loop and recency step)."""
    from . import pool_tier_index as P, store as S
    picked: list[int] = []
    spare = 0
    for tier, n_slots in (tier_slots or S.TIER_SLOTS).items():
        n_slots += spare
        spare = 0
        top = P.top_by_tier(idx, sims, tier, "all" if tier == "archive" else time_bias,
                            apply_seed_weight=(tier != "archive"), top=max(16, n_slots), now=now)[:n_slots]
        picked.extend(p for _, p in top)
        if tier != "episodic":
            spare = n_slots - len(top)
    ids = list(dict.fromkeys(all_rows[p]._t[1] for p in picked))
    seen = set(ids)
    pos = idx.tier_pos["episodic"]
    recent = []
    for p in pos[np.argsort(-idx.ts[pos], kind="stable")]:
        fid = all_rows[int(p)]._t[1]
        if fid not in seen:
            recent.append(fid)
            if len(recent) == 5:
                break
    at = min(1, len(ids))
    ids[at:at] = recent
    return ids


def observe(path_label, all_rows, unique, time_bias, tier_slots=None) -> None:
    """retrieve()'s one-line hook. `unique` is its ordered (score, row) list after the recency guarantee."""
    global _calls, _skipped
    try:
        if os.environ.get(ENV) != "1" or path_label != "fast+delta" or _calls >= MAX_CALLS:
            return
        from .tier_index_serve import IndexPool
        if isinstance(all_rows, IndexPool):   # J-6447: the index served this call; nothing to compare
            return
        from core import profile
        t0 = time.perf_counter()
        got = _index_for(all_rows)
        if got is None:
            _skipped += 1
            return
        idx, hit = got
        sims = np.fromiter((r._sim for r in all_rows), dtype=np.float64, count=len(all_rows))
        t1 = time.perf_counter()
        mine = shadow_ids(idx, sims, all_rows, time_bias, tier_slots=tier_slots)
        t2 = time.perf_counter()
        served = [row["fragment_id"] for _, row in unique]
        with _lock:
            _calls += 1
            row = {"ts": time.time(), "call": _calls, "n_pool": len(all_rows), "match": mine == served,
                   "cache_hit": hit, "prep_ms": round((t1 - t0) * 1000.0, 2),
                   "score_ms": round((t2 - t1) * 1000.0, 2), "skipped_moved": _skipped}
            if mine != served:
                row.update({"time_bias": time_bias, "served_ids": served, "index_ids": mine})
                logger.warning("[tier-index shadow] mismatch on call %d (pool %d)", _calls, len(all_rows))
            path = profile.guard_path(LOG_PATH)
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
    except Exception as exc:
        try:
            logger.debug("tier index shadow skipped (non-fatal): %s", exc)
        except Exception:
            pass
