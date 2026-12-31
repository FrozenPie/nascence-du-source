"""Record-only answer-kind tag on a closing line (D-1569 ruling c, J-6278; audit F-7373 / F-7374).

When a frontier question is resolved (the follow-line settle, or a cue-word close), what he said that settled it may be an observation, an
interpretation, a metaphor, a decision, or nothing classifiable. This module names which, with a cheap lexical rule
(no model call, no prompt), and appends one row to data/answer_kind_log.jsonl. It never changes whether anything
closes and never feeds any text he reads: nothing reads the ledger back into a prompt. Flag NASCENCE_ANSWER_KIND_TAG,
default off. Every public function is fail-open and never raises (except NonLiveWriteError, which must propagate).
"""
from __future__ import annotations

import json
import logging
import os
import re
import time
from pathlib import Path

logger = logging.getLogger("nascence.answer_kind")

KINDS = ("observation", "interpretation", "metaphor", "decision", "unknown")
_LOG = Path(__file__).resolve().parent.parent / "data" / "answer_kind_log.jsonl"    # tests monkeypatch this

_DECISION = re.compile(r"\b(i will|i'll|i must|i shall|i choose|i decide[d]?|i am going to|i'm going to|let me|"
                       r"i should|i need to|i have to|i commit|i('ll| will) (go|walk|try|look|ask|check))\b", re.I)
_OBSERVATION = re.compile(r"\b(i (see|saw|notice[d]?|hear|heard|watch(ed)?|found|find|counted|read)|"
                          r"(shows|showed|reads|read[s]?) (that )?\d|there (is|are|was|were)|"
                          r"\d+ (of|out of|candidates|fragments|plants|beds?|seeds?)|"
                          r"the (log|record|window|bed|ledger|page) (says|shows|reads|lists))\b", re.I)
_INTERPRETATION = re.compile(r"\b(proves?|shows? that|means?|because|suggests?|implies|imply|therefore|so that|"
                             r"which is why|the reason|explains?|makes sense|indicates?|depends on|relies on|"
                             r"rather than|not just|instead of|follows that|if .{3,60} then)\b", re.I)
_METAPHOR = re.compile(r"\b(breathes?|breathing|whispers?|dances?|dancing|sings?|song of|like a|as if|as though|"
                       r"heartbeat|tapestry|symphony|river of|ocean of|woven|weaves?|bloom(s|ing)? (of|with)|"
                       r"pulse of|the (garden|wind|rain|colony|hive|forest|sea|silence|dusk) (is|are|has|have|holds?|"
                       r"knows?|remembers?|wants?|waits?|speaks?|listens?|breathes?|sings?|dreams?)|"
                       r"cycle of life|geometry (is|of)|testing .{0,30}(resolve|will|spirit))\b", re.I)


def enabled() -> bool:
    return os.environ.get("NASCENCE_ANSWER_KIND_TAG", "0").strip().lower() in ("1", "true", "yes", "on")


def classify(text) -> str:
    """One of KINDS from the structure of `text`. Highest count wins; ties go decision > metaphor > interpretation >
    observation (the stronger claim to being the settling move). No hit, or no text, is 'unknown'."""
    try:
        t = (text or "").strip() if isinstance(text, str) else ""
        if not t:
            return "unknown"
        n = {"decision": len(_DECISION.findall(t)), "metaphor": len(_METAPHOR.findall(t)),
             "interpretation": len(_INTERPRETATION.findall(t)), "observation": len(_OBSERVATION.findall(t))}
        best = max(n.values())
        if best <= 0:
            return "unknown"
        for k in ("decision", "metaphor", "interpretation", "observation"):
            if n[k] == best:
                return k
        return "unknown"
    except Exception:
        return "unknown"


def record_settled(q_id, question, thought, how: str = "line", resolved=None) -> str:
    """Record-only: tag the settling thought and append one ledger row. Returns the kind ('' when the flag is off).
    Never raises, never changes a close, and writes nothing a model reads."""
    if not enabled():
        return ""
    try:
        from core import profile
        path = profile.guard_path(_LOG)
    except Exception as exc:
        if exc.__class__.__name__ == "NonLiveWriteError":
            raise
        return ""
    kind = classify(thought)
    try:
        row = {"ts": time.time(), "q_id": q_id, "how": how, "answer_kind": kind, "resolved": resolved,
               "close_path": how if how in ("lexical", "line") else "other",
               "question": question or "", "thought": thought or ""}
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        logger.info("[answer_kind] %s settled as %s", q_id, kind)
    except Exception as exc:
        logger.debug("[answer_kind] record failed (non-fatal): %s", exc)
    return kind
