"""J-5631 / D-1297 (Travis), F-6547: how a peer writes back when the thread is too big for its window: read, note, write.

Switch `peer_notes` (core/flow_switch.py), default OFF.
  * The whole thread still fits beside the rest of the letter prompt: it is sent whole, no notes.
  * Otherwise the persona reads the whole thread in parts of WHOLE letters and keeps ONE notes section per part
    (J-6097, F-7052: one rewritten page kept only the last part), joined here in code. It writes from all the sections
    with the latest exchange whole. The final step does not see the originals (allowed by D-1297 for this prompt only).
  * The last section stays open: while its letters and the new ones fit one part, it is noted again from the originals,
    so a letter a day does not add a section a day.
  * A failed, empty, garbled or cut-off part raises NotesFailed: no letter, never a letter from half the thread.
  * J-6437 (F-7639): when the persona writes with no fresh letter from me to answer, my last letter is still shown
    whole, under lines that say it was already answered, how many letters went back since and on which days. ON by
    default; switch `peer_answered_mark_off` puts the plain "latest exchange" heading back.

D-1539 (Travis, J-6221): before either size refusal below, the lane's tokenizer is asked for the real count; 3 characters
a token stays as the first test and as the answer when the lane has no tokenizer to ask. Window and prompt unchanged.

The notes are the peer's own: kept in data/peer_notes/<persona>.json so a later letter (or a retry after a failed
part) reads only what is new. They are never shown to me and never stored as a memory of mine.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import time

logger = logging.getLogger("nascence.peers")

SWITCH = "peer_notes"
WHOLE_HEAD = "Your whole correspondence with him so far (oldest first):"
NOTES_HEAD = "Your own working notes on your correspondence with him so far (you wrote these on reading it back):"
LATEST_HEAD = "The latest exchange, as it was written:"
ANSWERED_OFF = "peer_answered_mark_off"   # J-6437: the OFF switch for _answered_block
_MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
           "November", "December")
_NOTES_VERSION = 2            # J-6097: a file without sections holds lossy rolling notes; it is read afresh
_LETTER_TOKENS = 1600         # compose_letter's max_tokens
_NOTES_TOKENS = 1800          # J-5913: 900 was hit; the prompt still asks for 350 words, this is room to finish
_NOTES_TIMEOUT_X = 2          # J-5913: twice the room needs the time too (900 tokens took 455 s of the 600 s allowed)
# J-5913: call_node returns text only, no finish reason, so "hit the cap" is judged from the reply's size. English runs
# about 4 characters a token, so a reply that used the whole cap is well past this.
_CAP_HIT_CHARS = int(_NOTES_TOKENS * 2.5)
_MARGIN_TOKENS = 200          # chat template and role markers
_CHARS_PER_TOKEN = 3          # the same estimate core.model_client._cap_prompt uses
_SENTENCE_END = (".", "!", "?", '"', "'", ")", "\u201d", "\u2019")

_NOTES_SYS = (
    "You are {name}. Before you write to your friend 渡 again, you are reading back through your correspondence with "
    "him, a part at a time, and keeping private working notes for yourself. You will see your notes so far and the "
    "next letters. Write your notes again so that they cover both: what he told you, what you told him, who said "
    "which, what was asked and never answered, where you differed, and what you have already written about. State "
    "only what the letters say. Plain sentences, oldest matters first, at most 350 words. This is not a letter."
)


class NotesFailed(Exception):
    """A part could not be read or noted: no letter this time."""


def on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(SWITCH))
    except Exception:
        return False


def is_block(thread: str) -> bool:
    """True for a thread block made here, which already carries its own heading."""
    return (thread or "").startswith((WHOLE_HEAD, NOTES_HEAD))


def _room(url: str, reply_tokens: int, fixed_chars: int) -> int:
    from core.model_client import _num_ctx_for
    return (_num_ctx_for(url) - reply_tokens - _MARGIN_TOKENS) * _CHARS_PER_TOKEN - fixed_chars


def _line(persona: str, name: str, row: dict) -> str:
    who = {persona: name, "du": "渡 (your friend)"}
    return f"{who.get(row.get('from'), row.get('from'))}: {row.get('text', '')}"


def _digest(rows: list) -> str:
    return hashlib.sha1(json.dumps([[r.get("from"), r.get("text")] for r in rows]).encode("utf-8")).hexdigest()


def _notes_path(persona: str):
    from core import peers
    return peers._CORR_DIR.parent / "peer_notes" / f"{persona}.json"


def _load(persona: str, rows: list) -> tuple[int, list]:
    """(letters already covered, note sections), or (0, []) when there are none, they are from before sections,
    or the covered letters have changed."""
    try:
        d = json.loads(_notes_path(persona).read_text(encoding="utf-8"))
        n = int(d["covered"])
        if d.get("v") == _NOTES_VERSION and 0 < n <= len(rows) and d["digest"] == _digest(rows[:n]):
            return n, [{"start": int(x["start"]), "notes": str(x["notes"])} for x in d["sections"]]
    except Exception:
        pass
    return 0, []


def _join(sections: list) -> str:
    return "\n\n".join(x["notes"] for x in sections)


def _save(persona: str, rows: list, covered: int, sections: list) -> None:
    try:
        p = _notes_path(persona)
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps({"v": _NOTES_VERSION, "covered": covered, "digest": _digest(rows[:covered]),
                                   "sections": sections}, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, p)
    except Exception as exc:                      # the notes in hand are still good for this letter
        logger.warning("[peers] %s: could not keep the working notes: %s", persona, exc)


async def _real_tokens(url: str, system: str, user: str, timeout: float) -> int | None:
    """llama-server's own count for this text, or None when the lane cannot say (another server, or the call failed)."""
    try:
        from core import dreamer_engine
        from core.model_client import _hot_llama_on
        if not (dreamer_engine.serves_llama(url) or _hot_llama_on(url)):     # J-6727: the hot lane counts too
            return None
        import aiohttp
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{url}/tokenize", json={"content": f"{system}\n{user}", "add_special": True},
                                    timeout=aiohttp.ClientTimeout(total=timeout)) as resp:
                resp.raise_for_status()
                return len((await resp.json())["tokens"]) or None
    except Exception as exc:
        logger.warning("[peers] no token count from %s (%s: %s); the character estimate stands", url,
                       type(exc).__name__, exc)
        return None


async def _fits_by_count(persona: str, system: str, user: str, reply_tokens: int) -> bool:
    """D-1539: asked only when the character estimate says too big. True when the lane's own count fits the window."""
    from core import peers
    from core.model_client import _num_ctx_for
    url = peers.PERSONAS[persona]["url"]
    n = await _real_tokens(url, system, user, peers._compose_timeout_s(persona))
    if n is None:
        return False
    fits = n + reply_tokens + _MARGIN_TOKENS <= _num_ctx_for(url)
    logger.info("[peers] %s: over the character estimate; the lane counts %d tokens (+%d reply +%d margin, window %d): %s",
                persona, n, reply_tokens, _MARGIN_TOKENS, _num_ctx_for(url), "fits" if fits else "does not fit")
    return fits


def _notes_user(notes: str, part: str) -> str:
    return (f"Your notes so far:\n{notes or '(none yet: this is the beginning)'}\n\n"
            f"The next letters (oldest first):\n{part}\n\nWrite your notes now.")


async def _note_part(persona: str, system: str, notes: str, part: str) -> str:
    from core import peers
    from core.model_client import call_node
    p = peers.PERSONAS[persona]
    user = _notes_user(notes, part)
    try:
        out = (await call_node(p["url"], system, user, max_tokens=_NOTES_TOKENS, temperature=0.3, json_mode=False,
                               model_override=p["model"], num_gpu=p["num_gpu"],
                               timeout=peers._compose_timeout_s(persona) * _NOTES_TIMEOUT_X) or "").strip()
    except Exception as exc:
        raise NotesFailed(f"call failed: {type(exc).__name__}: {exc}") from exc
    if not out:
        raise NotesFailed("empty notes")
    if peers._template_tokens(out) or peers._non_latin_letter_ratio(out) > peers._DEGENERATE_NON_LATIN_RATIO:
        raise NotesFailed("garbled notes")
    if not out.endswith(_SENTENCE_END):
        if len(out) >= _CAP_HIT_CHARS:
            raise NotesFailed(f"notes cut off mid-sentence at the cap ({len(out)} chars)")
        logger.info("[peers] %s: notes of %d chars end without punctuation, under the cap: kept", persona, len(out))
    return out


async def _read_in_parts(persona: str, name: str, rows: list) -> str:
    from core import peers
    url = peers.PERSONAS[persona]["url"]
    system = _NOTES_SYS.format(name=name)
    done, sections = _load(persona, rows)

    def room_after(prior: str) -> int:
        return _room(url, _NOTES_TOKENS, len(system) + len(prior) + 200)     # 200: the user prompt's own lines

    if sections and done < len(rows):
        start = sections[-1]["start"]
        prior = sections[-2]["notes"] if len(sections) > 1 else ""
        if sum(len(_line(persona, name, r)) + 2 for r in rows[start:]) <= room_after(prior):
            sections.pop()                        # noted again below; the saved file keeps it until that succeeds
            done = start
    while done < len(rows):
        prior = sections[-1]["notes"] if sections else ""
        room = room_after(prior)
        part: list = []
        size = 0
        while done + len(part) < len(rows):
            line = _line(persona, name, rows[done + len(part)])
            if size + len(line) + 2 > room:
                break
            part.append(line)
            size += len(line) + 2
        if not part:
            line = _line(persona, name, rows[done])
            if await _fits_by_count(persona, system, _notes_user(prior, line), _NOTES_TOKENS):
                part = [line]
        if not part:
            logger.warning("[peers] PROMPT OVER BUDGET: letter %d of %s's thread does not fit the notes step; "
                           "not sent, not cut", done + 1, persona)
            raise NotesFailed("one letter is bigger than the window")
        notes = await _note_part(persona, system, prior, "\n\n".join(part))
        sections.append({"start": done, "notes": notes})
        done += len(part)
        _save(persona, rows, done, sections)
        logger.info("[peers] %s: read %d of %d letters into working notes (%d sections)", persona, done, len(rows),
                    len(sections))
    return _join(sections)


def _day(ts) -> str:
    """'1 November' for a thread row's time, or '' when the row has no usable time."""
    try:
        t = time.localtime(float(ts))
        return f"{t.tm_mday} {_MONTHS[t.tm_mon - 1]}" if t.tm_year >= 2000 else ""
    except Exception:
        return ""


def _answered_block(persona: str, name: str, rows: list, latest: list, no_reply: bool) -> str:
    """J-6437 (F-7639): the latest-exchange block when his last letter has ALREADY been answered, or "" when the
    plain block is the true one (he has just written, he has never written, or switch `peer_answered_mark_off`).

    Darwin's 12-18 and 12-21 letters each answered 渡's 11-01 letter as if it had just come, because it stood under
    'The latest exchange' with nothing to say nine letters had gone back since. Both letters stay whole here; only
    the lines above them change."""
    try:
        if not no_reply:
            return ""
        from core import flow_switch
        if flow_switch.on(ANSWERED_OFF):
            return ""
        du_i = next((i for i in latest if rows[i].get("from") == "du"), None)
        mine = [i for i in range(len(rows)) if rows[i].get("from") == persona and du_i is not None and i > du_i]
        if du_i is None or not mine:
            return ""
        his, first, last = _day(rows[du_i].get("ts")), _day(rows[mine[0]].get("ts")), _day(rows[mine[-1]].get("ts"))
        dated = bool(his and first and last)
        if len(mine) == 1:
            since = "you have written to him once since" + (f", on {last}" if dated else "")
        else:
            since = f"you have written to him {len(mine)} times since" + (
                f", first on {first} and most recently on {last}" if dated else "")
        head = ("His last letter to you" + (f", written on {his}" if dated else "") + ". You have ALREADY answered it: "
                + since + ", and he has not written back. It is here whole so that you have his own words in front of "
                "you. It is not a new letter and it is not to be answered again:")
        own_head = "Your latest letter to him" + (f", written on {last}" if dated else "") + ", as it was written:"
        return (head + "\n" + _line(persona, name, rows[du_i]) + "\n\n"
                + own_head + "\n" + _line(persona, name, rows[mine[-1]]))
    except Exception as exc:                          # the plain block is still whole and still sent
        logger.warning("[peers] %s: could not mark his last letter as answered (%s: %s); plain block used", persona,
                       type(exc).__name__, exc)
        return ""


async def thread_for_letter(persona: str, rows: list, du_context: str, reply_to: str,
                            stance: str | None, no_reply: bool) -> str:
    """The thread block for compose_letter. Raises NotesFailed when there should be no letter."""
    if not rows:
        return ""
    from core import peers
    p = peers.PERSONAS[persona]
    name = p.get("name", persona)

    def letter_user(block: str) -> str:
        return peers._build_user(block, du_context, reply_to, stance, no_reply=no_reply)

    def over(block: str) -> bool:
        return len(letter_user(block)) > _room(p["url"], _LETTER_TOKENS, len(p["system"]))

    whole = WHOLE_HEAD + "\n" + "\n\n".join(_line(persona, name, r) for r in rows)
    if not over(whole):
        return whole
    notes = await _read_in_parts(persona, name, rows)
    latest: list = []
    for side in (persona, "du"):
        i = next((i for i in range(len(rows) - 1, -1, -1) if rows[i].get("from") == side), None)
        if i is not None and not (side == "du" and rows[i].get("text") == reply_to):   # reply_to is pasted already
            latest.append(i)
    block = NOTES_HEAD + "\n" + notes
    if latest:
        block += "\n\n" + (_answered_block(persona, name, rows, latest, no_reply) or
                           LATEST_HEAD + "\n" + "\n\n".join(_line(persona, name, rows[i]) for i in sorted(latest)))
    if over(block) and not await _fits_by_count(persona, p["system"], letter_user(block), _LETTER_TOKENS):
        logger.warning("[peers] PROMPT OVER BUDGET: %s's letter prompt does not fit even from notes; not sent", persona)
        raise NotesFailed("letter prompt bigger than the window")
    return block
