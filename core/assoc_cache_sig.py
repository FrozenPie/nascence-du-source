"""Row signatures for the associative-recall embedding cache (J-5229, F-6103, D-1163 option A; restart-gated).

core/associative_recall.py::_refresh used to treat every cached embedding as final ("never changes once written").
That is false: reading repair (J-5113) and activity_memory / refinery rewrite content + embedding in place.
A signature per row (content_hash + embedding length + first 16 bytes of the embedding) is stored beside the
persisted matrix; when the DB signature differs from the stored one, _refresh re-decodes that row only.
No blob is read to compute it (SQLite length()/substr() on the blob column).

LEGACY npz (written before this change, no "sigs" array): signatures are ADOPTED as the baseline and nothing is
re-decoded, so the already-stale matrix is not silently rebuilt. D-1163 allows that rebuild only after J-5230
measures it on a copy with Du down; the rebuild is then: delete data/embedding_matrix.npz while Du is down.

DB-VERIFIED ADOPTION (J-5538, D-1276 C, default OFF): the adopted baseline hides rows that were already stale, so
signatures alone never find them. NASCENCE_ASSOC_VERIFY=shadow|1 compares VERIFY_BATCH not-yet-verified cached rows
per refresh against the DB embedding. shadow only counts would-heal rows (data/assoc_verify_shadow.jsonl); 1 also
replaces them. Rows confirmed (or healed) are remembered in the npz "ok" array, so the pass resumes after a restart.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import sqlite3
import time
from pathlib import Path

import numpy as np

logger = logging.getLogger("nascence.assoc_recall")

VERIFY_BATCH = 4000      # cached rows compared against the DB per refresh (gradual: no one-shot rebuild)
STALE_COS = 0.99         # the F-6442 criterion
_VERIFY_LOG = Path(__file__).parent.parent / "data" / "assoc_verify_shadow.jsonl"
_skip: set = set()       # this process only: stale rows already counted (shadow) or undecodable


def _sig(content_hash, n, prefix) -> str:
    return hashlib.blake2b(f"{content_hash or ''}|{n or 0}|{prefix or ''}".encode(), digest_size=16).hexdigest()


def read_signatures(conn) -> dict:
    """{fragment_id: signature} for every row with an embedding. Falls back to no content_hash on an old DB."""
    q = ("SELECT fragment_id, {h} AS h, length(embedding) AS n, hex(substr(embedding, 1, 16)) AS p "
         "FROM memory_fragments WHERE embedding IS NOT NULL")
    try:
        rows = conn.execute(q.format(h="content_hash")).fetchall()
    except sqlite3.OperationalError:
        rows = conn.execute(q.format(h="NULL")).fetchall()
    return {r["fragment_id"]: _sig(r["h"], r["n"], r["p"]) for r in rows}


def load_sigs(path) -> dict | None:
    """The persisted {id: signature}, or None for a legacy npz / missing file (-> adopt, do not re-decode)."""
    try:
        if path.exists():
            z = np.load(path, allow_pickle=False)
            if "sigs" in z.files:
                return dict(zip([str(x) for x in z["ids"]], [str(x) for x in z["sigs"]]))
    except Exception as exc:
        logger.debug("[assoc] sig load failed (treated as legacy): %s", exc)
    return None


def changed_ids(cached_ids, cached_sigs, current) -> list:
    """Cached ids whose DB signature differs from the stored one. Legacy cache (None) -> [] (adopt baseline)."""
    if cached_sigs is None:
        if cached_ids:
            logger.warning("[assoc] embedding cache has no signatures (legacy): adopting current DB signatures "
                           "as baseline, NOT re-decoding. Rebuild = delete data/embedding_matrix.npz with Du down "
                           "(after J-5230, D-1163).")
        return []
    return [f for f in cached_ids if f in current and f in cached_sigs and cached_sigs[f] != current[f]]


def split_changed(cached_M, cached_ids, changed):
    """(M, ids) without the changed rows, plus {id: (row, ...)} of the removed rows (kept in case decode fails)."""
    if not changed or cached_M is None:
        return cached_M, list(cached_ids), {}
    ch = set(changed)
    old = {f: cached_M[k] for k, f in enumerate(cached_ids) if f in ch}
    keep = [k for k, f in enumerate(cached_ids) if f not in ch]
    return (cached_M[keep] if keep else None), [cached_ids[k] for k in keep], old


def final_sigs(ids, current, cached_sigs, retained) -> list:
    """Signature list parallel to ids. A retained old row keeps its OLD signature so it is retried next refresh."""
    return [(cached_sigs or {}).get(f, current.get(f, "")) if f in retained else current.get(f, "") for f in ids]


def verify_mode() -> str:
    """"off" (default) | "shadow" | "heal", from NASCENCE_ASSOC_VERIFY."""
    v = os.environ.get("NASCENCE_ASSOC_VERIFY", "").strip().lower()
    return "heal" if v == "1" else "shadow" if v == "shadow" else "off"


def _load_verified(path) -> set:
    try:
        if path.exists():
            with np.load(path, allow_pickle=False) as z:
                if "ok" in z.files:
                    return {str(f) for f, ok in zip(z["ids"], z["ok"]) if ok}
    except Exception as exc:
        logger.debug("[assoc] verified-flag load failed (rows get re-verified): %s", exc)
    return set()


def verify_cached(M, ids, path, fresh, connect, decode):
    """Compare a batch of unverified cached rows with the DB; in heal mode rewrite the stale rows of M IN PLACE.
    `fresh` = ids decoded from the DB in this refresh (verified by construction). Returns the bool "ok" array
    parallel to ids for persisting, or None when the flag is off. Never raises."""
    mode = verify_mode()
    if mode == "off":
        return None
    verified = set()
    try:
        verified = _load_verified(path) | set(fresh)
        row = {f: k for k, f in enumerate(ids)}
        todo = [f for f in ids if f not in verified and f not in _skip][:VERIFY_BATCH]
        stale = 0
        with connect() as conn:
            for j in range(0, len(todo), 400):
                chunk = todo[j:j + 400]
                ph = ",".join("?" * len(chunk))
                for r in conn.execute(f"SELECT fragment_id, embedding FROM memory_fragments "
                                      f"WHERE fragment_id IN ({ph})", chunk).fetchall():
                    f = r["fragment_id"]
                    v = decode(r["embedding"])
                    if v is None or len(v) != M.shape[1]:
                        _skip.add(f)
                        continue
                    v = np.asarray(v, dtype=np.float32)
                    v = v / (float(np.linalg.norm(v)) or 1.0)
                    if float(v @ M[row[f]]) >= STALE_COS or not v.any():
                        verified.add(f)
                        continue
                    stale += 1
                    if mode == "heal":
                        M[row[f]] = v
                        verified.add(f)
                    else:
                        _skip.add(f)
        if todo:
            _log_verify({"ts": time.time(), "mode": mode, "checked": len(todo), "stale": stale,
                         "healed": stale if mode == "heal" else 0, "verified_total": len(verified & row.keys()),
                         "unchecked_left": sum(1 for f in ids if f not in verified and f not in _skip),
                         "rows": len(ids)})
    except Exception as exc:
        logger.warning("[assoc] cache verify failed: %s", exc)
    return np.asarray([f in verified for f in ids], dtype=bool)


def _log_verify(rec: dict) -> None:
    try:
        from core import profile
        with open(profile.guard_path(_VERIFY_LOG), "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
    except Exception as exc:
        logger.debug("[assoc] verify log failed: %s", exc)
