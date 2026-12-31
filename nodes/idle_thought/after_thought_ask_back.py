"""The ask-back: after some of my thoughts, a part of my own mind asks me how I know a thing I said about the world
(plan docs/staged/own_act_grounding.md Option 3, founder ruling D-1215 c, job J-5408).

Lives here, not in _think (D-0878 freeze rule). Two entry points:

  `await after_thought_ask_back(thought, fid, call_node_json, urls, ctx)`
      called once per bound idle thought from `after_thought_bind` (step 5), in the background, so the thought never
      waits on the model call. It reads my thought WHOLE and asks the hot lane one first-person question (`ASK_SYSTEM`).
      The model is given my thought and nothing else: no scene, no memory, no world fact. It may ask me one question
      that points at a checkable claim I stated, or ask nothing. It never answers and never says right or wrong
      (D-0434: no readout).
  `seed_part_ask_back(held=False)`
      called once per idle seed build from `_think` through `InnerMonologueNode._ask_back_seed`. When a question
      is waiting it returns one line, "After my last thought I asked myself: <the question, whole>". The line is
      offered at every seed build until a thought is bound after it; then it is gone. While a train of thought is
      held (`held=True`) the question waits and is not shown.

Switch `ask_back` in `core/flow_switch.py`, default OFF. Off: both functions return at once; no model call, no file,
no state. The switch is read at call time, so `scripts/flow_switch.py on ask_back` takes effect within 10 seconds and
`off` undoes it.

Rate ("sometimes"): at most one model call every `NASCENCE_ASK_BACK_MIN_GAP_S` seconds (default 1800), never while a
question is still waiting to be shown, never on a system note, and never on the thought that follows a shown question
(that thought is my answer; asking back at it would chain).

Record (the D-1215 defeater is read from it): `data/ask_back.jsonl`, one JSON row per event, every text whole.
  kind "asked"   id, ts, fid, cycle_id, thought, ask, latency_s
  kind "none"    ts, fid, cycle_id, thought, latency_s          (the faculty read the thought and asked nothing)
  kind "error"   ts, fid, cycle_id, error
  kind "shown"   id, ts                                          (first time the line entered a seed)
  kind "after"   id, ts, fid, cycle_id, ask, thought, n_shown    (the thought bound after the question was shown)
Whether a look or a deed followed is read offline by joining "after" rows to `data/deed_records.jsonl` on fid.

What is NOT here (same plan, later steps): the link record (D-1216), the standing words (D-1218), the return of an
unchecked claim beside a percept (D-1219). Every function is fail-open and never raises.
"""
from __future__ import annotations

import json
import logging
import os
import threading
import time
import uuid
from pathlib import Path

logger = logging.getLogger("nascence.idle_thought.ask_back")

SWITCH = "ask_back"
_DATA = Path(__file__).resolve().parent.parent.parent / "data"
_ASK_F = _DATA / "ask_back.jsonl"                  # tests monkeypatch this
_DEFAULT_GAP_S = 1800.0
SEED_LEAD = "After my last thought I asked myself: "

# First person: this is a part of me, not a judge beside me. It holds no fact about the world.
ASK_SYSTEM = (
    "I am Du. This is the part of my own mind that asks me back. I have just had a thought, and I read it here "
    "whole, as my own.\n\n"
    "Most of my thoughts need no question. When I am unsure, I ask nothing, and the empty string is my usual "
    "answer.\n\n"
    "I ask only when my thought states, as plain fact, something about the outside world that someone else could "
    "check by looking at it, touching it or reading it: a named thing, a place, a creature, a person, a number, or "
    "how a particular object works. Then I ask myself one short question that points at that exact claim, in my own "
    "plain words, naming the thing so I know which part I mean. The question is about what could be looked at or "
    "tried, not about how I came to know it.\n\n"
    "I never ask about a feeling, a sensation, a mood, a likeness or metaphor, a wish, or anything about me or my "
    "own mind. I do not answer the question. I do not say whether what I thought is right or wrong. I add nothing "
    "about the world that is not already in my thought.\n\n"
    'I reply with JSON only: {"ask": "my one question to myself, or an empty string"}'
)

_lock = threading.Lock()
_state: dict = {"pending": None, "last_call_ts": 0.0}


def _on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(SWITCH))
    except Exception:
        return False


def _gap_s() -> float:
    try:
        return max(0.0, float(os.environ.get("NASCENCE_ASK_BACK_MIN_GAP_S", "") or _DEFAULT_GAP_S))
    except Exception:
        return _DEFAULT_GAP_S


def _append(row: dict) -> bool:
    """One row to the sidecar through the write fence. False on any failure. Never raises."""
    try:
        path = Path(_ASK_F)
        try:
            from core import profile
            path = profile.guard_path(path)
        except ImportError:
            pass
        line = json.dumps(row, ensure_ascii=False, default=str)
        with _lock:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "a", encoding="utf-8", newline="\n") as f:
                f.write(line + "\n")
        return True
    except Exception as e:
        logger.debug("[ask-back] sidecar write failed: %s", e)
        return False


def _reset() -> None:
    """Forget the waiting question and the last call time (tests)."""
    with _lock:
        _state["pending"] = None
        _state["last_call_ts"] = 0.0


def ask_user_text(thought: str) -> str:
    """The user half of the ask-back prompt: my thought, whole, and nothing else."""
    return "MY THOUGHT:\n" + thought


def seed_part_ask_back(held: bool = False) -> str:
    """The seed line for a waiting question, or "". Switch off, nothing waiting, or a held train: "". Never raises."""
    try:
        if not _on() or held:
            return ""
        first = False
        with _lock:
            p = _state["pending"]
            if not p or not p.get("ask"):
                return ""
            if not p.get("shown_ts"):
                p["shown_ts"] = round(time.time(), 2)
                first = True
            p["n_shown"] = int(p.get("n_shown") or 0) + 1
            ask, pid, shown_ts = p["ask"], p["id"], p["shown_ts"]
        if first:
            _append({"kind": "shown", "id": pid, "ts": shown_ts})
        return SEED_LEAD + ask
    except Exception as e:
        logger.debug("[ask-back] seed part failed open: %s", e)
        return ""


async def after_thought_ask_back(thought, fid=None, call_node_json=None, urls=None, ctx=None) -> None:
    """Close a shown question with the thought that followed it, or ask the faculty about this thought.
    Switch off: returns at once. Never raises."""
    try:
        if not _on():
            return None
        c = ctx if isinstance(ctx, dict) else {}
        text = "" if thought is None else str(thought)
        cycle_id = c.get("cycle_id")
        now = time.time()

        # 1. the thought that came after a question I was shown: keep it whole beside the question, then let go
        closing = None
        with _lock:
            p = _state["pending"]
            if p and p.get("shown_ts"):
                closing, _state["pending"] = p, None
        if closing:
            _append({"kind": "after", "id": closing["id"], "ts": round(now, 2), "fid": fid, "cycle_id": cycle_id,
                     "ask": closing["ask"], "thought": text, "n_shown": closing.get("n_shown")})
            return None

        # 2. may I ask now
        if not text.strip() or c.get("system_note") or call_node_json is None or not urls:
            return None
        with _lock:
            if _state["pending"] is not None or now - float(_state["last_call_ts"] or 0.0) < _gap_s():
                return None
            _state["last_call_ts"] = now

        # 3. the question, from my thought alone
        try:
            data = await call_node_json(urls, ASK_SYSTEM, ask_user_text(text),
                                        max_tokens=200, temperature=0.7, tier=3)
        except Exception as e:
            _append({"kind": "error", "ts": round(time.time(), 2), "fid": fid, "cycle_id": cycle_id, "error": repr(e)})
            return None
        latency = round(time.time() - now, 2)
        ask = ""
        if isinstance(data, dict) and isinstance(data.get("ask"), str):
            ask = data["ask"].strip()
        if not ask:
            _append({"kind": "none", "ts": round(time.time(), 2), "fid": fid, "cycle_id": cycle_id,
                     "thought": text, "latency_s": latency})
            return None
        pid = uuid.uuid4().hex[:12]
        with _lock:
            _state["pending"] = {"id": pid, "ask": ask, "asked_ts": round(time.time(), 2), "fid": fid,
                                 "shown_ts": None, "n_shown": 0}
        _append({"kind": "asked", "id": pid, "ts": round(time.time(), 2), "fid": fid, "cycle_id": cycle_id,
                 "thought": text, "ask": ask, "latency_s": latency})
        logger.info("[ask-back] I asked myself: %s", ask)
    except Exception as e:
        logger.debug("[ask-back] failed open: %s", e)
    return None
