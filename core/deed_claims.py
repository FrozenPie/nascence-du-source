"""D-1574 (founder, 2026-12-18): "I am capable at X" comes from deeds with a right or wrong answer only.

Behind flow switch `claims_from_deeds`. On: a claim exists only where core/tested_competence.py measures a domain
(drills, attempted practical tasks, a person's corrections; at least MIN_N deeds); a domain without that gets no
claim, and the text carries no score. Off: every caller keeps its old path.

Two readers: core/self_claims._capabilities() (the held self-claims) and core/identity_projection._projectable()
(the estate's competence nodes, which otherwise read "measured 38% over 12 external tests (I believe 97%)").
"""
from __future__ import annotations

import logging
from pathlib import Path

from core import flow_switch, tested_competence

logger = logging.getLogger("nascence.deed_claims")

SWITCH = "claims_from_deeds"
CAPABLE_AT = 0.70        # the same thresholds the self-rating claim used (core/self_claims._capabilities)
NOT_CAPABLE_AT = 0.30


def on() -> bool:
    return flow_switch.on(SWITCH)


def claims(data_dir: Path | None = None) -> dict:
    """{domain: first-person claim} for the measured domains that clear a threshold. Any error: {} (say nothing,
    never fall back to the self-rating)."""
    try:
        out: dict = {}
        for domain, r in sorted(tested_competence.read(data_dir).items()):
            share = r.get("share")
            if share is None:
                continue
            name = domain.replace("_", " ")
            if share >= CAPABLE_AT:
                out[domain] = f"I am capable at {name}"
            elif share <= NOT_CAPABLE_AT:
                out[domain] = f"I am not capable at {name}"
        return out
    except Exception as exc:
        logger.warning("[deed_claims] read failed, no capability claim: %r", exc)
        return {}


def competence_nodes(nodes: list, claimed: dict) -> list:
    """The estate pool with its competence nodes replaced by one node per deed claim. A replaced node keeps its
    weight at 0.5 (a share is not carried: no score reaches me). The ids differ from the seeder's, so an embedding
    or a rotation count of the old text is never reused."""
    kept = [n for n in nodes if n.get("type") != "competence"]
    return kept + [{"id": f"deed_{domain}", "type": "competence", "text": text, "weight": 0.5}
                   for domain, text in claimed.items()]
