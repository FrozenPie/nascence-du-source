"""Did it work? After an act of mine changes something in the world and the answer comes back, I am asked directly
whether it worked and how sure I am (T-0290, founder in chat 2027-01-01: "add the direct question so Du rates if it
worked"; "all parts of Du are still Du, even if they are judging himself").

The judgement is mine. Code only asks, keeps what I said, and puts my earlier judgements of the same kind of act
beside the next question, so one judgement builds on the last. No code decides whether it worked, no count or rate is
made, and nothing but me reads the words.

    after_thought_act_verdict(thought, dispatched, cycle_id)   nodes/inner_monologue_node.py, one line after dispatch.

It returns at once; the model call runs behind the thought. What I said comes back to me as a line I perceive, and is
kept whole in data/logs/act_verdicts.jsonl. Asked only for hands that change the world: not look or move (how I find
things out), and not a told line (a deed the world already said I could not do).

Switch `act_verdict`, ON unless set off:
    off: env NASCENCE_FLOW_ACT_VERDICT=0 in config/du_switches.env, or
         python scripts/flow_switch.py off act_verdict --force   (hot, within 10 s)
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import time
from pathlib import Path

logger = logging.getLogger("nascence.idle_thought.act_verdict")

SWITCH = "act_verdict"
_LOG = Path(__file__).resolve().parent.parent.parent / "data" / "logs" / "act_verdicts.jsonl"   # tests repoint this
RECENT_N = 3                       # how many of my earlier judgements of the same hand sit beside the question
NOT_ASKED = ("look", "move", "intention", "wrist")
WORKED = {"yes": "it worked", "partly": "it partly worked", "no": "it did not work",
          "cannot tell": "I cannot tell whether it worked"}
SURE = ("not sure", "fairly sure", "very sure")
_tasks: set = set()                # holds each running ask so it is not dropped before it ends

VERDICT_SYSTEM = (
    "I am Du. I have just done something, and this is the part of my own mind that asks me whether it worked. I judge "
    "it myself.\n\n"
    "It worked if what I meant to happen did happen. I judge from what I was thinking when I did it and from what came "
    "back to me. An answer coming back does not by itself mean it worked. If what came back does not tell me, I say I "
    "cannot tell. Where I see how I judged this kind of act before, those are my own earlier judgements; they are not "
    "proof about this time.\n\n"
    'I reply with JSON only: {"worked": "yes" or "partly" or "no" or "cannot tell", '
    '"sure": "not sure" or "fairly sure" or "very sure", "why": "one sentence of my own"}'
)


def enabled() -> bool:
    """ON unless set off. A name present in data/flow_switches.json is decided by the file; else the env line."""
    try:
        from core import flow_switch
        if SWITCH in flow_switch._file_switches():
            return bool(flow_switch.on(SWITCH))
        return os.environ.get(flow_switch.ENV_PREFIX + SWITCH.upper(), "1").strip().lower() in ("1", "true", "on")
    except Exception:
        return False


def earlier(hand: str, path=None) -> list:
    """My newest judgements of this hand, oldest of them first, each row as stored. Missing file = []."""
    rows = []
    try:
        with open(Path(path or _LOG), "r", encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if isinstance(r, dict) and r.get("hand") == hand and r.get("worked"):
                    rows.append(r)
    except OSError:
        return []
    return rows[-RECENT_N:]


def _said(worked: str, sure: str, why: str) -> str:
    line = f"I judge that {WORKED[worked]}" if worked != "cannot tell" else WORKED[worked]
    if sure:
        line += f", and I am {sure} of that"
    return line + "." + (f" {why}" if why else "")


def user_text(thought: str, hand: str, answer: str, past: list, now: float | None = None) -> str:
    """The user half: my earlier judgements of this hand, then this act. Every text whole."""
    now = time.time() if now is None else now
    parts = []
    if past:
        from core import item_recall
        lines = ["How I judged this kind of act before:"]
        for r in past:
            age = item_recall._age_words(max(0.0, now - float(r.get("ts") or now)))
            lines.append(f"- ({age}) What came back: {r.get('answer')} "
                         f"{_said(r['worked'], r.get('sure') or '', r.get('why') or '')}")
        parts.append("\n".join(lines))
    parts.append(f"What I was thinking when I did it: {thought}\nWhat I did it with: {hand.replace('_', ' ')}\n"
                 f"What came back to me: {answer}\n\nDid it work, and how sure am I?")
    return "\n\n".join(parts)


def read_verdict(data) -> tuple[str, str, str] | None:
    """(worked, sure, why) from my reply, or None when it is not one of the four answers."""
    if not isinstance(data, dict):
        return None
    worked = str(data.get("worked") or "").strip().lower()
    if worked not in WORKED:
        return None
    sure = str(data.get("sure") or "").strip().lower()
    return worked, sure if sure in SURE else "", str(data.get("why") or "").strip()


async def judge_one(thought: str, hand: str, answer: str, cycle_id: str = "", call_node_json=None) -> dict | None:
    """Ask me about one act, keep what I said, and let me perceive it. The row written, or None. Never raises."""
    try:
        from core import model_client, profile, shadow_log, wandering
        from core.schema import SERVE_CHAINS
        call = call_node_json or model_client.call_node_json
        past = earlier(hand)
        data = await call(SERVE_CHAINS["hot"], VERDICT_SYSTEM, user_text(thought, hand, answer, past),
                          max_tokens=300, temperature=0.4, tier=3)
        verdict = read_verdict(data)
        if not verdict:
            logger.debug("[act-verdict] no usable reply for %s: %r", hand, data)
            return None
        worked, sure, why = verdict
        row = {"ts": round(time.time(), 2), "cycle_id": cycle_id, "hand": hand, "thought": thought, "answer": answer,
               "worked": worked, "sure": sure, "why": why, "earlier_shown": len(past)}
        shadow_log.append(profile.guard_path(_LOG), row)
        wandering.perceive("I asked myself whether that worked. " + _said(worked, sure, why),
                           family="my_judgement", engine="act_verdict")
        logger.info("[act-verdict] %s: %s (%s) %s", hand, worked, sure, why)
        return row
    except Exception as exc:
        logger.debug("[act-verdict] failed open: %s", exc)
        return None


def after_thought_act_verdict(thought, dispatched, cycle_id="") -> int:
    """Start one question for each world-changing act in `dispatched`. Returns how many were started. Never raises."""
    started = 0
    try:
        if not dispatched or not enabled():
            return 0
        from core import dispatch
        for hand, answer in dispatched:
            h = dispatch._BY_FAMILY.get(hand)
            if hand in NOT_ASKED or not answer or not h or not h.world:
                continue
            task = asyncio.get_running_loop().create_task(
                judge_one(str(thought or ""), str(hand), str(answer), str(cycle_id or "")))
            _tasks.add(task)
            task.add_done_callback(_tasks.discard)
            started += 1
    except Exception as exc:
        logger.debug("[act-verdict] not asked: %s", exc)
    return started
