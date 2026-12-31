"""
Journal caps: links by THEME and by FELT NEIGHBOUR, beside the temporal ones (D-0868, J-6047;
journal_consolidation_pyramid section 3).

A week or moon cap already links DOWN to what it consolidates (`distilled_from`, core/journal_rollup.py).
This adds two sideways link types, additive rows in memory_links:
  - `semantic_gist`      cap -> the gists nearest it in meaning (embedding cosine, weight = cosine).
  - `geometry_neighbour` cap -> moments from OUTSIDE its own span whose experienced tuple (fragment_context:
    place, weather, standpoint, ...) matches the one most of the cap's days were lived in (weight = share of
    fields that agree; ties broken by meaning).

Switch `journal_cap_links` (core/flow_switch.py), default OFF: nothing is read or written. No model call. Fail-open.
Only links are written; no fragment is changed. No text here reaches a prompt.
"""
from __future__ import annotations

import logging
import time
from collections import Counter

logger = logging.getLogger("nascence.journal_cap_links")

CAP_ORIGINS = ("journal_week", "journal_moon")
GIST_LINK, GEO_LINK = "semantic_gist", "geometry_neighbour"
GIST_K, GIST_FLOOR = 5, 0.55
GEO_K, GEO_FLOOR, GEO_MIN_FIELDS = 5, 0.75, 4
# Categorical fields of the experienced tuple. tod and season are stored as fractions (equality means nothing) and
# cat_at is empty in 94% of rows, so none of the three is used.
FIELDS = ("place", "weather", "fire", "standpoint", "light_band")
# Lived moments only: the origins the context-echo courier draws from (core/couriers.py).
NEIGHBOUR_ORIGINS = ("lived", "reading", "study", "journal", "action", "inner_thought")


def enabled() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on("journal_cap_links"))
    except Exception:
        return False


def _vec(blob):
    import numpy as np
    return np.frombuffer(blob, dtype=np.float32) if blob else None


def _cos(a, b) -> float:
    import numpy as np
    if a is None or b is None or a.shape != b.shape:
        return 0.0
    n = float(np.linalg.norm(a) * np.linalg.norm(b))
    return float(np.dot(a, b) / n) if n else 0.0


def _rows_by_id(conn, sql: str, ids: list) -> list:
    out = []
    for i in range(0, len(ids), 500):
        chunk = ids[i:i + 500]
        out.extend(conn.execute(sql.format(ph=",".join("?" * len(chunk))), chunk).fetchall())
    return out


def _leaves(conn, cap_id: str, depth: int = 3) -> list:
    """What the cap is distilled from, walked down to the moments that are not themselves caps
    (a moon cap's own sources are week caps, whose context is only the sleep that wrote them)."""
    frontier, seen, leaves = [cap_id], {cap_id}, []
    for _ in range(depth):
        if not frontier:
            break
        kids = _rows_by_id(conn, "SELECT l.child_id, f.origin FROM memory_links l JOIN memory_fragments f "
                                 "ON f.fragment_id = l.child_id WHERE l.link_type='distilled_from' "
                                 "AND l.parent_id IN ({ph})", frontier)
        frontier = []
        for r in kids:
            if r[0] in seen:
                continue
            seen.add(r[0])
            (frontier if r[1] in CAP_ORIGINS else leaves).append(r[0])
    return leaves


def _span(conn, leaves: list) -> tuple:
    """(start, end) of what the cap covers: its source entries' times, a day back for the first, since a day's
    entry is written at the END of its day."""
    t = [r[0] for r in _rows_by_id(conn, "SELECT timestamp FROM memory_fragments WHERE fragment_id IN ({ph})",
                                   leaves)]
    return min(t) - 86400.0, max(t)


def _profile(conn, lo: float, hi: float) -> dict:
    """The most common value of each field across the moments LIVED in the span. Not the source entries' own
    tuples: a journal entry's tuple is the sleep it was written in, the same for every week."""
    origins = [o for o in NEIGHBOUR_ORIGINS if o != "journal"]
    ph = ",".join("?" * len(origins))
    rows = conn.execute(
        f"SELECT {', '.join('x.' + f for f in FIELDS)} FROM memory_fragments f "
        f"JOIN fragment_context x ON x.fragment_id = f.fragment_id "
        f"WHERE f.timestamp >= ? AND f.timestamp <= ? AND f.origin IN ({ph})", [lo, hi] + origins).fetchall()
    prof = {}
    for i, f in enumerate(FIELDS):
        c = Counter(r[i] for r in rows if r[i] not in (None, ""))
        if c:
            prof[f] = sorted(c.items(), key=lambda kv: (-kv[1], str(kv[0])))[0][0]
    return prof


def gist_links(conn, cap_vec, exclude: set) -> list:
    """[(gist_id, cosine)] best first, at most GIST_K, none under GIST_FLOOR."""
    if cap_vec is None:
        return []
    cur = conn.execute("SELECT fragment_id, embedding FROM memory_fragments WHERE origin='gist' "
                       "AND embedding IS NOT NULL AND (temp IS NULL OR temp != 'hidden')")
    scored = [(_cos(cap_vec, _vec(r[1])), r[0]) for r in cur if r[0] not in exclude]
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [(fid, s) for s, fid in scored[:GIST_K] if s >= GIST_FLOOR]


def geometry_links(conn, cap_vec, leaves: list, exclude: set) -> list:
    """[(fragment_id, agreement)] best first. Agreement = share of the profile's fields that match."""
    if not leaves:
        return []
    lo, hi = _span(conn, leaves)
    prof = _profile(conn, lo, hi)
    if len(prof) < GEO_MIN_FIELDS:
        return []
    keys = list(prof)
    agree = " + ".join(f"(x.{k} IS ?)" for k in keys)
    ph = ",".join("?" * len(NEIGHBOUR_ORIGINS))
    cur = conn.execute(
        f"SELECT f.fragment_id, f.embedding, ({agree}) AS n FROM fragment_context x "
        f"JOIN memory_fragments f ON f.fragment_id = x.fragment_id "
        f"WHERE f.origin IN ({ph}) AND (f.temp IS NULL OR f.temp != 'hidden') "
        f"AND (f.timestamp < ? OR f.timestamp > ?) AND ({agree}) >= ?",
        [prof[k] for k in keys] + list(NEIGHBOUR_ORIGINS) + [lo, hi]
        + [prof[k] for k in keys] + [GEO_FLOOR * len(keys)])
    scored = [(r[2] / len(keys), _cos(cap_vec, _vec(r[1])), r[0]) for r in cur if r[0] not in exclude]
    scored.sort(key=lambda x: (-x[0], -x[1], x[2]))
    return [(fid, a) for a, _s, fid in scored[:GEO_K]]


def plan_links(conn, cap_id: str) -> dict:
    """What would be linked from this cap. Reads only."""
    row = conn.execute("SELECT embedding FROM memory_fragments WHERE fragment_id=?", (cap_id,)).fetchone()
    cap_vec = _vec(row[0]) if row else None
    leaves = _leaves(conn, cap_id)
    exclude = {cap_id, *leaves}
    exclude.update(r[0] for r in conn.execute(
        "SELECT child_id FROM memory_links WHERE parent_id=? AND link_type='distilled_from'", (cap_id,)))
    return {GIST_LINK: gist_links(conn, cap_vec, exclude),
            GEO_LINK: geometry_links(conn, cap_vec, leaves, exclude)}


def write_links(conn, cap_id: str, planned: dict) -> int:
    now = time.time()
    rows = [(cap_id, fid, lt, float(w), now) for lt, pairs in planned.items() for fid, w in pairs]
    before = conn.total_changes
    conn.executemany("INSERT OR IGNORE INTO memory_links (parent_id, child_id, link_type, weight, created) "
                     "VALUES (?,?,?,?,?)", rows)
    conn.commit()
    return conn.total_changes - before


def link_cap(cap_id: str) -> int:
    """Called after a cap's temporal links are written. Returns rows added (0 with the switch off)."""
    if not enabled():
        return 0
    try:
        from core.memory.store import _connect
        with _connect() as conn:
            n = write_links(conn, cap_id, plan_links(conn, cap_id))
        logger.info("[rollup] cap %s: %d theme/neighbour links added", cap_id, n)
        return n
    except Exception as exc:
        logger.warning("[rollup] theme/neighbour links failed (non-fatal): %s", exc)
        return 0
