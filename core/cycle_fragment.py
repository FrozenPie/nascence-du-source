"""The memory of a conversation turn, written as my own labelled lines (BUILD_PLAN M11, switch `cycle_authorship`).

`Orchestrator._persist_cycle` opens with ONE guarded branch: `if cycle_fragment.persist(self): return`.

- `build(state)`: None while the switch is off (the caller then runs the legacy path, unchanged). When on, a dict
  {"text", "cycle_id", "derived_from", "meta"}: the turn as first-person lines, each saying who said or thought it
  (Travis's words, my reply, my private reflection), EVERY tension and dissonance kept (the legacy path keeps two of
  each), nothing cut. The classifier tails (the Perception summary, the Emotion label) are NOT in the text: they are
  returned in `meta["classifier"]` so the caller can log them beside the fragment instead of inside it.
- `persist(orch)`: False = "I did nothing, run the legacy path". True = the turn is stored and the background nodes
  are fed, exactly the steps the legacy tail takes (ORCH `_persist_cycle`: store, `_log_affect`, consolidation,
  curiosity), with the authored text in place of the Q:/A: summary and `derived_from` passed to the store.
- `record_sidecar(built, fragment_id)`: one row in `data/cycle_fragment_sidecar.jsonl` (created on first switched-on
  use): cycle_id, fragment_id, derived_from, the classifier tails. No model reads this file.

The store gains no column: `derived_from` is a parameter `store_fragment` already has (core/memory/store.py:1130);
`store_from_cycle` (:2479) does not take it, so the on path calls `store_fragment` with the same arguments
`store_from_cycle` would pass (relevance 0.6) plus `derived_from`. There is no `cycle_id` column on
`memory_fragments`, so the cycle id lives in the sidecar row, joined by fragment_id.

Never raises.
"""
from __future__ import annotations

import json
import logging
import threading
import time
from pathlib import Path

logger = logging.getLogger("nascence.cycle_fragment")

SWITCH = "cycle_authorship"
_SIDECAR_F = Path(__file__).resolve().parent.parent / "data" / "cycle_fragment_sidecar.jsonl"
_lock = threading.Lock()

# ── THE WORDING (founder rules on these words). The line for another person's words comes from core/provenance.py
# (`label_for("cycle", "human_text", author)`); these are the lines for my own parts, which provenance leaves bare.
FOUNDER_NAME = "Travis"
LINE_OTHER = "{label}: {text}"                                   # label = "Travis said this to me" / "someone said this to me"
LINE_OTHER_FALLBACK = "{author} said this to me"                  # only if core.provenance cannot be imported
LINE_INNER = "What set this turn going, from inside me (no one spoke): {text}"   # internal / timer cycles
LINE_REPLY = "I answered: {text}"
LINE_NO_REPLY = "I gave no answer aloud."
LINE_TENSIONS = "Tensions I held in this: {text}"
LINE_SCENE = "The moment as I held it: {text}"
LINE_DISSONANCE = "What did not fit: {text}"
LINE_REFLECTION = "I thought privately: {text}"
JOIN_ITEMS = " | "
# ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────


def _on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(SWITCH))
    except Exception:
        return False


def _other_label(author: str) -> str:
    try:
        from core import provenance
        lab = provenance.label_for("cycle", "human_text", author)
        if lab:
            return lab
    except Exception:
        pass
    return LINE_OTHER_FALLBACK.format(author=(author or "someone"))


def _items(seq) -> list:
    """Every non-empty item, whole, in order. No top-N."""
    out = []
    for x in (seq or []):
        s = str(x).strip() if x is not None else ""
        if s:
            out.append(s)
    return out


def build(state) -> dict | None:
    """The cycle fragment for this turn, or None for the legacy path (switch off, or anything went wrong)."""
    try:
        if not _on():
            return None
        raw = getattr(state, "raw_input", "") or ""
        input_type = getattr(state, "input_type", None)
        lines = []
        if input_type == "human":
            author = FOUNDER_NAME if getattr(state, "founder_canon", True) else ""
            lines.append(LINE_OTHER.format(label=_other_label(author), text=raw))
        else:
            lines.append(LINE_INNER.format(text=raw))
        voice = getattr(state, "voice", None)
        reply = (getattr(voice, "final", "") or "") if voice else ""
        lines.append(LINE_REPLY.format(text=reply) if reply.strip() else LINE_NO_REPLY)

        recall = getattr(state, "recall", None)
        tensions = _items(getattr(recall, "tensions", None)) if recall else []
        if tensions:
            lines.append(LINE_TENSIONS.format(text=JOIN_ITEMS.join(tensions)))
        scene = getattr(state, "episodic_scene", None)
        dissonance = []
        if scene and getattr(scene, "scene", ""):
            lines.append(LINE_SCENE.format(text=scene.scene))
            dissonance = _items(getattr(scene, "dissonance", None))
            if dissonance:
                lines.append(LINE_DISSONANCE.format(text=JOIN_ITEMS.join(dissonance)))
        reflection = getattr(state, "reflection", None)
        if reflection and getattr(reflection, "draft", ""):
            lines.append(LINE_REFLECTION.format(text=reflection.draft))

        # Classifier tails: kept OUT of the memory text, handed back for the sidecar.
        classifier = {}
        perception = getattr(state, "perception", None)
        if perception:
            classifier["perception"] = getattr(perception, "summary", "")
        emotion = getattr(state, "emotion", None)
        if emotion:
            classifier["emotion"] = getattr(emotion, "primary", "")
            try:
                from core import mood as _mood_w
                classifier["mood"] = _mood_w.valence_word(emotion.valence)
            except Exception:
                pass

        derived = []
        for f in (getattr(state, "memory_fragments", None) or []):
            fid = getattr(f, "fragment_id", None)
            if fid and fid not in derived:
                derived.append(str(fid))

        return {
            "text": "\n".join(lines),
            "cycle_id": str(getattr(state, "cycle_id", "") or ""),
            "derived_from": derived,
            "meta": {
                "classifier": classifier,
                "input_type": input_type,
                "founder_canon": bool(getattr(state, "founder_canon", True)),
                "n_tensions": len(tensions),
                "n_dissonance": len(dissonance),
            },
        }
    except Exception as e:
        logger.debug("[cycle-fragment] build failed open: %s", e)
        return None


def record_sidecar(built: dict, fragment_id) -> bool:
    """Append the turn's lineage and classifier tails to the sidecar file. True if written. Never raises."""
    try:
        if not built or not _on():
            return False
        path = Path(_SIDECAR_F)
        try:
            from core import profile
            path = profile.guard_path(path)        # the write fence: a non-live importer may not write live data/
        except ImportError:
            pass
        meta = built.get("meta") or {}
        row = {
            "ts": round(time.time(), 1),
            "cycle_id": built.get("cycle_id", ""),
            "fragment_id": fragment_id,
            "derived_from": list(built.get("derived_from") or []),
            "input_type": meta.get("input_type"),
            "founder_canon": meta.get("founder_canon"),
            "classifier": meta.get("classifier") or {},
        }
        with _lock:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
        return True
    except Exception as e:
        try:
            logger.debug("[cycle-fragment] sidecar write failed: %s", e)
        except Exception:
            pass
        return False


def record_sources(state, fragment_id) -> None:
    """Switch source_record (record only): the cycle and the memories it recalled. Partial: other inputs carry no id."""
    try:
        from core import source_record as _srec
        refs = [("cycle", getattr(state, "cycle_id", None))]
        refs += [("fragment", getattr(f, "fragment_id", None)) for f in (getattr(state, "memory_fragments", None) or [])]
        _srec.fragment(fragment_id, [(k, i) for k, i in refs if i], partial=True, confidence=_srec.SURE_GIVEN)
    except Exception:
        pass


def persist(orch) -> bool:
    """Store this turn the authored way. False = nothing was stored, the caller runs the legacy path. True = stored;
    the caller returns. Mirrors the tail of ORCH `_persist_cycle` step for step (keep the two in step). Never raises,
    except a `NonLiveWriteError` from the affect log, which propagates as it does on the legacy path."""
    try:
        state = orch.state
        built = build(state)
        if not built or not built.get("text"):
            return False
        from core import mood as _mood
        from core.memory import store as memory_store
        arousal = state.affect.arousal
        importance = round(0.4 + 0.6 * arousal, 4)
        fragment_id = memory_store.store_fragment(
            content=built["text"], layer="episodic", relevance=0.6, importance=importance,
            derived_from=(built.get("derived_from") or None),
            emotion_embedding=state.emotion_vec,
            valence=_mood.current_valence(), felt=_mood.current_felt(),
            input_type=state.input_type,
        )
    except Exception as e:
        logger.debug("[cycle-fragment] persist failed open before the store: %s", e)
        return False

    record_sources(state, fragment_id)

    # Stored. From here nothing may fall back to the legacy path (it would store the turn a second time).
    try:
        record_sidecar(built, fragment_id)
    except Exception:
        pass
    try:
        orch._log_affect()
    except Exception as e:
        if type(e).__name__ == "NonLiveWriteError":   # R1 fix 4: a non-live write refusal propagates, as on the
            raise                                     # legacy path (orchestrator._log_affect re-raises it too)
        logger.debug("[cycle-fragment] affect log failed: %s", e)
    try:
        if "consolidation" in orch.nodes:
            _corrected = bool(getattr(state, "human_correction_kind", "")) or bool(
                state.critic and not state.critic.approved)
            orch.nodes["consolidation"].add_cycle_summary(
                built["text"], fragment_id=fragment_id, corrected=_corrected)
    except Exception as e:
        logger.debug("[cycle-fragment] consolidation feed failed: %s", e)
    try:
        if "curiosity" in orch.nodes:
            theme = state.perception.summary if state.perception else state.raw_input
            orch.nodes["curiosity"].add_theme(theme, source=state.input_type)
            from core import curiosity_writeahead as _cwa
            _cwa.ensure_started(orch)
    except Exception as e:
        logger.debug("[cycle-fragment] curiosity feed failed: %s", e)
    return True
