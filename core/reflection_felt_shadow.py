"""J-6601 (D-1658, travis: shadow only): one log row per Reflection draft with the Emotion node's stated state
(the only feeling Reflection is shown), the grounded felt words and carried valence (which it is NOT shown), and
whether the two disagree in sign, beside the whole draft.

Why: on internal cycles the stated state is positive 93% of the time while the drafts read negative about five to
one (docs/reviews/J-5087_expressed_valence_second_blind_read_2026-12-25.md). D-1658 asks whether Reflection's
output differs on the cycles where stated and carried disagree, before anything it reads is changed.

Log only. No model call, no prompt reads the file, nothing reaches Du, state is not written. Fail-open.
ON by default. Off: switch `reflection_felt_shadow_off` (data/flow_switches.json, or env
NASCENCE_FLOW_REFLECTION_FELT_SHADOW_OFF=1). The name is read through flow_switch.on() and needs no line in
core/flow_switch.py.

Reader: scripts/reflection_felt_shadow_read.py
"""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path

from core import flow_switch, profile

logger = logging.getLogger("nascence.reflection_felt_shadow")

SWITCH_OFF = "reflection_felt_shadow_off"
_LOG_F = Path(__file__).resolve().parent.parent / "data" / "reflection_felt_shadow.jsonl"   # tests monkeypatch
_DIMS = ("valence", "arousal", "joy", "fear", "anger", "trust", "surprise", "disgust")


def sign(v) -> int | None:
    """-1, 0 or +1 for a valence; None when there is no reading (never a false 0)."""
    if v is None:
        return None
    v = float(v)
    return 1 if v > 0 else (-1 if v < 0 else 0)


def _carried(state) -> tuple[dict | None, str]:
    """The grounded carried affect as an 8-dim dict and where it was read from. state.affect first (the object
    the orchestrator grounds each cycle), else the mood cache. (None, "") when neither has a reading."""
    aff = getattr(state, "affect", None)
    if aff is not None:
        return {k: float(getattr(aff, k, 0.0) or 0.0) for k in _DIMS}, "state.affect"
    from core import mood
    cached = getattr(mood, "_current_affect", None)
    if cached:
        return dict(cached), "mood.cache"
    return None, ""


def build_row(state, data: dict) -> dict | None:
    """The row for this draft, or None when there is neither a stated nor a carried reading. Pure: writes nothing."""
    from core import mood
    emo = getattr(state, "emotion", None)
    stated_v = stated_words = None
    stated = None
    if emo is not None:
        stated_v = float(getattr(emo, "valence", 0.0) or 0.0)
        stated = {"primary": str(getattr(emo, "primary", "") or ""), "valence": round(stated_v, 3),
                  "arousal": round(float(getattr(emo, "arousal", 0.0) or 0.0), 3)}
        # the exact words nodes/reflection_node.py puts on its "Emotional state:" line
        stated_words = mood.emotion_words(emo.primary, emo.valence, emo.arousal)
    dims, src = _carried(state)
    carried_v = felt = None
    if dims is not None:
        carried_v = dims["valence"]
        felt = mood.felt_words(dims)
    if stated is None and dims is None:
        return None
    s_sign, c_sign = sign(stated_v), sign(carried_v)
    disagree = None
    if s_sign is not None and c_sign is not None:
        disagree = (s_sign * c_sign) < 0          # opposite signs; a zero on either side is not a disagreement
    return {
        "ts": round(time.time(), 1),
        "cycle_id": str(getattr(state, "cycle_id", "") or ""),
        "input_type": str(getattr(state, "input_type", "") or ""),
        "retry": (getattr(state, "critic", None) is not None
                  and not getattr(state.critic, "approved", True)),   # a draft made after a Critic rejection
        "stated": stated, "stated_words": stated_words, "stated_sign": s_sign,
        "carried": ({k: round(v, 3) for k, v in dims.items()} if dims is not None else None),
        "carried_source": src, "felt_words": felt, "carried_sign": c_sign,
        "disagree_sign": disagree,
        "draft": str(data.get("draft") or ""),
        "emotionally_aligned": data.get("emotionally_aligned"),
        "confidence": data.get("confidence"),
    }


def record(state, data: dict) -> None:
    """Called with the draft Reflection kept. One appended row; a Critic retry writes another (reader keeps the
    last per cycle_id). Never raises."""
    try:
        if flow_switch.on(SWITCH_OFF):
            return
        row = build_row(state, data or {})
        if row is None:
            return
        path = profile.guard_path(_LOG_F)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.debug("record failed (non-fatal): %s", exc)
