"""M2 shadow-row extra fields (J-5210, D-1146, F-6059). Additive, shadow-only, fail-open.

`associative_recall.shadow_compare` logged no seed ids, seed scores or importance, so a replay of a row could
not reproduce the trail (docs/lab/J-5200_memory_links_replay_REPORT.md: <=7% of top-6). This module computes
those fields for the row. It never changes the trail, makes no model call and writes nothing itself: it returns a
dict that shadow_compare merges into the row it already writes. Any failure returns {} (the row is then exactly
what it was before). Ids are stored whole; this is a log row, not a prompt.
"""
from __future__ import annotations

import logging

import numpy as np

logger = logging.getLogger(__name__)


def seed_fields(qv, trail: list[dict], mode_trails: dict | None = None) -> dict:
    """Return {"seeds": [...], "trail_ids": [...], "mode_trail_ids": {mode: [...]}} or {} on any failure.

    Each seed: {"id", "seed_score", "importance", "sim"}; seeds are chosen exactly as `recall_trail` chooses
    them (recency on, same walled mask, same self-gist damping), read from the same cached matrix.
    """
    try:
        from core import associative_recall as ar
        out: dict = {"trail_ids": [t["fragment_id"] for t in (trail or [])]}
        if mode_trails:
            out["mode_trail_ids"] = {m: [t["fragment_id"] for t in (tr or [])] for m, tr in mode_trails.items()}
        try:
            c = ar._matrix()
            M = c["M"]
            q = np.asarray(qv, dtype=np.float32)
            n = float(np.linalg.norm(q))
            if M is not None and n > 0:
                q = q / n
                sims = M @ q
                imp, age, walled = c["imp"], c["age"], c["walled"]
                rec_w = 1.0 + 0.2 * np.clip(1.0 - age / 7.0, 0.0, 1.0)
                score = np.where(walled, -1.0, sims * (0.4 + 0.6 * imp) * rec_w)
                sg = c.get("self_gist")
                if sg is not None and ar.SELF_GIST_SEED_WEIGHT != 1.0 and len(sg) == len(score):
                    score = np.where(sg & (score > 0), score * ar.SELF_GIST_SEED_WEIGHT, score)
                idx = [int(i) for i in np.argsort(-score)[:ar.N_SEEDS] if score[i] > 0]
                out["seeds"] = [{"id": c["ids"][i], "seed_score": round(float(score[i]), 5),
                                 "importance": round(float(imp[i]), 4), "sim": round(float(sims[i]), 5)}
                                for i in idx]
        except Exception as exc:
            logger.debug("[m2 fields] seeds skipped: %s", exc)
        return out
    except Exception as exc:
        logger.debug("[m2 fields] skipped: %s", exc)
        return {}
