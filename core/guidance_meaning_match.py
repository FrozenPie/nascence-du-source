"""Meaning-only guidance read-back match for internal cycles (J-5765, design from F-6718 / F-6850).

Today's `guidance_learning._best_belief` returns a lexical hit first (mostly one or two generic words) and, in its
embedding fallback, picks the top belief by WEIGHTED score and then thresholds that one belief's RAW cosine, so a
belief with a higher raw cosine can be skipped. This matcher uses the embedding only: keep the beliefs whose raw
cosine reaches the floor, then pick the best weighted one among them.

Calibration (J-5765, 2026-12-13, scripts/calib_J-5765_floor.py, 449 internal inputs, 120 query-belief pairs labelled by
Claude without scores, data in docs/lab/J-5765_data/floor/): no usable floor. Non-self top cosines end at 0.55 and only
4 of 60 labelled pairs clearly bear on the question, none above 0.475; at 0.45 (4% of queries) 1 of 19 labelled pairs
above the floor is clear, 11 loose, 7 unrelated. So QUERY_FLOOR stays None and the matcher stays off. Self-domain
beliefs stay excluded: their cosines run higher but their labelled hits are worse (top 40: 13 clear-or-loose against 22).

Switch `guidance_meaning_match`, OFF by default. It applies to read-back with no cognitive mode (internal cycles)
only; human cycles and the behaviour judge keep `_best_belief`. It also stays inert while QUERY_FLOOR is None: no
query-to-belief floor was found (the 0.70 belief-to-belief floor never fired on query text).
Labels for that calibration: docs/lab/J-5765_data/labels.json.
"""
from __future__ import annotations

import logging
import math

logger = logging.getLogger("nascence.guidance")

SWITCH = "guidance_meaning_match"
QUERY_FLOOR: float | None = None   # raw query-to-belief cosine; measured 2026-12-13: no floor separates, so unset


def active(mode: str | None) -> bool:
    """True when this read-back should use the meaning matcher instead of `_best_belief`. Never raises."""
    try:
        if mode is not None or QUERY_FLOOR is None:
            return False
        from core import flow_switch
        return bool(flow_switch.on(SWITCH))
    except Exception:
        return False


def attempt_meaning_match(text: str) -> "tuple[dict, float] | None":
    """(belief, raw cosine) or None. Self-domain beliefs stay excluded, as on this path today. Never raises."""
    try:
        from core import guidance_learning as gl
        elig = [b for b in gl._load_beliefs() if b.get("status") == "promoted" and b.get("domain") != "self"]
        vec = gl._safe_embed(text) if elig else None
        if vec is None or QUERY_FLOOR is None:
            return None
        best, best_score = None, 0.0
        for b in elig:
            bvec = gl._belief_vec(b)
            raw = gl._safe_cosine(vec, bvec) if bvec is not None else 0.0
            if raw < QUERY_FLOOR:
                continue
            score = raw * (1.0 + 0.15 * math.log1p(b.get("corroboration_count", 1)))
            if best is None or score > best_score:
                best, best_score = (b, raw), score
        return best
    except Exception as exc:
        logger.debug("[guidance] meaning match failed (non-fatal): %s", exc)
        return None
