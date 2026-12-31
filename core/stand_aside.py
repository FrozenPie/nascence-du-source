"""J-6202 / D-1507 (a), Travis 2026-12-14: make the commitment HOLD measure readable. No new HOLD part.

Stands stopped retiring after 11-21 (2 -> 214 active, F-6986), so "reaffirmed" measured the size of the list: any
new statement with cosine >= 0.45 to ANY held stand counted. Two things, both used only by the commitment scan:

  set_aside_stale  a stand not taken or re-taken for STALE_STAND_SCANS scans leaves the active list. It is NOT a drop:
                   no 'dissolved' or 'achieved' row, no satisfaction, no sit. The whole stand is kept in
                   commitment_set_aside.jsonl (beside the active file) and the ledger gets a 'set_aside' row.
  retake_match     the stricter reaffirm match: the closest held stand at cosine >= REAFFIRM_MIN_COSINE (word overlap
                   only when no cosine can be computed). The caller also asks for a verbatim span (switch stand_span).

The clock is scans, not wall time (founder, 2026-11-06, F-4065), so downtime cannot age a stand.
The two numbers are Claude's choice; the ruling named none. 0.75: in the 12-07 week's reaffirm rows the pairs at
0.77 and above read as the same stand and most at 0.56-0.69 did not (few rows above 0.65 short of exact repeats).
1000 scans is about one day of Du running at the median 87 s per scan.
"""
from __future__ import annotations

import json
import logging

logger = logging.getLogger("nascence.commitment")

STALE_STAND_SET_ASIDE_ON = True      # False = nothing is ever set aside
STALE_STAND_SCANS = 1000             # scans since the stand was formed or last re-taken
REAFFIRM_MIN_COSINE = 0.75           # was 0.45
REAFFIRM_MIN_JACCARD = 0.5           # fallback without embeddings, unchanged


def idle_scans(stand: dict) -> int:
    """Scans since the stand was formed or last re-taken. A row with no `retaken_scans` counts from formation: the
    reaffirms logged before this were the loose match."""
    return int(stand.get("scans", 0) or 0) - int(stand.get("retaken_scans", 0) or 0)


def set_aside_stale(active: list, cycle_id: str, now: float) -> list:
    """The active list without its stale stands. A stand leaves only once its row is safely written to the side file.
    Never raises; on any failure the stand stays."""
    if not STALE_STAND_SET_ASIDE_ON:
        return active
    try:
        from core import commitment_ledger as cl
        from core import profile
        stale = [c for c in active if idle_scans(c) >= STALE_STAND_SCANS]
        if not stale:
            return active
        path = profile.guard_path(cl._ACTIVE.with_name("commitment_set_aside.jsonl"))
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write("".join(json.dumps({"set_aside_ts": now, "set_aside_cycle": cycle_id, **c},
                                       ensure_ascii=False) + "\n" for c in stale))
        for c in stale:
            cl._log_event({"event": "set_aside", "ts": now, "cycle_id": cycle_id, "id": c.get("id"),
                           "statement": c.get("statement"), "idle_scans": idle_scans(c),
                           "lifespan_scans": c.get("scans", 0), "reaffirmed": int(c.get("reaffirmed", 0) or 0)})
        logger.info("[commitment] set aside %d stale stand(s) (not re-taken in %d scans)", len(stale), STALE_STAND_SCANS)
        gone = {id(c) for c in stale}
        return [c for c in active if id(c) not in gone]
    except Exception as exc:
        logger.debug("[commitment] set-aside failed (stands kept, non-fatal): %s", exc)
        return active


def retake_match(new_stmt: str, active: list, embed) -> tuple | None:
    """(stand, sim_kind, sim, sim_cosine or None) for the held stand `new_stmt` re-takes, or None. A cosine match
    beats a word-overlap one; among equals the closest wins. `embed` may be None or fail."""
    def _vec(text):
        try:
            return embed(text) if embed else None
        except Exception:
            return None

    def _words(text):
        return {x for x in str(text or "").lower().split() if len(x) > 3}

    new_vec, new_words = _vec(new_stmt), _words(new_stmt)
    best, best_key = None, None
    for c in active:
        cos = None
        cv = _vec(c.get("statement", "")) if new_vec is not None else None
        if cv is not None:
            try:
                dot = sum(a * b for a, b in zip(new_vec, cv))
                na = sum(a * a for a in new_vec) ** 0.5 or 1.0
                nb = sum(b * b for b in cv) ** 0.5 or 1.0
                cos = float(dot / (na * nb))
            except Exception:
                cos = None
        if cos is not None:
            if cos < REAFFIRM_MIN_COSINE:
                continue
            kind, sim = "cosine", cos
        else:
            words = _words(c.get("statement", ""))
            if not (words and new_words):
                continue
            sim = len(words & new_words) / max(1, len(words | new_words))
            if sim < REAFFIRM_MIN_JACCARD:
                continue
            kind = "jaccard"
        key = (kind == "cosine", sim)
        if best_key is None or key > best_key:
            best, best_key = (c, kind, sim, cos), key
    return best
