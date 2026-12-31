"""J-5993 (F-6916 part 2): stored pattern labels are kept whole when the switch `pattern_label_whole` is on.

Before: `subconscious_node._label_from_corrections` kept the first 120 characters of a Critic correction and the two
tension-rest records kept 160, both cut mid-word. The stored label is later read whole by a model (the dream's counterpart
pole), so the cut reached it. Checked 2026-12-12: no code uses the label's length as a key or width limit. `_t4_label_key`
and the rest `toks` are token sets built from the label text, so a longer label only adds tokens (stored rests keep their
old tokens; Jaccard matching tolerates that). Labels already stored cut are not rewritten here: a tension that matches a
new cluster gets its label replaced (subconscious_node, matched["label"]), and `dream_pole_cut_guard` leaves the rest out
of the dream.

Off (default): `text[:n]`, byte-identical to the code before. Never raises.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.pattern_label")


def keep_label(text, n: int, site: str = ""):
    """`text[:n]` while `pattern_label_whole` is off; `text` whole when it is on."""
    try:
        from core import flow_switch
        if flow_switch.on("pattern_label_whole"):
            return text
    except Exception as exc:
        logger.debug("[pattern_label] switch unreadable at %s (off): %r", site, exc)
    return text[:n]
