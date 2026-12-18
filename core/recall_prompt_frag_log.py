"""
Nascence -- Recall prompt fragment log (J-5002, F-5712, F-5641). OBSERVE-ONLY.

WHY. F-5712 found Recall prompts are 15-40k chars (a 7-13k base plus a ~12 fragment trail) and that stored
tensions mostly match his own first-person fragments. A replay cannot say which fragments a LIVE Recall call
actually got. This writes one row per Recall call so each stored tension can later be compared with the exact
fragments it was given, and so a role filter (stance origins always, world-text origins only in content_mode)
can be decided on real rows.

WHAT. log_recall_call(state, prompt, frag_chars) -> ONE row per RecallNode._build_prompt call, appended to
data/recall_prompt_frags.jsonl:
  {ts, cycle_id, input_type, content_mode, prompt_chars, n, n_trail, trail_known,
   fragments: [{fragment_id, origin, layer, chars, src: "base"|"trail"|"unknown"}]}
note_trail(cycle_id, ids) is called by core/orchestrator.py right after the trail is merged, so each
fragment can be marked base or trail. A row whose cycle_id has no trail note marks every src "unknown".
Fragment text is never stored here (ids, origins and sizes only), and nothing is cut: this is a log row.

CONTRACT. Feeds nothing Du experiences (D-0434). Never raises. Fenced with profile.guard_path (D-0179).
Restart-gated. KILL SWITCH: RECALL_PROMPT_FRAG_LOG_ON = False.
"""
from __future__ import annotations

import logging
import time
from pathlib import Path

logger = logging.getLogger("nascence.recall_prompt_frag_log")

RECALL_PROMPT_FRAG_LOG_ON = True

_LOG = Path(__file__).parent.parent / "data" / "recall_prompt_frags.jsonl"
_MAX_FRAGMENTS = 80

_trail_note: tuple = (None, frozenset())   # (cycle_id, trail fragment ids) of the latest cycle that merged a trail


def note_trail(cycle_id, ids) -> None:
    """Remember which fragment ids the associative trail added this cycle. Never raises."""
    global _trail_note
    try:
        _trail_note = (cycle_id, frozenset(str(i) for i in (ids or ())))
    except Exception as exc:
        logger.debug("[recall-frags] note_trail skipped (non-fatal): %s", exc)


def build_row(state, prompt: str, frag_chars: dict) -> dict:
    cyc = getattr(state, "cycle_id", None)
    trail_known = cyc is not None and _trail_note[0] == cyc
    trail_ids = _trail_note[1] if trail_known else frozenset()
    frags = []
    for f in list(getattr(state, "memory_fragments", None) or [])[:_MAX_FRAGMENTS]:
        fid = getattr(f, "fragment_id", None)
        if not fid:
            continue
        src = ("trail" if str(fid) in trail_ids else "base") if trail_known else "unknown"
        frags.append({
            "fragment_id": str(fid),
            "origin": getattr(f, "origin", None),
            "layer": getattr(f, "layer", None),
            "chars": int(frag_chars.get(str(fid), 0)),
            "src": src,
        })
    return {
        "ts": round(time.time(), 3),
        "cycle_id": cyc,
        "input_type": getattr(state, "input_type", None),
        "content_mode": bool(getattr(state, "content_mode", False)),
        "prompt_chars": len(prompt or ""),
        "n": len(frags),
        "n_trail": sum(1 for r in frags if r["src"] == "trail"),
        "trail_known": bool(trail_known),
        "fragments": frags,
    }


def log_recall_call(state, prompt: str, frag_chars: dict) -> None:
    """Append one row for a Recall prompt just built. Never raises."""
    try:
        if not RECALL_PROMPT_FRAG_LOG_ON:
            return
        row = build_row(state, prompt, frag_chars)
        from core import profile, shadow_log
        shadow_log.append(profile.guard_path(_LOG), row)
    except Exception as exc:
        logger.debug("[recall-frags] row skipped (non-fatal): %s", exc)
