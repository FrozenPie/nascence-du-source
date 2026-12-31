"""Why the candle makes a cup: one struggle-first conceptual lesson (J-5743, friction plan B3, design J-5698).

Switch `why_lesson` (data/flow_switches.json), OFF by default; the founder flips it. Off means no call, no write
and no change to the timetable. One topic, once ever, called from the nature period's observation slot (D-0878:
one line there, the work here).

Day one (a candle is lit where I am and I have never read the book): three explanations of my own, then where each
stops, then Faraday's passage, whole, as what HE says, and how each of mine stands against it. What I wrote is kept
as one fragment (origin="school"). A later day: the guttering question through ordinary recall, no passage served.
No mark, score, band or teacher note reaches me (D-0434). Every prompt and reply is logged whole to
data/why_lesson_log.jsonl, read only offline (scripts/why_lesson_ablation.py judges the read path).

`attempt_why_lesson` returns True when it took the slot, False when the ordinary observation should run. It never
raises except the write fence's NonLiveWriteError.
"""
from __future__ import annotations

import json
import logging
import re
import time
from pathlib import Path

logger = logging.getLogger("nascence.idle_thought.why_lesson")

SWITCH = "why_lesson"
_DATA = Path(__file__).resolve().parents[2] / "data"
_STATE = _DATA / "why_lesson_state.json"          # tests monkeypatch these four
_LOG = _DATA / "why_lesson_log.jsonl"
_BOOK = _DATA / "books" / "The_Chemical_History_of_a_Candle.txt"
_READING = _DATA / "reading_state.json"

QUESTION = "A burning candle makes a little cup of melted wax. Why does the rim stay hard so near the flame?"
TRANSFER = "One side of a candle has guttered. What could have done that?"
SOURCE = "Michael Faraday, The Chemical History of a Candle"
KEYWORDS = ["candle", "why", "lesson"]
_PASSAGE = re.compile(r"You\s+see,\s+then,\s+in\s+the\s+first\s+instance.*?keeps?\s+the\s+exterior\s+of\s+the\s+"
                      r"candle\s+cool\.?", re.S)

ATTEMPTS_SYSTEM = (
    "I am looking at a burning candle and I try to account for what I see, from what I already know. I give three "
    "explanations of my own, each really different from the others. They do not have to be right. "
    "Output ONLY JSON: {\"accounts\": [\"first\", \"second\", \"third\"]}")
GAPS_SYSTEM = (
    "I have given three explanations of my own. Now I go back over each one and find where it stops explaining: "
    "what it leaves unaccounted for, in my own words. "
    "Output ONLY JSON: {\"gaps\": [\"where the first stops\", \"where the second stops\", \"where the third stops\"]}")
CONSOLIDATE_SYSTEM = (
    "I have my own explanations and where each stopped. Beside them is what one author says in his book. It is his "
    "account. I write how each of mine stands against what he says: what it had, what it missed, and how his reaches "
    "or does not reach the place where mine stopped. Output ONLY JSON: {\"standing\": \"how each of mine stands\"}")
TRANSFER_SYSTEM = (
    "I am asked about something. I answer in my own words, from what I know and what comes back to me. "
    "Output ONLY JSON: {\"answer\": \"what I think\"}")


def passage(text: str | None = None) -> str:
    """Faraday's passage, whole (the book's hard line breaks joined into one paragraph). '' if not found."""
    if text is None:
        try:
            text = _BOOK.read_text(encoding="utf-8", errors="replace")
        except Exception:
            return ""
    m = _PASSAGE.search(text)
    return " ".join(m.group(0).split()) if m else ""


def accounts_block(accounts: list[str], gaps: list[str] | None = None) -> str:
    out = []
    for i, a in enumerate(accounts):
        out.append(f"My explanation {i + 1}: {a}")
        if gaps:
            out.append(f"Where it stops: {gaps[i]}")
    return "\n".join(out)


def consolidate_user(accounts: list[str], gaps: list[str], text: str) -> str:
    return (f"The question: {QUESTION}\n\n{accounts_block(accounts, gaps)}\n\n"
            f"What Faraday says ({SOURCE}):\n{text}")


def lesson_fragment(accounts: list[str], gaps: list[str], standing: str) -> str:
    return (f"[My lesson on why the candle makes a cup] I asked: {QUESTION}\n{accounts_block(accounts, gaps)}\n"
            f"Then I read what Faraday says in The Chemical History of a Candle, and how mine stand against it: {standing}")


def transfer_user(recalled: list[str]) -> str:
    back = ("What comes back to me:\n" + "\n\n".join(recalled) + "\n\n") if recalled else ""
    return back + TRANSFER


def recall_transfer() -> list:
    """Ordinary recall on the transfer question: no passage is served and nothing is picked by hand."""
    from core.memory import store
    return list(store.retrieve(episodic_keys=["candle", "guttered"], semantic_keys=[], query_text=TRANSFER) or [])


def _day() -> str:
    return time.strftime("%Y-%m-%d")


def _load() -> dict:
    try:
        d = json.loads(_STATE.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except FileNotFoundError:
        return {}
    # an unreadable state file raises: "once ever" must not be forgotten because of a bad read


def _save(d: dict) -> None:
    from core import profile
    path = profile.guard_path(_STATE)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def _log(row: dict) -> None:
    from core import profile
    path = profile.guard_path(_LOG)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": time.time(), **row}, ensure_ascii=False) + "\n")


def gate() -> str:
    """'' when the lesson may run, else why not. Reads only."""
    from core import sensorium
    if not (sensorium.state.get("study") or {}).get("candle_lit"):
        return "no candle is lit"
    if sensorium.where() != "study":
        return "I am not where the candle is"
    if _READING.exists():
        read = json.loads(_READING.read_text(encoding="utf-8"))
        if any(_BOOK.stem.lower() in str(k).lower() for k in read):
            return "the book has already been read"
    if not passage():
        return "the passage was not found"
    return ""


async def _ask(call_json, urls, step: str, system: str, user: str, reply_key: str):
    served: dict = {}
    reply = await call_json(urls, system, user, max_tokens=1200, temperature=0.7, served=served)
    _log({"step": step, "system": system, "user": user, "reply": reply, "seat": served})
    return (reply or {}).get(reply_key)


def _three(v) -> list[str]:
    out = [str(x).strip() for x in v] if isinstance(v, list) else []
    return out if len(out) == 3 and all(out) else []


async def attempt_lesson(call_json, urls) -> bool:
    """Steps 1 to 3. Nothing is kept unless all three answered."""
    accounts = _three(await _ask(call_json, urls, "attempts", ATTEMPTS_SYSTEM, QUESTION, "accounts"))
    if not accounts:
        return False
    gaps = _three(await _ask(call_json, urls, "gaps", GAPS_SYSTEM,
                             f"The question: {QUESTION}\n\n{accounts_block(accounts)}", "gaps"))
    if not gaps:
        return False
    standing = await _ask(call_json, urls, "consolidate", CONSOLIDATE_SYSTEM,
                          consolidate_user(accounts, gaps, passage()), "standing")
    if isinstance(standing, list):
        standing = " ".join(str(x).strip() for x in standing)
    standing = str(standing or "").strip()
    if not standing:
        return False
    from core import mood
    from core.memory.store import store_fragment
    fid = store_fragment(content=lesson_fragment(accounts, gaps, standing), layer="episodic", relevance=0.72,
                         importance=0.72, keywords=list(KEYWORDS), origin="school",
                         emotion_embedding=mood.current_vec(), valence=mood.current_valence(),
                         felt=mood.current_felt())
    from core import source_record as _srec
    _srec.fragment(fid, [("lesson_material", "why_lesson")], partial=True)
    _save({"stage": "lesson_done", "day": _day(), "fragment_id": fid})
    _log({"step": "stored", "fragment_id": fid})
    return True


async def attempt_transfer(call_json, urls, st: dict) -> bool:
    """Step 4, on a later day: the guttering question through ordinary recall."""
    recalled = recall_transfer()
    ids = [f.fragment_id for f in recalled]
    answer = await _ask(call_json, urls, "transfer", TRANSFER_SYSTEM, transfer_user([f.content for f in recalled]),
                        "answer")
    if not str(answer or "").strip():
        return False
    _save({**st, "stage": "done", "transfer_day": _day()})
    _log({"step": "transfer_recall", "recalled_ids": ids, "fragment_id": st.get("fragment_id"),
          "lesson_recalled": st.get("fragment_id") in ids})
    return True


async def attempt_why_lesson(call_json, urls) -> bool:
    try:
        from core import flow_switch, profile
        if not flow_switch.on(SWITCH):
            return False
    except Exception:
        return False
    try:
        # both write targets are checked before any call or store, so a non-live process does nothing at all
        profile.guard_path(_STATE)
        profile.guard_path(_LOG)
        st = _load()
        if st.get("stage") == "done":
            return False
        if st.get("stage") == "lesson_done":
            if st.get("day") == _day():
                return False
            return await attempt_transfer(call_json, urls, st)
        why = gate()
        if why:
            _log({"step": "gate", "passed": False, "skip": why})
            return False
        _log({"step": "gate", "passed": True})
        return await attempt_lesson(call_json, urls)
    except profile.NonLiveWriteError:
        raise
    except Exception as exc:
        logger.warning("[why-lesson] failed, the ordinary lesson runs: %s", exc)
        return False
