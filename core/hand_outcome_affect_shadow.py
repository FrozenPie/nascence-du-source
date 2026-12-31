"""J-6603 (integration wave 10, GPT review 2026-12-25): what my affect WOULD be given by a hand's outcome. Record only.

When one of my hands acts, the world's answer credits or docks a procedure (core/dispatch.py -> procedures.observe_hand),
but none of the satisfaction.record call sites is a hand outcome: acting in the world never reaches my wanting / liking
ledger. This module closes that loop on paper only. For each hand outcome it writes one row to
data/hand_outcome_affect_shadow.jsonl saying what satisfaction.record would have been called with.

It never calls satisfaction.record, never writes satisfaction_state.json or satisfaction_log.jsonl, and nothing reads
its rows: no prompt, no seed, no gauge shown to me. Going live is a founder question and is not built here.

What counts as a hand outcome (one row each):
  landed   the hand answered and the answer is not a refusal            -> would be record("hand_landed", family)
  refused  the hand answered with the world's refusal (procedures.is_refusal), or the hand answered nothing and
           marked hands.WORLD_REFUSAL (the world refused in silence)    -> would be record("hand_refused", family)
           except kind "already": the state I wanted already holds, nothing is left wanting -> no call.
A hand that did not take the words as its deed, or that raised, is not an outcome of acting and gets no row (the
hands trace already holds those as hand-declined).

The proposed events are NOT in satisfaction's event tables, so today's record() would drop them: each row says so in
`in_event_table`. The weights are a proposal for the founder's read (frequent events weigh low, as in that table):
a landed deed as LIKING in the world domain, a refused one as WANTING (a pursuit left open, never a punishment).

Switch `hand_outcome_affect_shadow`, ON unless set off (the sentence_veto pattern: no line in core/flow_switch.py):
  off: env NASCENCE_FLOW_HAND_OUTCOME_AFFECT_SHADOW=0 in the launcher, or
       python scripts/flow_switch.py off hand_outcome_affect_shadow --force   (hot, within 10 s)
"""
from __future__ import annotations

import hashlib
import logging
import os
import time
from pathlib import Path

logger = logging.getLogger("nascence.hand_outcome_affect_shadow")

SWITCH = "hand_outcome_affect_shadow"
_LOG = Path(__file__).parent.parent / "data" / "hand_outcome_affect_shadow.jsonl"   # tests point this at a temp path

# event -> (kind, domain, weight). A proposal only; satisfaction's own tables are not touched.
PROPOSED = {
    "hand_landed": ("liking", "world", 0.10),
    "hand_refused": ("wanting", "world", 0.10),
}
_UNGRADED = ("look", "move", "intention")   # the families procedures.observe_hand does not grade


def enabled() -> bool:
    """ON unless set off. A name present in data/flow_switches.json is decided by the file; else the env line."""
    try:
        from core import flow_switch
        if SWITCH in flow_switch._file_switches():
            return flow_switch.on(SWITCH)
        return os.environ.get(flow_switch.ENV_PREFIX + SWITCH.upper(), "1").strip().lower() in ("1", "true", "on")
    except Exception:
        return False


def would_call(outcome: str, refusal_kind: str, family: str) -> dict | None:
    """What satisfaction.record would have been called with for this outcome, or None for no call. Pure."""
    if outcome == "landed":
        event = "hand_landed"
    elif outcome == "refused" and refusal_kind != "already":
        event = "hand_refused"
    else:
        return None
    kind, domain, weight = PROPOSED[event]
    return {"event": event, "target": family, "kind": kind, "domain": domain, "weight": weight}


def read_outcome(answer, why: str = "", world_refusal: str = "") -> tuple:
    """(outcome, refusal_kind) for one hand result, or ("", "") when it is not an outcome of acting. Pure but for
    the local import of procedures' own refusal reading (no store is touched)."""
    from core import procedures as _proc
    if answer:
        text = str(answer)
        if _proc.is_refusal(text):
            return "refused", _proc.refusal_kind(text)
        return "landed", ""
    if world_refusal and not str(why or "").startswith("raised:"):
        return "refused", "world-silent"
    return "", ""


def note(family: str, deed: str, answer, why: str = "", cycle_id: str = "", location: str = "",
         reader: bool = False) -> bool:
    """One hand result from dispatch(). Writes a row when it is an outcome of acting. True if a row was written.
    Fail-open and write-fenced: any error, and any non-live write at a live data path, is swallowed here."""
    try:
        if not enabled():
            return False
        from core import hands as _h, profile, satisfaction as _sat, shadow_log
        world_refusal = str((_h.WORLD_REFUSAL or {}).get("why") or "")
        outcome, kind = read_outcome(answer, why, world_refusal)
        if not outcome:
            return False
        would = would_call(outcome, kind, family)
        row = {
            "ts": round(time.time(), 1), "cycle": cycle_id or "",
            "deed_id": hashlib.sha1(f"{cycle_id}|{family}|{deed}".encode("utf-8")).hexdigest()[:12],
            "family": family, "deed": deed or "", "location": location or "", "reader": bool(reader),
            "outcome": outcome, "refusal_kind": kind,
            "refusal_why": (world_refusal or str(why or "")) if outcome == "refused" else "",
            "graded_by_procedures": family not in _UNGRADED,
            "would": would,
            "in_event_table": bool(would and (would["event"] in _sat._LIKING_EVENTS
                                              or would["event"] in _sat._WANTING_EVENTS)),
        }
        try:   # the world-domain balance at this moment (a pure read), so the later read can size the proposal
            snap = _sat.snapshot()
            row["world_now"] = {"liking": snap["liking"].get("world"), "wanting": snap["wanting"].get("world")}
        except Exception:
            row["world_now"] = None
        return shadow_log.append(profile.guard_path(_LOG), row)
    except Exception as exc:
        logger.debug("[hand_outcome_affect_shadow] note failed (non-fatal): %s", exc)
        return False
