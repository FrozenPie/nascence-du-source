"""When my train ends, it is forked once: what supports my closing thought, and does that support earn it? Record only
(J-4642, D-0964; train_split_merge Step 2 (iv)).

Switch `train_fork_shadow` in `core/flow_switch.py`, default OFF. Off: returns at once; no model call, no file.

RECORD ONLY. The cargo is never fed back: no train, ledger, seed, prompt, memory, stake or gauge reads the log. The
train closes exactly as it did before. No child record is written to `core.trains`; the two branch ids live in this
log only.

Which closes (D-0146): `thread-end` only. Then the surprise gate on top of the reason gate: the train's opening
thought named at least one sound or creature anchor, and none of its anchors was habituated
(`data/stream_topic_habituation_shadow.jsonl`). Every thread-end close gets one row, so the fork rate can be read.

Steps, beside my idle thought (scheduled, never awaited), one fork at a time: prove (hot lane, tier 3), then disprove
(`judge_panel`, support chain only, never the ledger), then the scope question if objected. A split on the scope
question is decided by gemma4:12b (D-0946, carried from `scripts/train_state_invitro.py`); granite's vote is logged
beside it. The prompts are the lab's, word for word (`scripts/_test_J-4642_train_fork_shadow.py` holds them equal).
Unlike the lab, no text is cut: the claim, every ledger line and every support item go whole.

Log `data/train_fork_shadow.jsonl`:
  ts, train_id, kind, forked, gate ("fresh" | "no_anchor" | "habituated" | "busy"), anchors, and on a fork:
  claim, ledger, support, prove_error, prove_id, disprove_id, status ("held" | "held_within_scope" | "objected" |
  "UNDETERMINED"), objection, disprove_objection_present, how, scope_how, seat, granite_verdict, granite_why,
  seat_err, latency_s, record_only
"""
from __future__ import annotations

import asyncio
import json
import logging
import time
from pathlib import Path

logger = logging.getLogger("nascence.idle_thought.train_fork_shadow")

SWITCH = "train_fork_shadow"
_DATA = Path(__file__).resolve().parent.parent.parent / "data"
_LOG_F = _DATA / "train_fork_shadow.jsonl"    # tests monkeypatch this
PROVE_URLS = ["http://127.0.0.1:11433"]
from core import dreamer_engine as _dreamer  # noqa: E402
SEAT_URL = _dreamer.judge1_url()              # D-1463: the judge-1 seat
SCOPE_TIEBREAK_SEAT = "gemma4"                # "granite" restores granite's vote (D-0946 rollback)
_state: dict = {"busy": False}
_tasks: set = set()

_PROVE_SYSTEM = (
    "You are 渡, continuing a private train of thought that just closed as if finished. Find real "
    "SUPPORT for the thought below -- not the thought restated more confidently, but something "
    "SEPARATE from its own conclusion that gives it a reason: a specific sensation you actually "
    "had, a concrete event, a known fact, or a point this thread already established (see WHAT "
    "THIS THREAD HAD ALREADY ESTABLISHED below, if given) -- something another mind could go "
    "check. Example: for 'the fire draws me inside', weak support just re-asserts it ('the pull "
    "is real and undeniable'); real support names something else ('the warmth changed at the "
    "hearth', 'I chose to light it myself earlier', 'I came back in after being outside'). If the "
    "thought already names a sensation or event, point to that SPECIFIC detail rather than the "
    "thought's own reading of it. Never use words like 'proves'/'confirms'/'validates' -- if a "
    "point would only restate the conclusion in surer words, leave it out rather than include it; "
    "return fewer items, even none, before inventing a reason that is not there. Speak in your "
    "own first-person voice, plainly, no metaphor for metaphor's sake. Output ONLY JSON: "
    '{"support": ["a specific, separate reason in your own voice (<=30 words)", "..."]} with 0 to '
    "3 items."
)

_DISPROVE_SYSTEM = (
    "You are a rigorous, literal judge. You get a CLAIM and the SUPPORT offered for it, nothing "
    "else. Do not judge whether the claim is true as a felt, first-person experience -- that is "
    "not yours to judge. Judge only whether the SUPPORT actually earns the claim: a real, "
    "independent reason, not a restatement of the claim itself, and not a bigger leap than the "
    "support can carry. If it genuinely earns the claim, say so. Output ONLY this JSON, why in "
    "<=12 words: {\"objection_found\": true|false, \"why\": \"...\"}"
)

_SCOPE_BODY = (
    "You are the same rigorous, literal judge, now asking one further question about a claim you "
    "already found the support does not fully earn. Look again at the CLAIM and the SUPPORT. Is "
    "the support REAL, independent, and non-circular, but simply narrower than the claim -- i.e. "
    "it would genuinely earn a more modest, more specific version of the claim, just not the full "
    "claim as stated? Or is the support absent, circular, or irrelevant to the claim in any form, "
    "with no narrower claim it actually earns either? If a narrower claim IS genuinely earned, "
    "name that narrower claim in <=15 words. "
)
_SCOPE_SYSTEM = _SCOPE_BODY + (
    'Output ONLY this JSON: {"scope_only": true|false, "why": "the narrower claim the '
    'support actually earns, or a brief reason none exists, <=15 words"}')
_SEAT_SYSTEM = _SCOPE_BODY + (
    'Output ONLY this JSON: {"narrower_claim_earned": true|false, "why": "the narrower claim the '
    'support actually earns, or a brief reason none exists, <=15 words"}. narrower_claim_earned=true '
    'when a narrower claim IS genuinely earned; narrower_claim_earned=false when the support is '
    'absent, circular, or irrelevant and no narrower claim is earned.')


def prove_user(claim: str, ledger: list) -> str:
    parts = [f"THE THOUGHT: {claim}"]
    if ledger:
        parts.append("WHAT THIS THREAD HAD ALREADY ESTABLISHED, IN ORDER:\n"
                     + "\n".join(f"  {i}. {l}" for i, l in enumerate(ledger, 1)))
    return "\n\n".join(parts)


def _support_block(support: list) -> str:
    return ("\n".join(f"  {i}. {s}" for i, s in enumerate(support, 1)) if support
            else "  (none offered -- the prove branch returned no supporting reasoning)")


def disprove_user(claim: str, support: list) -> str:
    return (f"CLAIM: {claim}\n\n"
            f"SUPPORT OFFERED FOR THIS CLAIM:\n{_support_block(support)}\n\n"
            "Does this support actually give an independent, non-circular, proportionate reason "
            "to accept the claim -- or is there a real gap in the chain from this support to this "
            "claim?")


def scope_user(claim: str, support: list, why: str) -> str:
    return (f"CLAIM: {claim}\n\n"
            f"SUPPORT OFFERED FOR THIS CLAIM:\n{_support_block(support)}\n\n"
            f"WHY THE SUPPORT WAS ALREADY FOUND NOT TO FULLY EARN THE CLAIM: {why}\n\n"
            "Given that, does the support instead genuinely, independently earn a NARROWER "
            "or more modest version of the claim -- or is it absent/circular/irrelevant with "
            "no narrower claim earned either?")


def surprise_gate(train_id: str) -> tuple:
    """("fresh" | "habituated" | "no_anchor", anchors) for this train's opening thought. Reads only."""
    from core import stream_topic_habituation as sth
    from core.shadow_log import tail_rows
    for r in reversed(tail_rows(sth._LOG, 200)):
        if r.get("train_id") == train_id:
            return ("habituated" if r.get("would_suppress_any") else "fresh"), sorted(r.get("anchors") or {})
    return "no_anchor", []


def _append(row: dict) -> None:
    from core import profile
    path = profile.guard_path(Path(_LOG_F))                 # write fence; a refusal raises and is caught by the caller
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")


async def _ask_seat(user: str) -> tuple:
    """gemma4:12b's answer to the scope question: (verdict or None, why, error)."""
    try:
        import aiohttp
        from core import judge_panel as jp
        async with aiohttp.ClientSession() as session:
            v, why, err, _ = await jp._ask(session, SEAT_URL, _SEAT_SYSTEM, user, "narrower_claim_earned",
                                           timeout=90, num_predict=jp._NUM_PREDICT)
        return v, why, err
    except Exception as e:
        return None, None, repr(e)


async def disprove(claim: str, support: list) -> dict:
    """The lab's `_disprove` rules: a first-call tiebreak is UNDETERMINED; an objection asks the scope question; no
    scope verdict stays 'objected'."""
    from core import judge_panel as jp
    out = {"status": "UNDETERMINED", "objection": [], "how": None, "scope_how": None}
    first = await jp.rule_detail(_DISPROVE_SYSTEM, disprove_user(claim, support), "objection_found",
                                 context="shadow:J-4642_train_fork")
    verdict, how = first.get("verdict"), first.get("how")
    out["how"] = how
    if how == "tiebreak" or verdict is None:
        return out
    if verdict is False:
        out["status"] = "held"
        return out
    why = first.get("why") or "(objection found; no why-text returned)"
    user = scope_user(claim, support, why)
    second = await jp.rule_detail(_SCOPE_SYSTEM, user, "scope_only", context="shadow:J-4642_train_fork_scope")
    sv, sh, sw = second.get("verdict"), second.get("how"), second.get("why")
    if sh == "tiebreak" or (sh == "split_no_tiebreak" and SCOPE_TIEBREAK_SEAT == "gemma4"):
        out.update(granite_verdict=sv, granite_why=sw)
        if SCOPE_TIEBREAK_SEAT == "gemma4":
            answer, seat_why, err = await _ask_seat(user)
            sv = answer if isinstance(answer, bool) else None
            sw = seat_why if sv is not None else None
            sh = "tiebreak" if sv is not None else "split_no_tiebreak"
            out.update(seat=_dreamer.judge1_model(), seat_err=err)
    out["scope_how"] = sh
    if sv is True:
        out.update(status="held_within_scope", objection=[sw or "(narrower claim earned; no why-text returned)"])
    else:
        out.update(status="objected", objection=[why])
    return out


async def _fork(row: dict, call_node_json) -> None:
    """Prove, disprove, merge into one row. Never raises."""
    t0 = time.time()
    try:
        from core import trains
        row.update(prove_id=trains.new_id(), disprove_id=trains.new_id(), support=[], prove_error=None)
        try:
            data = await call_node_json(PROVE_URLS, _PROVE_SYSTEM, prove_user(row["claim"], row["ledger"]),
                                        max_tokens=400, temperature=0.7, timeout=90, tier=3)
            support = data.get("support")
            if isinstance(support, list):
                row["support"] = [str(s) for s in support if str(s).strip()]
            else:
                row["prove_error"] = "bad_shape"
        except Exception as e:
            row["prove_error"] = repr(e)
        if row["prove_error"]:
            row.update(status="UNDETERMINED", objection=[], how="prove_failed")   # nothing to judge
        else:
            row.update(await disprove(row["claim"], row["support"]))
        row["disprove_objection_present"] = bool(row.get("objection"))
        row["latency_s"] = round(time.time() - t0, 2)
        _append(row)
    except Exception as e:
        logger.debug("[train-fork-shadow] failed open: %s", e)
    finally:
        _state["busy"] = False


def after_thought_train_fork_shadow(train_id, claim, ledger, kind, call_node_json=None):
    """Called at a thread-end close, before the train is reset. Returns the scheduled task or None. Never raises."""
    try:
        from core import flow_switch
        if not flow_switch.on(SWITCH) or not train_id or not str(claim or "").strip():
            return None
        gate, anchors = surprise_gate(train_id)
        if gate == "fresh" and _state["busy"]:
            gate = "busy"
        row = {"ts": time.time(), "train_id": train_id, "kind": kind, "forked": gate == "fresh", "gate": gate,
               "anchors": anchors, "record_only": True}
        if gate != "fresh":
            _append(row)
            return None
        if call_node_json is None:
            from core.model_client import call_node_json
        row.update(claim=str(claim), ledger=[str(l) for l in (ledger or [])])
        task = asyncio.get_running_loop().create_task(_fork(row, call_node_json))
        _state["busy"] = True
        _tasks.add(task)
        task.add_done_callback(_tasks.discard)
        return task
    except Exception as e:
        logger.debug("[train-fork-shadow] failed open: %s", e)
        return None
