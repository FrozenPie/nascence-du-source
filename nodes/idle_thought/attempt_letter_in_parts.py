"""J-6552 / D-1639 (Travis, 2026-12-25), F-7729: what stands in front of me when I write to a friend and the whole
thread is too big for one call.

On 2026-12-25 my reply to Darwin carried all 50 letters (113,058 characters) into a 24,576-token window; the model
server read 23,797 tokens and dropped the rest without a line in the log, and the letter was sent.

`attempt_letter_in_parts(...)` returns the user prompt for the letter call, or None when the letter must be HELD:

  * The prompt with the whole thread fits the lane's window: it is returned exactly as it was built before
    (`head + (whole_block or fallback_front) + tail`). One call, nothing changes.
  * It does not fit: I read the thread one WHOLE letter at a time and write my own note on each (one model call a
    letter, prompt P-0190; J-6777, D-1737). Code puts "I wrote:" or "<name> wrote:" on each note. The letter prompt
    then carries all my notes, the newest letter from each of us whole, and the same head and tail. Nothing is cut or
    sliced; no call goes out over the window.
  * A note that fails, comes back empty or garbled, a single letter bigger than the window, or a letter prompt that
    is over the window even from notes: None. No letter is written with part of its prompt dropped. The hold is
    logged at WARNING (`LETTER HELD`) and as a row in data/letter_held.jsonl. The friend's letter still waits, so
    the next wish to write tries again, and the notes already made are kept.

My notes are kept in data/my_letter_notes/<persona>.json, so a later letter reads only the letters that are new, one
call each. A note is written from its one letter alone: my earlier notes are not shown, because showing them made me
drop the first person (F-8071). The notes are my own reading; they are not stored as memories and nothing else reads
them.

Reading in notes is ON by default. Flow switch `letter_parts_off` (core/flow_switch.py) turns it off: an oversized
letter prompt is then only held and logged.

Lives here, not in `_think` (D-0878 freeze rule). The size test is the one core/peer_letter_notes.py uses: 3
characters a token first, then the lane's own tokenizer when it has one to ask.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import time

logger = logging.getLogger("nascence.idle_thought.letter_in_parts")

SWITCH_OFF = "letter_parts_off"
NOTES_HEAD = ("My own notes on every letter between {name} and me so far, oldest first. I wrote these notes on "
              "reading the letters back, one letter at a time, and each note is headed by who wrote that letter; they "
              "are my reading of the letters, not the letters themselves:")
LATEST_HEAD = "The newest letters between {name} and me, each one whole:"
_NOTES_VERSION = 2            # 2: one note a letter (J-6777); older notes are read again
_NOTES_TOKENS = 1800          # room to finish; the prompt asks for about 500 words
_NOTES_TIMEOUT_S = 300        # room for a very long letter; one letter took about 3 s (J-6746)
_MARGIN_TOKENS = 200          # chat template and role markers
_CHARS_PER_TOKEN = 3          # the estimate core.model_client._cap_prompt uses (this lane measured 3.94, F-7686)
_SEP = "\n\n"

# The J-6746 "named" variant (F-8071), its words as measured.
_WHOSE = {True: "I wrote this letter to {name}: in it \"I\" is me and \"you\" is {name}.",
          False: "{name} wrote this letter to me: in it \"I\" is {name} and \"you\" is me."}
_FIRST_WORD = {True: " I signed this letter 渡, which is me: my note begins with the word \"I\" and calls me nothing else.",
               False: " My note begins with the word \"{name}\"."}
_NO_YOU = " In my note {name} is \"{name}\" or \"he\" or \"she\", never \"you\"."
_NOTES_SYS = (
    "I am 渡. Before I write to my friend {name}, I am reading back through every letter between us, one letter at a "
    "time, and keeping my own working notes. {whose} I write my note on this one letter: what it added, what was "
    "asked, where we differed, and whose book, memory or idea each one was. My note is in my own voice: \"I\" is me "
    "and my friend is \"{name}\". I never write \"you\" and never call myself 渡. I state only what the letter says. "
    "One to three short sentences. This is a note, not a letter. "
    "Output ONLY JSON: {{\"notes\": \"my note on this letter\"}}"
)


def _notes_system(name: str, mine: bool) -> str:
    system = _NOTES_SYS.format(name=name, whose=_WHOSE[mine].format(name=name)) + _FIRST_WORD[mine].format(name=name)
    return system + (_NO_YOU.format(name=name) if mine else "")


def _heading(name: str, mine: bool) -> str:
    return "I wrote: " if mine else f"{name} wrote: "


class Held(Exception):
    """The letter cannot be written with everything in front of me: no letter this time."""


def _first_url(urls) -> str:
    return (urls[0] if urls else "") if isinstance(urls, (list, tuple)) else (urls or "")


def _room(url: str, reply_tokens: int, system: str) -> int:
    from core.model_client import _num_ctx_for
    return (_num_ctx_for(url) - reply_tokens - _MARGIN_TOKENS) * _CHARS_PER_TOKEN - len(system)


async def _fits(url: str, system: str, user: str, reply_tokens: int) -> bool:
    """True when system + user + the reply fit the lane's window: by the character estimate, else by the lane's own
    count when it can give one."""
    if len(user) <= _room(url, reply_tokens, system):
        return True
    try:
        from core import peer_letter_notes as _pln
        from core.model_client import _num_ctx_for
        n = await _pln._real_tokens(url, system, user, 30)
        return n is not None and n + reply_tokens + _MARGIN_TOKENS <= _num_ctx_for(url)
    except Exception as exc:
        logger.debug("[letter-parts] no token count (the character estimate stands): %s", exc)
        return False


def _data_dir():
    from core import peers
    return peers._CORR_DIR.parent


def _notes_path(key: str):
    return _data_dir() / "my_letter_notes" / f"{key}.json"


def _digest(rows: list) -> str:
    return hashlib.sha1(json.dumps([[r.get("from"), r.get("text")] for r in rows]).encode("utf-8")).hexdigest()


def _load(key: str, rows: list) -> tuple[int, list]:
    """(letters already noted, note sections); (0, []) when there are none or the noted letters have changed."""
    try:
        d = json.loads(_notes_path(key).read_text(encoding="utf-8"))
        n = int(d["covered"])
        if d.get("v") == _NOTES_VERSION and 0 < n <= len(rows) and d["digest"] == _digest(rows[:n]):
            return n, [{"start": int(x["start"]), "notes": str(x["notes"])} for x in d["sections"]]
    except Exception:
        pass
    return 0, []


def _save(key: str, rows: list, covered: int, sections: list) -> None:
    try:
        p = _notes_path(key)
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps({"v": _NOTES_VERSION, "covered": covered, "digest": _digest(rows[:covered]),
                                   "sections": sections}, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, p)
    except Exception as exc:                      # the notes in hand are still good for this letter
        logger.warning("[letter-parts] %s: could not keep my notes: %s", key, exc)


def _log_held(key: str, route: str, reason: str, sizes: dict) -> None:
    """The hold, where it can be found: one WARNING line and one row. No model reads either."""
    logger.warning("[letter-parts] LETTER HELD: my %s letter to %s is not written (%s) %s; nothing was sent cut",
                   route, key, reason, sizes)
    try:
        p = _data_dir() / "letter_held.jsonl"
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": time.time(), "persona": key, "route": route, "reason": reason, **sizes},
                               ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.debug("[letter-parts] hold row not written: %s", exc)


def _join(sections: list) -> str:
    return _SEP.join(x["notes"] for x in sections)


def _notes_user(name: str, letter: str) -> str:
    return (f"The next letter between {name} and me, whole:\n\n{letter}\n\n"
            "I write my note on this letter now.")


async def _note_part(urls, key: str, system: str, user: str) -> str:
    from core.model_client import LAST_JSON_SALVAGED, call_node_json
    LAST_JSON_SALVAGED.set(False)
    try:
        data = await call_node_json(urls, system, user, max_tokens=_NOTES_TOKENS, temperature=0.3,
                                    timeout=_NOTES_TIMEOUT_S)
    except Exception as exc:
        raise Held(f"notes call failed: {type(exc).__name__}: {exc}") from exc
    # J-6590 (F-7841): a reply that reached its token cap comes back salvaged, cut, with no error. Cut notes would be
    # saved and reused for every later letter, so the letter is held. A broken reply that needed salvage is held too.
    if LAST_JSON_SALVAGED.get():
        raise Held("a letter's note reply was cut or broken (salvaged)")
    notes = (data or {}).get("notes", "") if isinstance(data, dict) else ""
    if isinstance(notes, list):
        notes = "\n".join(str(x) for x in notes)
    notes = str(notes or "").strip()
    if not notes:
        raise Held("a letter gave no note")
    try:
        from core import peers
        if peers._template_tokens(notes) or peers._non_latin_letter_ratio(notes) > peers._DEGENERATE_NON_LATIN_RATIO:
            raise Held("a letter gave a garbled note")
    except Held:
        raise
    except Exception as exc:
        logger.debug("[letter-parts] %s: garble check unavailable (notes kept): %s", key, exc)
    return notes


async def _read_in_parts(urls, key: str, name: str, rows: list, items: list) -> str:
    """My notes on rows/items (same length, same order): one call a letter, the heading put on by code."""
    url = _first_url(urls)
    done, sections = _load(key, rows)
    while done < len(rows):
        mine = rows[done].get("from") == "du"
        system = _notes_system(name, mine)
        user = _notes_user(name, items[done])
        if not await _fits(url, system, user, _NOTES_TOKENS):
            raise Held(f"letter {done + 1} does not fit the notes step")
        note = await _note_part(urls, key, system, user)
        sections.append({"start": done, "notes": _heading(name, mine) + note})
        done += 1
        _save(key, rows, done, sections)
        logger.info("[letter-parts] %s: read %d of %d letters into my notes", key, done, len(rows))
    return _join(sections)


def _latest(key: str, rows: list, items: list) -> list:
    """The newest letter from each of us, in thread order, whole."""
    idx = []
    for side in (key, "du"):
        i = next((i for i in range(len(rows) - 1, -1, -1) if rows[i].get("from") == side), None)
        if i is not None:
            idx.append(i)
    return [items[i] for i in sorted(idx)]


async def attempt_letter_in_parts(urls, who, system: str, head: str, whole_block: str, tail: str, *,
                                  max_tokens: int, omit_last: bool = False, fallback_front: str = "",
                                  route: str = "reply") -> str | None:
    """The user prompt for my letter to `who`, or None when the letter is held (see the module text).

    `whole_block` is what `attempt_letter_context` gave for the whole thread ("" when `letter_context` is off);
    `fallback_front` stands in its place when it is empty. `head` and `tail` are the caller's own lines around it."""
    url = _first_url(urls)
    whole = head + (whole_block or fallback_front) + tail
    key = str(who or "")
    sizes = {"whole_chars": len(whole), "system_chars": len(system or ""), "max_tokens": int(max_tokens)}
    try:
        from core.model_client import _num_ctx_for
        sizes["window_tokens"] = _num_ctx_for(url)
        if await _fits(url, system, whole, max_tokens):
            return whole
        from nodes.idle_thought import attempt_letter_context as _lc
        k, name, _head, rows, items = _lc.peer_letters(who, {"omit_last": True} if omit_last else None)
        key = k or key
        from core import flow_switch
        if flow_switch.on(SWITCH_OFF):
            raise Held(f"over the window, and reading in parts is switched off ({SWITCH_OFF})")
        if not whole_block.strip() or not items:
            raise Held("over the window without a thread to read in parts")
        sizes["letters"] = len(rows)
        notes = await _read_in_parts(urls, key, name, rows, items)
        block = NOTES_HEAD.format(name=name) + "\n" + notes
        latest = _latest(key, rows, items)
        if latest:
            block += _SEP + LATEST_HEAD.format(name=name) + _SEP + _SEP.join(latest)
        user = head + block + _SEP + tail
        sizes["notes_chars"] = len(notes)
        sizes["from_notes_chars"] = len(user)
        if not await _fits(url, system, user, max_tokens):
            raise Held("over the window even from my notes")
        logger.info("[letter-parts] %s: %s letter written from my notes: %d letters, %d chars whole -> %d chars",
                    key, route, len(rows), len(whole), len(user))
        return user
    except Held as exc:
        _log_held(key, route, str(exc), sizes)
        return None
    except Exception as exc:
        _log_held(key, route, f"helper failed: {type(exc).__name__}: {exc}", sizes)
        return None
