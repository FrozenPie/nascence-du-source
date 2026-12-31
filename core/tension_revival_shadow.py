"""J-6709 (F-7988 item 1): SHADOW record of which archived tension a newly formed one would revive.

data/tensions_archive.jsonl had a writer (the demotion step of SubconsciousNode._apply_decay) and no reader. When a new
tension is formed, its centroid is compared with the archived centroids and the best match is logged with what a revival
would carry back (count, resolution_attempts, why it was put away). NOTHING IS REVIVED: the new tension, the active list
and the archive are not touched, no model is called, and no prompt reads the log.

Flow switch `tension_revival_shadow` (core/flow_switch.py), off by default. Fail-open: nothing here raises.
"""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path

import numpy as np

logger = logging.getLogger("nascence.tension_revival_shadow")

SWITCH = "tension_revival_shadow"
SIM_THRESHOLD = 0.70        # the same bar the live matcher in _update_tensions uses for "the same tension"
_DATA = Path(__file__).resolve().parent.parent / "data"
ARCHIVE = _DATA / "tensions_archive.jsonl"               # tests monkeypatch both
LOG = _DATA / "tension_revival_shadow.jsonl"
_cache: dict = {"sig": None, "rows": [], "mat": None}


def _unit(vec) -> np.ndarray:
    v = np.asarray(vec, dtype=np.float32)
    return v / (np.linalg.norm(v) + 1e-9)


def load_archive(path=None):
    """(rows without their centroid, matrix of unit centroids). Re-read only when the file changes."""
    path = Path(path or ARCHIVE)
    st = path.stat()
    sig = (str(path), st.st_mtime_ns, st.st_size)
    if _cache["sig"] != sig:
        rows, vecs = [], []
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                    v = r.pop("centroid", None)
                    r.pop("last_synthesis_emb", None)
                    if v:
                        vecs.append(_unit(v))
                        rows.append(r)
                except Exception:
                    continue
        _cache.update(sig=sig, rows=rows, mat=np.vstack(vecs) if vecs else None)
    return _cache["rows"], _cache["mat"]


def best_match(centroid, rows, mat, before_ts=None):
    """(row, similarity, number of rows at or above the bar), or None. `before_ts` keeps only rows archived before it."""
    if mat is None or len(centroid) != mat.shape[1]:
        return None
    sims = mat @ _unit(centroid)
    if before_ts is not None:
        sims = np.where(np.array([(r.get("_demoted_ts") or 0) < before_ts for r in rows]), sims, -1.0)
    i = int(np.argmax(sims))
    if sims[i] < SIM_THRESHOLD:
        return None
    return rows[i], float(sims[i]), int((sims >= SIM_THRESHOLD).sum())


def observe(new_t: dict) -> None:
    """Log the archived tension `new_t` would revive, if any. Reads `new_t`, never changes it."""
    try:
        from core import flow_switch
        if not flow_switch.on(SWITCH):
            return
        rows, mat = load_archive()
        hit = best_match(new_t.get("centroid") or [], rows, mat)
        if hit is None:
            return
        old, sim, n_above = hit
        shared = set(new_t.get("member_event_ids") or []) & set(old.get("member_event_ids") or [])
        row = {
            "ts": time.time(),
            "new_id": new_t.get("id"), "new_label": new_t.get("label"), "new_count": new_t.get("count"),
            "archived_id": old.get("id"), "archived_label": old.get("label"), "similarity": round(sim, 4),
            "n_above": n_above, "count": old.get("count"),
            "resolution_attempts": old.get("resolution_attempts") or [],
            "_demoted_why": old.get("_demoted_why"), "_demoted_ts": old.get("_demoted_ts"),
            "n_shared_events": len(shared),   # >0: the same events clustered again, not the concern coming back
        }
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception as e:
        logger.debug("[tension_revival_shadow] skipped: %s", e)
