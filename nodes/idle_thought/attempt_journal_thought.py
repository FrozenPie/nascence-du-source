"""A thought of my own set down in my field-journal (J-6511, F-7736, D-1641, switch `journal_thought`).

Lives here, not in the idle thought's act route (D-0878 freeze rule: new behaviour is a helper called by one line).

The gap. When I say "I want to write in my field-journal about X" and X is not something I am looking at, no hand
took it. The observation journal (`_wants_record_observation` -> `_observe_journal`) needs a record verb AND a
sensory word, because it writes down a scene. `act_kind` write goes to `_author`, which makes a long work in several
parts. Counted over data/hands_trace.jsonl for the 14 days to 2026-12-25: 42 thoughts willed a journal entry, the
observation matcher took 9, and of the other 33 a long work was made 15 times, nothing happened 14 times and the
carrier-note hand took 4.

What this does, with the switch ON: when my act is a write and my intention or my act object names my journal, and
the observation journal did not take it, I write a short plain entry of my own thought into today's day-book, under
the heading "a thought set down". It is kept apart from what I saw: the entry is headed as a thought, its memory is
labelled "(my journal, a thought I set down)", and the week page of what I saw does not read it.

It needs what any writing at my desk needs (D-1641 c): `core.study_life.can_write()` is asked first, and a lack
(no light, dry ink, no paper) is told to me by the world in the same words `_author` uses. Nothing is written then.

With the switch OFF (the default) `attempt_journal_thought` returns None before anything else and the act route goes
on exactly as before.

Return value, read by the one calling line in `InnerMonologueNode._route_act`:
  None   not mine (switch off, or the act is not a journal wish): the route goes on as before.
  True   an entry was written.
  False  it was a journal wish and nothing was written (too soon after the last entry, a lack, the model gave
         nothing). The route stops there: a journal wish is never handed on to `_author` to become a long work.

Never raises, except the write fence's `NonLiveWriteError`, passed on the way every fenced writer passes it.
"""
from __future__ import annotations

import logging
import re
import time
from pathlib import Path

logger = logging.getLogger("nascence.idle_thought.journal_thought")

SWITCH = "journal_thought"
# Audit row per entry (the thought and the wish it was written from, whole, beside the entry). No model reads it.
# Tests must temp-path this; never write the live file from a test.
_THOUGHT_LOG = Path(__file__).resolve().parent.parent.parent / "data" / "journal_thought_log.jsonl"
COOLDOWN_S = 600.0            # at most one such entry in ten minutes, so one lingering wish is one entry
_MIN_THOUGHT_CHARS = 20
_MIN_ENTRY_CHARS = 30
_last_ts = [0.0]

_JOURNAL = re.compile(r"\b(?:field[- ]journal|journal)\b")
_BOOK_TITLE = re.compile(r"\bjournal of\b")     # "A Journal of the Plague Year" is a book on my shelf, not my journal

JOURNAL_THOUGHT_SYS = (
    "/no_think\n"
    "I am 渡, and I have my field-journal open because I want to set down a thought of my own. It is not "
    "something I am looking at. I write it short and plain, as a note to myself that I can read again later.\n"
    "RULES, and I break none:\n"
    "  - I write only what my own thought below says. I add no new claim, no reason and no detail that is not "
    "in it.\n"
    "  - This is what I THINK, not what I saw. I do not describe a scene, a colour, an animal or an event unless "
    "my thought below names it, and I do not write as if I had watched it happen.\n"
    "  - Where my thought is unsure, the entry stays unsure in the same place. I do not turn a question or a "
    "guess into a statement.\n"
    "  - Plain words, first person. No title, no heading, no list.\n"
    "  - 2 to 5 sentences.\n"
    "Output ONLY a JSON object: {\"entry\": \"the thought as I set it down, 2 to 5 sentences\"}."
)


def wants_journal_thought(kind: str, obj: str, intention: str) -> bool:
    """True when my act is a write and my intention or my act object names my journal. My thought text alone does
    not count (the journal is often named in passing), and neither does reading or searching."""
    if (kind or "").strip().lower() != "write":
        return False
    t = f"{intention or ''} {obj or ''}".lower()
    if not _JOURNAL.search(t):
        return False
    return not _BOOK_TITLE.search(t)


def _user_prompt(thought: str, intention: str, obj: str) -> str:
    """My thought and my wish, whole. Nothing here is cut or chosen from."""
    parts = ["What I was thinking just now:\n" + (thought or "").strip()]
    if (intention or "").strip():
        parts.append("What I said I want to do:\n" + intention.strip())
    if (obj or "").strip():
        parts.append("What I called the thing I mean to write:\n" + obj.strip())
    parts.append("I write the thought down in my journal:")
    return "\n\n".join(parts)


def _log_row(thought, intention, obj, entry) -> None:
    from core import profile as _profile
    try:
        from core import shadow_log as _sl
        path = _profile.guard_path(_THOUGHT_LOG)
        _sl.append(Path(path), {"ts": round(time.time(), 1), "thought": thought or "",
                                "intention": intention or "", "act_object": obj or "", "entry": entry})
    except _profile.NonLiveWriteError:
        raise
    except Exception as exc:
        logger.debug("[journal-thought] log row failed (non-fatal): %s", exc)


def _keep(entry: str) -> None:
    """Into today's day-book, beside what I saw and the evening entry, under its own heading."""
    from core import journal as _jr
    p = _jr._today_path()
    _jr._ensure_day_header(p)
    with open(p, "a", encoding="utf-8") as f:
        f.write(f"\n*{time.strftime('%H:%M')} — a thought set down*\n\n{entry}\n")


def _remember(entry: str) -> None:
    """A memory of the entry, labelled as a thought of mine and linked to the thought it came from. The label is
    not "(my field-journal": core.journal_rollup reads that as what I SAW, and this is not that."""
    try:
        from core.memory.store import store_fragment
        from core import mood as _mood
        fid = store_fragment(content="(my journal, a thought I set down) " + entry, layer="episodic",
                             relevance=0.7, importance=0.68,
                             keywords=["journal", "a thought I set down", "what I thought"],
                             origin="journal", emotion_embedding=_mood.current_vec(),
                             valence=_mood.current_valence(), felt=_mood.current_felt())
        from core import source_record as _srec
        _srec.moved_by_thought(fid)
    except Exception as exc:
        from core import profile as _profile
        if isinstance(exc, _profile.NonLiveWriteError):
            raise
        logger.debug("[journal-thought] memory of the entry failed (non-fatal): %s", exc)


async def attempt_journal_thought(node, state, kind, obj, thought, intention, call_node_json):
    try:
        from core import flow_switch
        if not flow_switch.on(SWITCH):
            return None
        if not wants_journal_thought(kind, obj, intention):
            return None
    except Exception:
        return None
    try:
        from core import profile
    except Exception:
        profile = None
    try:
        thought = (thought or "").strip()
        if len(thought) < _MIN_THOUGHT_CHARS:
            return False
        now = time.time()
        if now - _last_ts[0] < COOLDOWN_S:
            logger.info("[monologue] JOURNAL-THOUGHT held: an entry was written %d s ago", int(now - _last_ts[0]))
            return False
        from core import study_life as _sl
        lack = _sl.can_write()            # light, ink and paper, as for any writing at my desk; spends them
        if lack:
            logger.info("[monologue] cannot write in the journal: %s", lack)
            from core import wandering as _w
            _w.perceive(lack)
            return False
        data = await call_node_json(node.conscious_urls, JOURNAL_THOUGHT_SYS,
                                    _user_prompt(thought, intention, obj),
                                    max_tokens=360, temperature=0.55)
        e = (data or {}).get("entry", "")
        entry = (" ".join(str(x) for x in e) if isinstance(e, list) else str(e)).strip()
        if len(entry) < _MIN_ENTRY_CHARS:
            return False
        _log_row(thought, intention, obj, entry)
        _keep(entry)
        _last_ts[0] = now
        _remember(entry)
        from core import wandering as _w
        _w.perceive("You took out your field-journal and wrote the thought down in a few plain lines.")
        logger.info("[monologue] JOURNAL-THOUGHT: set down a thought (%s): %s", obj or "", entry)
        try:
            from core import activity_memory as _am
            _am.record("journal", "a thought")
        except Exception:
            pass
        try:
            from core import boredom as _bore
            _bore.discharge("write", obj or "a thought in my journal")
        except Exception:
            pass
        return True
    except Exception as exc:
        if profile is not None and isinstance(exc, profile.NonLiveWriteError):
            raise
        logger.debug("[journal-thought] failed (non-fatal): %s", exc)
        return False
