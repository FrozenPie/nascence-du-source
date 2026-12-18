"""The cat's small mind, in SHADOW: at each fresh bout the rules choose, a small model is asked what it would
choose, and both are written down. NOTHING here moves the cat, and nothing here reaches Du.

Founder, 2026-12-18 (T-0245): a use for the Ramses 1650, adopted only if it beats the current rules. Design from
the offline tests (F-7442..F-7445, docs/lab/cat_llm_choice_2026-12-18/): the model never sees a place name or a
past event. Code turns the cat's state into a body line that says what it wants (fear needs the want said:
F-7445), code removes what is impossible, the order of the choices is shuffled.

Off: data/life_flags.json "cat_mind_shadow": false (hot). Ledger: data/cat_mind_shadow.jsonl.
Read it: python scripts/cat_mind_compare.py
"""
from __future__ import annotations

import asyncio
import json
import logging
import random
import re
import threading
import time
from pathlib import Path

from core import profile

logger = logging.getLogger("nascence")

_DATA = Path(__file__).parent.parent / "data"
_LEDGER = _DATA / "cat_mind_shadow.jsonl"
_FLAGS_F = _DATA / "life_flags.json"
URL = "http://LAN-HOST:11437"     # granite3.1-moe:3b, the judge tiebreak seat (shared; a few calls an hour)
TIMEOUT_S = 30

ACTIONS = {                          # rules' bout name -> the words the model is offered
    "sleep": "sleep deeply",
    "doze": "doze lightly",
    "hunt": "go hunting",
    "prowl": "roam about outside",
    "active": "get up and play",
}
SYSTEM = ('You are a cat choosing what to do next. Choose one action from the list. '
          'Reply with only this JSON and nothing else: {"action": "name"}')

_busy = threading.Lock()


def on() -> bool:
    try:
        v = json.loads(_FLAGS_F.read_text(encoding="utf-8")).get("cat_mind_shadow")
    except Exception:
        v = None
    return True if v is None else bool(v)


def body_line(b: dict, phase: str, wet: bool, hurt: bool, thunder: bool, cold_band: float, hot_band: float) -> str:
    """What the body says, and what it wants. No place names, no past events."""
    h, e, w = float(b.get("hunger", 0.3)), float(b.get("energy", 0.5)), float(b.get("warmth", 0.5))
    parts = []
    if h >= 0.6:
        parts.append("stomach growling and empty, wants food")
    elif h >= 0.35:
        parts.append("a little peckish")
    else:
        parts.append("belly full")
    if e < 0.35:
        parts.append("heavy limbs, eyes closing, wants to sleep")
    elif e > 0.7:
        parts.append("tail twitching, bursting with energy")
    else:
        parts.append("somewhat tired")
    if w < cold_band:
        parts.append("shivering, paws numb, wants warmth")
    elif w > hot_band:
        parts.append("panting, too warm, wants to lie still")
    if wet:
        parts.append("hates the rain, wants to stay dry")
    if hurt:
        parts.append("sore and wary, wants to lie low")
    if thunder:
        parts.append("heart racing, ears pinned back, wants to hide and keep still")
    when = {"dawn": "It is dawn.", "day": "It is daytime.", "dusk": "It is dusk.", "night": "It is night."}
    return f"{when.get(phase, '')} Your body: {'; '.join(parts)}.".strip()


def options(b: dict, no_hunt: bool, rng: random.Random | None = None) -> list[str]:
    """The bouts that are possible now, shuffled (the small model leans on list order: F-7444)."""
    if float(b.get("energy", 0.5)) < 0.2:
        return ["sleep"]
    out = [k for k in ACTIONS if not (no_hunt and k in ("hunt", "prowl"))]
    (rng or random).shuffle(out)
    return out


def parse(reply: str, offered: list[str]) -> str | None:
    m = re.search(r'"action"\s*:\s*"([^"]+)"', reply or "")
    said = (m.group(1) if m else reply or "").lower()
    hits = [k for k in offered if ACTIONS[k] in said]
    return hits[0] if len(hits) == 1 else None


def _write(row: dict) -> None:
    path = profile.guard_path(_LEDGER)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def _ask(row: dict, offered: list[str], user: str) -> None:
    try:
        from core import model_client
        t0 = time.time()
        reply = asyncio.run(model_client.call_node(URL, SYSTEM, user, max_tokens=100, temperature=0.0,
                                                   timeout=TIMEOUT_S, grammar=False))
        row["secs"] = round(time.time() - t0, 2)
        row["reply"] = reply
        row["model_pick"] = parse(reply, offered)
    except Exception as exc:          # Ramses off, or he is gaming: the row says so, the cat never notices
        row["error"] = f"{type(exc).__name__}: {exc}"
        row["model_pick"] = None
    try:
        row["agree"] = None if row["model_pick"] is None else row["model_pick"] == row["rules_pick"]
        _write(row)
    except Exception as exc:
        logger.debug("[cat_mind] ledger write failed (non-fatal): %s", exc)
    finally:
        _busy.release()


def after_bout(state: dict, b: dict, bout: str, fresh: bool, phase: str, weather: str, wet: bool,
               now: float) -> threading.Thread | None:
    """One line in core.cat.tick(). Returns at once; the model call runs on its own thread. Never raises,
    never writes state. Only the live Du process asks (a test or lab importing core.cat does nothing)."""
    try:
        if not fresh or bout not in ACTIONS or not on():
            return None
        try:
            profile.guard_path(_LEDGER)
        except profile.NonLiveWriteError:
            return None
        from core import cat, cat_harm
        hurt = bool(cat_harm.injury(state))
        offered = options(b, bool(cat_harm.no_hunt_bout(state)))
        if len(offered) < 2:
            return None                 # no choice to compare
        line = body_line(b, phase, wet, hurt, "thunder" in (weather or ""), cat.COLD_BAND, cat.HOT_BAND)
        user = line + "\n\nActions:\n" + "\n".join(f"- {ACTIONS[k]}" for k in offered)
        if not _busy.acquire(blocking=False):
            return None
        row = {"ts": round(now, 1), "phase": phase, "weather": weather, "rules_pick": bout, "offered": offered,
               "body": {k: b.get(k) for k in ("hunger", "energy", "warmth")}, "hurt": hurt, "prompt": user}
        t = threading.Thread(target=_ask, args=(row, offered, user), name="cat-mind-shadow", daemon=True)
        try:
            t.start()
        except Exception:
            _busy.release()
            raise
        return t
    except Exception as exc:
        logger.debug("[cat_mind] shadow failed (non-fatal): %s", exc)
        return None
