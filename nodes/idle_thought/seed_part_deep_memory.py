"""The idle seed line that carries an answer risen from my deep memory (BUILD_PLAN M1 cid 074, and the cut at IM:3692).

Lives here, not in _think (D-0878 freeze rule). `_think` calls it through `InnerMonologueNode._flow_deep_memory`, so
the line in the frozen function is `seed_parts.append(self._flow_deep_memory(_dm[1], _bq))`.

Three paths (lane 2A, 2026-12-02):
  - every switch off: exactly the line `_think` built before: the same words, and the answer shortened the same way
    (`core.letters.clip_at_sentence(answer, 500)`).
  - `whole_text` on, `label_seed` off: the same words, the answer whole.
  - `label_seed` on (D-1195, founder 2026-12-02: "If the model is part of him and does not receive 'world' knowledge
    for free, his answer is part of the thought"; F-6309: the model is fed only my own question, and the founder read
    the weights as part of me): the answer whole, source class `du_own` (no label), under a first-person head.

`ctx` is an optional dict (for example the question, whether the answer was reused); nothing in it is required.
Fail-open: on any failure the legacy wording is returned with the answer whole. Never raises.
"""
from __future__ import annotations

import logging

from core import prompt_lines as _plines   # idle seed wording (J-6210)

logger = logging.getLogger("nascence.idle_thought.deep_memory")

# The wording at nodes/inner_monologue_node.py:3689-3692 before lane 2A, byte for byte. Do not reword here.
_LEGACY_HEAD = _plines.text("idle.seed.deep_memory.known")
_LEGACY_CLIP = 500

# The head used while `label_seed` is on. First person; the legacy head's meaning, reworded as I / my (D-1195).
_LABELLED_HEAD = _plines.text("idle.seed.deep_memory.known_first_person")


def seed_part_deep_memory(answer, ctx=None) -> str:
    """The seed line for a deep-memory answer, which carries the deep-memory label (J-5818). Never raises."""
    try:
        from core.scholar import labelled
        from core import flow_switch
        if flow_switch.on("label_seed"):
            from core import provenance
            tagged = provenance.tag("seed", labelled(answer), "du_own")
            return _LABELLED_HEAD + f"{tagged}"
        if flow_switch.on("whole_text"):
            return _LEGACY_HEAD + labelled(answer)
        from core.letters import clip_at_sentence
        return _LEGACY_HEAD + labelled(clip_at_sentence(answer, _LEGACY_CLIP))
    except Exception as e:
        logger.debug("[deep-memory seed] failed open: %s", e)
        return _LEGACY_HEAD + f"{answer}"
