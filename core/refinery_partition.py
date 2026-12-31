"""An oversize refinery cluster split by relationship, not cut (switch `refinery_partition`; J-5975, D-1489 part 2).

A cluster whose members do not all fit one writer window is re-clustered at a higher similarity until every part fits.
The parts are real sub-themes: members that sit closer to each other than to the rest. Nothing is cut or selected by
position. Members that join no part of at least `min_size` are not offered this run; they stay warm and unlinked, and
`_active_syntheses()` offers them again later. A cluster that no higher similarity splits is returned whole, for the
caller to hand to the batch reader or to skip with a warning.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.refinery")

STEP = 0.05
MAX_SIM = 0.97


def _groups(members: list, sim: float) -> list:
    """Greedy embedding clusters at `sim`, seeded in the order given (newest first, as the caller orders them)."""
    import numpy as np
    mat = np.array([np.asarray(v, dtype=float) for _, v in members])
    norms = np.linalg.norm(mat, axis=1)
    norms[norms == 0] = 1.0
    mat = mat / norms[:, None]
    unused = list(range(len(members)))
    out = []
    while unused:
        seed = unused[0]
        rest = unused[1:]
        if rest:
            hit = mat[rest] @ mat[seed] >= sim
            joined = [seed] + [i for i, h in zip(rest, hit) if h]
            unused = [i for i, h in zip(rest, hit) if not h]
        else:
            joined, unused = [seed], []
        out.append([members[i] for i in joined])
    return out


def split_to_fit(members: list, fits, base_sim: float, min_size: int) -> tuple:
    """(parts, left_out): parts are member lists, each fitting where a split allowed it; left_out counts members not
    placed in any part of `min_size`. `fits(rows)` takes the member rows. Fails open: any error returns the cluster whole."""
    try:
        if fits([m[0] for m in members]):
            return [members], 0
        sim = base_sim + STEP
        while sim <= MAX_SIM:
            groups = _groups(members, sim)
            kept = [g for g in groups if len(g) >= min_size]
            if len(groups) > 1 and kept and not (len(kept) == 1 and len(kept[0]) == len(members)):
                parts, left = [], len(members) - sum(len(g) for g in kept)
                for g in kept:
                    sub, sub_left = split_to_fit(g, fits, sim, min_size)
                    parts.extend(sub)
                    left += sub_left
                return parts, left
            sim += STEP
        return [members], 0
    except Exception as exc:
        logger.warning("[refinery] partition failed, cluster kept whole: %s", exc)
        return [members], 0


def expand(clusters: list, fits, base_sim: float, min_size: int) -> list:
    """Every cluster that does not fit, replaced by its parts; the rest unchanged. Logs what was split and left out."""
    out = []
    for members in clusters:
        parts, left = split_to_fit(members, fits, base_sim, min_size)
        if len(parts) > 1 or left:
            logger.info("[refinery] cluster of %d split by relationship into %d parts; %d members left warm",
                        len(members), len(parts), left)
        out.extend(parts)
    return out
