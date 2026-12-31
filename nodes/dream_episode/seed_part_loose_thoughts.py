"""Hybrid pool of loose thoughts for the collision dream (J-4980).

Sources, all from the memory store (memory_fragments), chosen by source weight and randomness:
  recent : origin inner_thought, not cold, last 3 days   (Du's own recent thoughts)
  cold   : origin inner_thought, cold = 1                (older thoughts the day did not cue)
  read   : origin gist (semantic: short summaries of what he read) and understanding_from_guidance (what he was told).
          Raw 'reading' fragments are not a source: 99.5% are over 400 characters and the rest are mid-sentence scraps
An item longer than MAX_ITEM_CHARS is EXCLUDED from the pool, never trimmed; the counts are logged. An item
naming the garden, cat, cottage, weather, clock or the spirit is excluded too (the dreamer is never given them)."""
from __future__ import annotations

import logging
import random
import re
import time

from nodes.dream_episode.seed_part_tensions import has_banned, is_summary

logger = logging.getLogger(__name__)

MAX_ITEM_CHARS = 400
MIN_ITEM_CHARS = 40
SAMPLE_PER_SOURCE = 60
SOURCE_WEIGHTS = {"recent": 0.4, "cold": 0.4, "read": 0.2}
_RECENT_DAYS = 3

_SOURCE_SQL = {
    "recent": ("SELECT content FROM memory_fragments WHERE origin='inner_thought' AND COALESCE(cold,0)=0 "
               "AND timestamp > ? ORDER BY RANDOM() LIMIT ?", "recent"),
    "cold": ("SELECT content FROM memory_fragments WHERE origin='inner_thought' AND cold=1 "
             "ORDER BY RANDOM() LIMIT ?", "cold"),
    "read": ("SELECT content FROM memory_fragments WHERE (origin='understanding_from_guidance' "
             "OR (origin='gist' AND layer='semantic')) ORDER BY RANDOM() LIMIT ?", "read"),
}
_TAG = re.compile(r"^\s*\[[^\]]{1,60}\]\s*")


def _plain(text: str) -> str:
    return _TAG.sub("", " ".join((text or "").split()))


def build_loose_pool(spirit_name: str = "", conn=None, now: "float | None" = None) -> tuple[dict, dict]:
    """-> ({source: [text, ...]}, stats). `conn` is an open sqlite connection with row access by name (tests and
    read-only measurement pass their own); default is the live memory store. Fail-open: empty pool on error."""
    pools = {k: [] for k in SOURCE_WEIGHTS}
    stats = {"sampled": 0, "too_long": 0, "too_short": 0, "banned": 0, "summary": 0, "kept": 0}
    own = None
    try:
        if conn is None:
            from core.memory.store import _connect
            own = conn = _connect()
        now = now or time.time()
        ids = None
        try:   # factory flow C-123 (lineage): also read each row's fragment id, so the dream can name its sources
            from core import flow_switch as _fs
            if _fs.on("lineage"):
                ids = {}
        except Exception:
            ids = None
        for src, (sql, _) in _SOURCE_SQL.items():
            if ids is not None:
                sql = sql.replace("SELECT content FROM", "SELECT content, fragment_id FROM", 1)
            args = (now - _RECENT_DAYS * 86400.0, SAMPLE_PER_SOURCE) if src == "recent" else (SAMPLE_PER_SOURCE,)
            seen = set()
            for r in conn.execute(sql, args).fetchall():
                raw = r["content"] if hasattr(r, "keys") else r[0]
                text = _plain(raw)
                stats["sampled"] += 1
                if len(text) > MAX_ITEM_CHARS:
                    stats["too_long"] += 1
                    continue
                if len(text) < MIN_ITEM_CHARS:
                    stats["too_short"] += 1
                    continue
                if has_banned(text, spirit_name):
                    stats["banned"] += 1
                    continue
                if is_summary(text):
                    stats["summary"] += 1
                    continue
                if text.lower() in seen:
                    continue
                seen.add(text.lower())
                pools[src].append(text)
                stats["kept"] += 1
                if ids is not None:
                    try:
                        ids[text] = r["fragment_id"] if hasattr(r, "keys") else r[1]
                    except Exception:
                        pass
        if ids:
            stats["fragment_ids"] = ids      # popped by _prepare_run; present only while `lineage` is on
    except Exception as exc:
        logger.debug("[dream-collision] loose-thought pool failed (fail-open): %r", exc)
    finally:
        if own is not None:
            try:
                own.close()
            except Exception:
                pass
    logger.info("[dream-collision] loose pool: kept %d of %d sampled (excluded %d too long, %d too short, %d naming the world, %d book summaries)",
                stats["kept"], stats["sampled"], stats["too_long"], stats["too_short"], stats["banned"], stats["summary"])
    return pools, stats


def draw_loose(pools: dict, n: int, rng: "random.Random | None" = None) -> list[str]:
    """n distinct loose thoughts: each draw picks a source by weight among non-empty ones, then an item at random.
    Items come out whole."""
    rng = rng or random.Random()
    live = {k: list(v) for k, v in pools.items() if v}
    out: list[str] = []
    while live and len(out) < n:
        keys = list(live)
        src = rng.choices(keys, weights=[SOURCE_WEIGHTS.get(k, 0.1) for k in keys])[0]
        item = live[src].pop(rng.randrange(len(live[src])))
        if not live[src]:
            del live[src]
        out.append(item)
    return out
