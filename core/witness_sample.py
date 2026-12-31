"""Tier-3 witness probe, Path 2: proactive sampling (J-6774, D-1732).

Design: docs/reviews/epistemics_path2_design_2026-12-28.md. Some of my answered cycles are sampled after the
stability check: an outside model (command-r7b) answers the same question blind, then says whether the two answers
AGREE, CONTRADICT or are NOT CHECKABLE.

THE RULE: the verdict is another model's idea of what is true. It goes to the observer log only
(core/observer_sink, data/observer/judge_verdicts.jsonl, site "witness_sample"), which no prompt and no judge reads.
Nothing here writes capability_beliefs.json or accuracy_observations.jsonl, and no other switch can change that.

Switch `witness_sample` (core/flow_switch.py), default off. Path 1 (correction-triggered, J-1343) is removed.
Stop rule: read at 50 rows.
"""
from __future__ import annotations

import asyncio
import datetime
import json
import logging
import re
import time

logger = logging.getLogger("nascence.witness_sample")

SWITCH = "witness_sample"
SITE = "witness_sample"
PID = "P-0041"
# Single endpoint, never a serve chain: a chain fails over to the hot lane, which wrote the answer being witnessed
# (F-1907). A down Ramses means the sample is skipped. The model is named so the seat resolver cannot move it.
WITNESS_URL = "http://LAN-HOST:11441"     # command-r7b, Ramses 3070
WITNESS_MODEL = "command-r7b"

DOMAINS = frozenset({"science", "history_culture", "factual_recall", "language_translation", "mathematics"})
VERDICTS = ("AGREE", "CONTRADICT", "NOT CHECKABLE")
_HYPOTHETICAL = re.compile(r"\W*(if|would|could|might)\b", re.IGNORECASE)
MIN_ASSERTIONS = 2
DAY_CAP = 3
_QUEUE_MAX = 50
_INTERVAL = 120.0       # seconds between checks, as the stability engine
_IDLE_SECS = 60.0       # only probe after this long without human input
_ANSWER_MAXTOK = 160
_VERDICT_MAXTOK = 300

ANSWER_SYSTEM = ("Answer the question as accurately and concisely as you can, in one or two "
                 "sentences. If you are not sure, say you are not sure.")
COMPARE_SYSTEM = (
    "You are given one question and two answers to it, written separately. Say whether the two answers conflict "
    "on a matter of fact. Choose one verdict:\n"
    "NOT CHECKABLE: outside facts do not settle the question (it is personal, imaginary, a matter of opinion or "
    "symbol, or about one private scene), or one of the answers states no fact to compare. Decide this first.\n"
    "AGREE: the facts the two answers state can all be true together. Different wording, length, emphasis or "
    "amount of detail is not a conflict, and one answer saying more than the other is not a conflict.\n"
    "CONTRADICT: a fact stated in one answer cannot be true if a fact stated in the other is true.\n"
    "First write what each answer states, then compare those two statements.\n"
    "Reply in exactly five lines:\n"
    "Answer 1 states: the fact it states, or nothing factual\n"
    "Answer 2 states: the fact it states, or nothing factual\n"
    "Reason: one sentence\n"
    "Verdict: AGREE, CONTRADICT or NOT CHECKABLE\n"
    "Confidence: a number from 0 to 1")

_queue: list[dict] = []
_attempts: dict[str, int] = {}


def _on() -> bool:
    try:
        from core import flow_switch
        return flow_switch.on(SWITCH)
    except Exception:
        return False


def eligible(question: str, domains, n_assert: int, n_abstain: int) -> bool:
    """A claim was made (at least two asserting resamples, none abstaining), in a domain with outside facts, and the
    question is not a supposition."""
    q = (question or "").strip()
    return bool(q and n_assert >= MIN_ASSERTIONS and n_abstain == 0 and DOMAINS.intersection(domains or ())
                and not _HYPOTHETICAL.match(q))


def _day(ts: float) -> str:
    return datetime.date.fromtimestamp(ts).isoformat()


def _used_today() -> int:
    """Samples already taken today: the larger of the sink's rows (survives a restart) and this run's attempts."""
    today, rows = _day(time.time()), 0
    try:
        from core import observer_sink
        with open(observer_sink._SINK_F, encoding="utf-8") as f:
            for line in f:
                if SITE not in line:
                    continue
                try:
                    r = json.loads(line)
                    rows += r.get("site") == SITE and _day(float(r["ts"])) == today
                except Exception:
                    continue
    except OSError:
        pass
    return max(rows, _attempts.get(today, 0))


def offer(item: dict, n_assert: int, n_abstain: int, stability: float) -> bool:
    """Called by the stability engine when a check has finished. Queues the cycle if the switch is on, the cycle is
    eligible and today's cap has room. Never raises."""
    try:
        if not _on() or not (item.get("answer") or "").strip():
            return False
        if not eligible(item.get("question", ""), item.get("domains"), n_assert, n_abstain):
            return False
        if _used_today() + len(_queue) >= DAY_CAP:
            return False
        _queue.append({"cycle_id": item.get("cycle_id", ""), "question": item["question"],
                       "answer": item["answer"].strip(), "domains": list(item["domains"]),
                       "stability": round(float(stability), 3)})
        del _queue[:-_QUEUE_MAX]
        logger.info("[witness] queued cycle=%s domains=%s", item.get("cycle_id", ""), item.get("domains"))
        return True
    except Exception as exc:
        logger.debug("[witness] offer failed (non-fatal): %s", exc)
        return False


def parse_verdict(raw: str) -> dict:
    """{verdict, reason, confidence, raw}, from the line reply asked for by COMPARE_SYSTEM. The verdict is read from the `Verdict:` line,
    else from the start of the first line (command-r7b often answers `CONTRADICT: why`). Neither: UNPARSED."""
    text = (raw or "").replace("*", "").strip()
    out = {"verdict": "UNPARSED", "reason": "", "confidence": None, "raw": raw or ""}
    names = r"(NOT[ _]CHECKABLE|CONTRADICT|AGREE)(?![A-Z])"
    m = (re.search(r"^\s*verdict\s*[:\-]\s*" + names, text, re.IGNORECASE | re.MULTILINE)
         or re.match(names, text, re.IGNORECASE))
    if m:
        out["verdict"] = m.group(1).upper().replace("_", " ")
    r = re.search(r"^\s*reason\s*:\s*(.+)$", text, re.IGNORECASE | re.MULTILINE)
    out["reason"] = r.group(1).strip() if r else ""
    c = re.search(r"^\s*confidence\s*:\s*([01](?:\.\d+)?)", text, re.IGNORECASE | re.MULTILINE)
    out["confidence"] = float(c.group(1)) if c else None
    return out


async def probe(item: dict) -> bool:
    """One sample: blind answer, then comparison, then one observer row. False = skipped. Never fails over."""
    from core import model_client, observer_sink
    try:
        if model_client.lane_is_tripped(WITNESS_URL, note_skip=True):
            logger.info("[witness] witness lane breaker open, sample skipped")
            return False
    except Exception:
        pass
    today = _day(time.time())
    _attempts[today] = _attempts.get(today, 0) + 1
    try:
        witness = await model_client.call_node(
            WITNESS_URL, ANSWER_SYSTEM, item["question"], model_override=WITNESS_MODEL,
            max_tokens=_ANSWER_MAXTOK, temperature=0.2, json_mode=False, tier=3)
        if not (witness or "").strip():
            logger.info("[witness] witness returned nothing, sample skipped")
            return False
        user = (f"Question:\n{item['question']}\n\nAnswer 1:\n{item['answer']}\n\n"
                f"Answer 2:\n{witness.strip()}")
        raw = await model_client.call_node(
            WITNESS_URL, COMPARE_SYSTEM, user, model_override=WITNESS_MODEL,
            max_tokens=_VERDICT_MAXTOK, temperature=0.0, json_mode=False, tier=3)
    except Exception as exc:
        logger.info("[witness] witness call failed, sample skipped: %s", exc)
        return False
    compare = parse_verdict(raw)
    ok = observer_sink.observe(PID, compare["verdict"],
                               {**item, "witness_answer": witness.strip(), "compare": compare,
                                "witness_model": WITNESS_MODEL}, site=SITE)
    logger.info("[witness] cycle=%s verdict=%s logged=%s", item.get("cycle_id", ""), compare["verdict"], ok)
    return ok


async def run_loop(state) -> None:
    """Background loop: when I am idle, take one queued sample."""
    while True:
        try:
            await asyncio.sleep(_INTERVAL)
            if not _queue or not _on():
                continue
            if time.time() - getattr(state, "last_human_ts", 0.0) < _IDLE_SECS:
                continue
            if getattr(state, "interrupt_requested", False):
                continue
            await probe(_queue.pop(0))
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logger.debug("[witness] loop error (non-fatal): %s", exc)
