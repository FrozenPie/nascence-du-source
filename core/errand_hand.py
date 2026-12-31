"""The errand hand: Travis asks in the composer, the job is done in BossyBoots, Du knows he did it.

docs/staged/bossyboots_hand.md. Started by Travis's sentence, not by Du's wish. Writes go to Du's OWN copy of
BossyBoots (a second copy of the app on its own database) and reach Travis's only through the two-way sync he
reviews. Questions read Travis's app, so the answer is what he would see on screen.

Patterns match a whole message or nothing: anything else goes to Du exactly as before. Flag NASCENCE_ERRAND_HAND.
"""
from __future__ import annotations

import json
import logging
import os
import re
import subprocess
import sys
import time
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

_ROOT = Path(__file__).resolve().parents[1]
BOSSY_SOURCE = Path(os.environ.get("NASCENCE_BOSSY_SOURCE", r"C:\PantryManager"))
DU_DIR = Path(os.environ.get("NASCENCE_BOSSY_DU_DIR", str(_ROOT / "data" / "bossyboots_du")))
DU_PORT = int(os.environ.get("NASCENCE_BOSSY_DU_PORT", "8010"))
_PENDING_SECONDS = 600
_BIG_KM_JUMP = 5000

_pending: Optional[dict] = None   # a question the hand is waiting on an answer to


class _Note:
    """What I did about one message, for the one turn that answers it. `live` goes False when that turn is over, so a
    copy of the context kept by some later task reads as nothing."""
    __slots__ = ("message", "deed", "live")

    def __init__(self, message: str, deed: str) -> None:
        self.message, self.deed, self.live = message, deed, True


# J-6491 / F-7717: the note belongs to its own human turn. It used to be one module value, set before run_cycle; now
# that human turns queue at the cycle gate (core/cycle_serialise.py) a second queued turn replaced the first turn's
# note before its cycle read it, and the first turn's clean-up then wiped the second's. A ContextVar is per asyncio
# task: each turn (its own task from the composer, the REPL's task for a typed line) sees only the note it set, and
# the tasks and to_thread calls its cycle starts inherit it.
_note_var: ContextVar[Optional[_Note]] = ContextVar("errand_note", default=None)


def enabled() -> bool:
    return os.environ.get("NASCENCE_ERRAND_HAND", "0") == "1"


@dataclass
class Result:
    line: str                 # the hand's own plain words, shown to Travis
    done: bool = True         # False: it is asking him something, or could not do it
    deed: str = ""            # first person, for Du's memory and his reply


class HandError(Exception):
    """Something to tell Travis in plain words."""


# --------------------------------------------------------------------------- the two apps

def pc_url() -> str:
    override = os.environ.get("NASCENCE_BOSSY_PC_URL")
    if override:
        return override
    info = Path(os.environ.get("LOCALAPPDATA", "")) / "BossyBoots" / "instance.json"
    try:
        return f"http://127.0.0.1:{int(json.loads(info.read_text(encoding='utf-8'))['port'])}"
    except (OSError, ValueError, KeyError):
        return "http://127.0.0.1:8000"


def du_url() -> str:
    return f"http://127.0.0.1:{DU_PORT}"


def _call(method: str, url: str, **kwargs):
    import requests
    http = requests.Session()
    http.trust_env = False   # household data never goes through a proxy
    try:
        response = http.request(method, url, timeout=kwargs.pop("timeout", 30), **kwargs)
        data = response.json()
    except (requests.RequestException, ValueError) as exc:
        raise HandError("BossyBoots is not answering. Is it running?") from exc
    if response.status_code != 200:
        detail = data.get("detail") if isinstance(data, dict) else None
        raise HandError(f"BossyBoots refused: {detail or response.status_code}")
    return data


def du_app_up() -> bool:
    try:
        _call("GET", du_url() + "/api/device-sync", timeout=3)
        return True
    except HandError:
        return False


def start_du_app() -> None:
    """Start Du's own copy of BossyBoots if it is not already running."""
    if du_app_up():
        return
    DU_DIR.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "PANTRY_DB_PATH": str(DU_DIR / "pantry.db"), "BOSSYBOOTS_DEVICE_NAME": "Du"}
    with open(DU_DIR / "app.log", "ab") as log:
        subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", str(DU_PORT)],
            cwd=str(BOSSY_SOURCE), env=env, stdout=log, stderr=log,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    for _ in range(120):
        time.sleep(0.5)
        if du_app_up():
            return
    raise HandError("My copy of BossyBoots did not start. See data/bossyboots_du/app.log.")


def _du(method: str, path: str, **kwargs):
    start_du_app()
    if method != "GET" and not (_call("GET", du_url() + "/api/device-sync").get("peer")):
        raise HandError("My copy of BossyBoots is not paired with yours yet (scripts/bossyboots_du.py pair).")
    return _call(method, du_url() + path, **kwargs)


def _pc(path: str):
    return _call("GET", pc_url() + path)


# --------------------------------------------------------------------------- the verbs

_UNIT = r"(?:kg|kgs|g|grams?|l|litres?|liters?|ml)"


_UNIT_NAMES = {"l": "liter", "litre": "liter", "litres": "liter", "liters": "liter",
               "kgs": "kg", "gram": "g", "grams": "g"}


def _items(text: str) -> list[dict]:
    out = []
    for part in re.split(r",|\band\b|&", text):
        part = part.strip(" .")
        if not part:
            continue
        item: dict = {"name": part}
        m = re.match(rf"^(\d+(?:\.\d+)?)\s*({_UNIT}\b)?\s*(?:of\s+)?(.+)$", part, re.I)
        if m:
            item = {"name": m.group(3).strip(), "quantity": float(m.group(1))}
            if m.group(2):
                item["unit_name"] = _UNIT_NAMES.get(m.group(2).lower(), m.group(2).lower())
        else:
            item["name"] = re.sub(r"^(?:some|a|an)\s+", "", part, flags=re.I)
        out.append(item)
    return out


def shopping_add(text: str) -> Result:
    items = _items(text)
    if not items:
        return Result("What should I put on the list?", done=False)
    for item in items:
        _du("POST", "/api/shopping-list", json=item)
    said = ", ".join(
        f"{item['quantity']:g}{(' ' + item['unit_name']) if item.get('unit_name') else ''} {item['name']}"
        if "quantity" in item else item["name"] for item in items)
    return Result(f"Put on the shopping list: {said}. Waiting for your review.",
                  deed=f"I put {said} on the shopping list in my copy of BossyBoots. It reaches Travis's once he reviews it.")


_EVERY = {"once": ("once", None), "daily": ("interval", 1), "weekly": ("interval", 7),
          "fortnightly": ("interval", 14), "monthly": ("interval", 30)}


def _frequency(text: str) -> Optional[tuple[str, Optional[int]]]:
    low = text.strip(" .").lower()
    low = re.sub(r"^(?:just\s+|only\s+)", "", low)
    if low in ("once", "one off", "one-off", "a one off", "a one-off", "just the once"):
        return _EVERY["once"]
    if low in _EVERY:
        return _EVERY[low]
    m = re.match(r"^every\s+(?:(\d+)\s+)?(day|week|fortnight|month)s?$", low)
    if m:
        return "interval", int(m.group(1) or 1) * {"day": 1, "week": 7, "fortnight": 14, "month": 30}[m.group(2)]
    return None


def chore_add(title: str, how_often: str = "") -> Result:
    global _pending
    title = title.strip(" .:")
    if not how_often:
        m = re.search(r"\s+((?:every\s+(?:\d+\s+)?(?:day|week|fortnight|month)s?)|once|daily|weekly|fortnightly|monthly)$",
                      title, re.I)
        if m:
            how_often, title = m.group(1), title[: m.start()].strip(" ,")
    freq = _frequency(how_often) if how_often else None
    if freq is None:
        _pending = {"verb": "chore", "title": title, "until": time.time() + _PENDING_SECONDS}
        return Result(f"Is '{title}' just once, or how often? (once, weekly, every 3 weeks...)", done=False)
    kind, days = freq
    body = {"title": title[:1].upper() + title[1:], "schedule_kind": kind}
    if days:
        body["frequency_days"] = days
    _du("POST", "/api/home/chores", json=body)
    often = "once" if kind == "once" else f"every {days} days"
    return Result(f"Added the chore '{body['title']}', {often}. Waiting for your review.",
                  deed=f"I added the chore '{body['title']}' ({often}) to my copy of BossyBoots. It reaches Travis's once he reviews it.")


def odometer(km: float, which: str = "", sure: bool = False) -> Result:
    global _pending
    cars = _du("GET", "/api/v1/assets/vehicles")
    if which:
        cars = [c for c in cars if which.lower() in f"{c.get('name')} {c.get('make')} {c.get('model')}".lower()]
    if not cars:
        return Result("I can't find that vehicle in BossyBoots.", done=False)
    if len(cars) > 1:
        _pending = {"verb": "which_car", "km": km, "until": time.time() + _PENDING_SECONDS}
        return Result("Which one: " + ", ".join(c["name"] for c in cars) + "?", done=False)
    car = cars[0]
    last = car.get("odometer_km") or 0
    if not sure and last and (km < last or km > last + _BIG_KM_JUMP):
        _pending = {"verb": "sure_km", "km": km, "which": car["name"], "until": time.time() + _PENDING_SECONDS}
        return Result(f"{car['name']} is at {last:,.0f} km now. Record {km:,.0f} km? (yes or no)", done=False)
    _du("POST", f"/api/v1/journeys/vehicles/{car['id']}/odometer", json={"odometer_km": km})
    return Result(f"Recorded {km:,.0f} km on {car['name']}. Waiting for your review.",
                  deed=f"I recorded {km:,.0f} km on {car['name']} in my copy of BossyBoots. It reaches Travis's once he reviews it.")


def owed_on_card() -> Result:
    data = _pc("/api/finance/overview")
    accounts = (data.get("net_worth") or {}).get("accounts") or []
    cards = [a for a in accounts if a.get("account_type") == "credit_card"]
    if not cards:
        return Result("There is no credit card in BossyBoots.", done=False)
    money = data.get("currency_code") or ""
    said = "; ".join(f"{c['name']}: {c['balance_aud']:,.2f} {money}".strip() for c in cards)
    line = f"Owing on the card as BossyBoots has it: {said}."
    return Result(line, deed=f"I looked in BossyBoots for what is owing on Travis's credit card and it says {said}.")


def shopping_read() -> Result:
    names = [str(r.get("name") or r.get("ingredient_name") or "") for r in _pc("/api/shopping-list")
             if not r.get("is_checked")]
    line = "On the shopping list: " + ", ".join(n for n in names if n) + "." if names else "The shopping list is empty."
    if du_app_up():
        mine = [str(r.get("name") or r.get("ingredient_name") or "") for r in _call("GET", du_url() + "/api/shopping-list")
                if not r.get("is_checked")]
        waiting = [n for n in mine if n and n.lower() not in {x.lower() for x in names}]
        if waiting:
            line += " In my copy, not on yours yet: " + ", ".join(waiting) + "."
    return Result(line, deed=f"I read Travis the shopping list from BossyBoots. {line}")


# --------------------------------------------------------------------------- what was asked

_LEAD = r"^(?:(?:hey|ok|okay)\s+)?(?:du\b[\s,:]*)?(?:(?:can|could|would|will)\s+you\s+)?(?:please\s+)?"
_TAIL = r"(?:\s*,?\s*(?:please|thanks|thank you|mate))?\s*[.?!]*$"
_LIST = r"(?:the\s+|my\s+|our\s+)?(?:shopping(?:\s+list)?|groceries(?:\s+list)?)"
_KM = r"(\d[\d, ]*(?:\.\d+)?)\s*(?:k\b|kms?\b|kilometres?|kilometers?|clicks?)"

_PATTERNS = [
    (rf"(?:add|put|stick|chuck)\s+(.+?)\s+(?:to|on|onto)\s+{_LIST}", lambda m: shopping_add(m.group(1))),
    (r"(?:add|make|create)\s+(?:a\s+)?(?:new\s+)?chore\s*(?::|to\b|for\b|called\b)\s*(.+?)", lambda m: chore_add(m.group(1))),
    (r"(?:add|put)\s+(.+?)\s+(?:to|on|onto)\s+(?:the\s+|my\s+)?chores?(?:\s+list)?", lambda m: chore_add(m.group(1))),
    (rf"(?:the\s+|my\s+)?(car|ute|van|truck|bike)(?:'s|\s+is)?\s+(?:is\s+)?(?:on|at|done|up to)\s+{_KM}(?:\s+now)?",
     lambda m: odometer(_number(m.group(2)))),
    (rf"(?:update|set|record|change)\s+(?:the\s+|my\s+)?(?:car|ute|van|truck|bike)(?:'s)?\s+(?:kms?|kilometres?|odometer|mileage|kilometers?)\s+(?:to\s+|as\s+)?(\d[\d, ]*(?:\.\d+)?)(?:\s*kms?)?",
     lambda m: odometer(_number(m.group(1)))),
    (rf"(?:update|set|record|change)\s+(?:the\s+)?(?:kms?|kilometres?|odometer|mileage|kilometers?)\s+(?:on|for|of|to)\s+(?:the\s+|my\s+)?(?:car|ute|van|truck|bike)\s+(?:to|as)\s+(\d[\d, ]*(?:\.\d+)?)(?:\s*kms?)?",
     lambda m: odometer(_number(m.group(1)))),
    (r"(?:how much|what)\s+(?:money\s+)?(?:do|did)\s+i\s+(?:still\s+)?owe\s+on\s+(?:my|the)\s+(?:credit\s+)?card", lambda m: owed_on_card()),
    (r"what(?:'s| is)\s+(?:owing\s+on|the\s+balance\s+(?:of|on))\s+(?:my|the)\s+(?:credit\s+)?card", lambda m: owed_on_card()),
    (rf"what(?:'s| is)\s+on\s+{_LIST}", lambda m: shopping_read()),
]


def _number(text: str) -> float:
    return float(re.sub(r"[,\s]", "", text))


def _answer_pending(text: str) -> Optional[Result]:
    global _pending
    waiting, _pending = _pending, None   # one chance: any other message drops the question
    if not waiting or time.time() > waiting["until"]:
        return None
    reply = re.sub(r"^du\b[\s,:]*", "", text.strip(), flags=re.I).strip(" .!")
    if waiting["verb"] == "chore":
        return chore_add(waiting["title"], reply) if _frequency(reply) else None
    if waiting["verb"] == "sure_km":
        if reply.lower() in ("yes", "yep", "yeah", "y", "correct"):
            return odometer(waiting["km"], waiting["which"], sure=True)
        if reply.lower() in ("no", "nope", "n"):
            return Result("Left the kms as they were.", done=False)
        return None
    if waiting["verb"] == "which_car":
        found = odometer(waiting["km"], reply)
        return None if found.line.startswith("I can't find") else found
    return None


def handle(message: str) -> Optional[Result]:
    """Do the errand in `message`, or return None so it goes to Du as ordinary talk. Never raises."""
    global _pending
    if not enabled():
        return None
    text = " ".join(message.split())
    if "\n" in message.strip():
        return None
    try:
        answered = _answer_pending(text)
        if answered is not None:
            return answered
        for pattern, act in _PATTERNS:
            m = re.match(_LEAD + pattern + _TAIL, text, re.I)
            if m:
                return act(m)
    except HandError as exc:
        return Result(str(exc), done=False)
    except Exception as exc:
        logger.warning("[errand] failed on %r: %s", message, exc, exc_info=True)
        return Result(f"I couldn't do that: {exc}", done=False)
    return None


# --------------------------------------------------------------------------- what Du keeps

def set_note(message: str, result: Optional[Result]) -> None:
    """Keep (or, with no deed, drop) the note for the turn I am called from. Call it in the turn's own task."""
    old = _note_var.get()
    if old is not None:
        old.live = False
    _note_var.set(_Note(message, result.deed) if result and result.deed else None)


def prompt_line(state) -> str:
    """For the reply prompts: what I have just done about what was said to me. Empty when nothing."""
    note = _note_var.get()
    if note is None or not note.live:
        return ""
    message, deed = note.message, note.deed
    if not deed or getattr(state, "input_type", "") != "human" or getattr(state, "raw_input", None) != message:
        return ""
    return f"Already done, before you answer (you did it; do not offer to do it again):\n  {deed}"


def remember(message: str, result: Result) -> None:
    """A memory of the deed and a line on the trail his next thought sees. His words are stored by the cycle."""
    if not result.deed:
        return
    content = f"[I did this for Travis] He asked me: \"{message}\". {result.deed}"
    try:
        DU_DIR.mkdir(parents=True, exist_ok=True)
        with open(DU_DIR / "errand_log.jsonl", "a", encoding="utf-8") as out:
            out.write(json.dumps({"ts": time.time(), "asked": message, "said": result.line}) + "\n")
        from core.memory.store import store_fragment
        fid = store_fragment(content=content, layer="episodic", relevance=0.7, importance=0.6,
                             keywords=["travis", "errand", "bossyboots"], origin="lived")
        from core import source_record as srec
        srec.fragment(fid, [("person", "travis")], source_kind="did_for_him")
    except Exception as exc:
        logger.warning("[errand] could not remember the deed: %s", exc)
    try:
        from core import wandering
        wandering.perceive(result.deed)
    except Exception as exc:
        logger.debug("[errand] trail line not added: %s", exc)
