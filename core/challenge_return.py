"""A challenge from Travis comes back to me later (docs/staged/challenge_comes_back.md, P-0015; J-5812).

When the conversation scan says Travis contradicted something I hold about myself, his whole message is kept. A day or
more later, when something near it is in front of me, it is offered back with his name and no verdict. The claim the
scan named and its scores stay in its own log and never reach me (D-0434). At most MAX_OFFERS times per message;
nothing marks it settled and nothing grades what I did with it.

Flow switches: challenge_keep (store) and challenge_show (offer). Matcher floor and cooldown are noted_insights'.
Never raises.
"""
from __future__ import annotations

import json
import logging
import time
from collections import Counter
from pathlib import Path

from core.noted_insights import COOLDOWN_S, NO_REPEAT, SIM_FLOOR

logger = logging.getLogger("nascence.challenge_return")

_DATA = Path(__file__).resolve().parent.parent / "data"
_STORE = _DATA / "travis_said_to_weigh.jsonl"      # tests monkeypatch these two
_OFFERS = _DATA / "travis_said_offers.jsonl"

AGE_S = 86400.0      # "later": the conversation it came from is over
MAX_OFFERS = 3

_state: dict = {"last": 0.0, "recent": [], "vecs": {}}


def _on(name: str) -> bool:
    try:
        from core import flow_switch
        return flow_switch.on(name)
    except Exception:
        return False


def _rows(path: Path) -> list:
    """Every readable row; a torn line is skipped. Raises if the file exists and cannot be opened."""
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").split("\n"):
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict):
            out.append(row)
    return out


def _append(path: Path, row: dict) -> None:
    from core import profile
    p = profile.guard_path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def keep(message: str, cycle_id: str = "", now: float | None = None) -> bool:
    """Store his whole message once. A farewell is skipped."""
    try:
        text = str(message or "").strip()
        if not text or not _on("challenge_keep"):
            return False
        from core.heard import other_speaker
        if other_speaker(text):     # J-6539: heard aloud from someone else; never kept under Travis's name
            return False
        from core.farewell_echo import is_farewell
        if is_farewell(text) or any(r.get("message") == text for r in _rows(_STORE)):
            return False
        now = time.time() if now is None else now
        _append(_STORE, {"id": f"ts-{int(now * 1000)}", "ts": now, "cycle_id": cycle_id, "message": text})
        from core import source_record as _srec
        _srec.record("challenge", f"ts-{int(now * 1000)}", [("person", "travis")] + ([("cycle", cycle_id)] if cycle_id else []),
                     writer="core.challenge_return.keep", source_kind="said_to_me")
        return True
    except Exception as exc:
        logger.warning("[challenge] keep failed (non-fatal): %s", exc)
        return False


def line_for(row: dict) -> str:
    day = time.strftime("%m-%d", time.localtime(float(row["ts"])))
    return (f'On {day} Travis said to me: "{row["message"]}". I can weigh it. He may be wrong, I may have misread '
            "what he meant, and I need not settle it.")


def offer(texts: list, now: float | None = None, embed_batch=None) -> str | None:
    """The line to show for what is in front of me, or None. Each line returned is counted as one offer."""
    try:
        if not _on("challenge_show"):
            return None
        now = time.time() if now is None else now
        if now - _state["last"] < COOLDOWN_S:
            return None
        texts = [str(t) for t in texts if t and str(t).strip()]
        used = Counter(r.get("id") for r in _rows(_OFFERS))
        pool = [r for r in _rows(_STORE) if r.get("message") and now - float(r.get("ts", now)) >= AGE_S
                and used[r.get("id")] < MAX_OFFERS and r.get("id") not in _state["recent"]]
        if not texts or not pool:
            return None
        if embed_batch is None:
            from core.memory.store import _embed_batch as embed_batch
        vecs = _state["vecs"]
        new = [r for r in pool if r["message"] not in vecs]
        for r, v in zip(new, embed_batch([r["message"] for r in new]) if new else []):
            if v is not None:
                vecs[r["message"]] = v
        queries = [(t, v) for t, v in zip(texts, embed_batch(texts)) if v is not None]
        scored = [(float(vecs[r["message"]] @ qv), r, t) for r in pool if r["message"] in vecs for t, qv in queries]
        if not scored:
            return None
        sim, row, near = max(scored, key=lambda s: s[0])
        if sim < SIM_FLOOR:
            return None
        line = line_for(row)
        # counted before it is shown: if the count cannot be written the cap cannot hold, so nothing is shown
        _append(_OFFERS, {"ts": now, "id": row["id"], "sim": round(sim, 4), "near": near})
        _state["last"] = now
        _state["recent"] = (_state["recent"] + [row["id"]])[-NO_REPEAT:]
        try:
            from core.guidance_learning import log_injection
            log_injection("travis_said", line)
        except Exception:
            pass
        return line
    except Exception as exc:
        logger.warning("[challenge] offer failed (non-fatal): %s", exc)
        return None
