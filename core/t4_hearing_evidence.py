"""J-5683 (J-3659 part 1, F-4279): log-only per-hearing record of the T4 evidence stage.

Append-only data/logs/t4_hearing_evidence.jsonl, two row kinds:
  "hearing"   one per hearing that reached the evidence stage: the full tension text, the hash the
              t4_crossing_evidence edge writer uses, the crossings IN THE ORDER the stage saw them (id, cosine,
              content hash), has_movement (null = the stage never returned a verdict) and the outcome.
  "probation" one when a probation opens from a hearing, joined on hearing_id.
Count hearings by kind == "hearing". Never read by Du or any prompt. Fail-open throughout.
"""
from __future__ import annotations

import hashlib
import json
import logging
import time
import uuid
from pathlib import Path

logger = logging.getLogger(__name__)

_STASH = "_hearing_evidence"
# (chain result object, hearing_id) of the latest hearing. Held beside the result, never written into it.
_last: tuple = (None, None)


def _sha(text) -> str:
    """Same hash as the edge writer's tension node id."""
    return hashlib.sha1(str(text or "").encode("utf-8", "replace")).hexdigest()[:12]


def _append(path: Path, row: dict) -> None:
    from core import profile as _prof
    p = _prof.guard_path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")


def note_crossings(trace: dict, tension_text: str, crossings) -> None:
    """Stash what the evidence stage is about to see on the chain's trace dict."""
    try:
        trace[_STASH] = {
            "tension": tension_text,
            "tension_hash": _sha(tension_text),
            "crossings": [{"event_id": eid, "cosine": round(float(sim), 4), "content_hash": _sha(content)}
                          for eid, content, sim in crossings],
        }
    except Exception as exc:
        logger.debug("[t4_hearing_evidence] stash skipped (non-fatal): %s", exc)


def write_hearing(path: Path, trace: dict, result) -> None:
    """Pop the stash (it must not enter the chain trace row), append the hearing row and remember which
    chain result it belongs to so a later probation can be joined back. A hearing that never reached the stage writes nothing."""
    global _last
    try:
        stash = trace.pop(_STASH, None)
        if stash is None:
            return
        hearing_id = uuid.uuid4().hex[:16]
        res = result if isinstance(result, dict) else None
        if res is None:
            outcome = "raised"
        else:
            outcome = "authored" if res.get("changed") else res.get("abort_reason")
        _append(path, {"kind": "hearing", "ts": time.time(), "hearing_id": hearing_id, **stash,
                       "has_movement": trace.get("has_movement"), "outcome": outcome})
        _last = (res, hearing_id)
    except Exception as exc:
        logger.debug("[t4_hearing_evidence] hearing row skipped (non-fatal): %s", exc)


def write_probation(path: Path, chain, self_image: str) -> None:
    """Link an opened probation to its hearing. chain is None on the legacy single-pass path (no hearing)."""
    try:
        result, hearing_id = _last
        if chain is None or result is not chain:
            return
        _append(path, {"kind": "probation", "ts": time.time(), "hearing_id": hearing_id,
                       "self_image_hash": _sha(self_image)})
    except Exception as exc:
        logger.debug("[t4_hearing_evidence] probation row skipped (non-fatal): %s", exc)
