"""Du's own writing is not a ground for his own question (J-5803, D-1350; switch `own_not_grounds`).

The follow line handed him his study notes and earlier musings after "what you have lived and read", and let them
carry the WHY. With the switch on, stop 1 splits what recall found: `grounds` (the only thing the WHY, consequences,
against and judge calls see) and `own`. Nothing is cut or left out of the return: every own passage is shown WHOLE,
each carrying its own label (per passage, so the label stays with it across several sittings).

What counts as his own: the D-1095 classes (core.follow_grounds_filter: study notes, understanding, essay, journal,
his own week) plus what he otherwise wrote (letters of his, gists, dreams, thoughts, earlier resolutions, and a
`lived` row that is not Travis's words). Reading, research, sound, deed and lesson records stay grounds.
"""
from __future__ import annotations

import logging

from core import prompt_lines as _plines   # follow-line return wording (J-6255)
from core.follow_grounds_filter import ground_class

logger = logging.getLogger(__name__)

SWITCH = "own_not_grounds"
OWN_ONLY = "own_only"            # grounds_outcome: recall found passages, all of them his own
NOTHING_OUTSIDE = _plines.text("idle.follow.nothing_outside")

# origins that are his own productions whatever the text (the study / essay / journal ones are in ground_class)
_OWN_ORIGINS = ("gist", "dream", "inner_thought", "active_imagination", "subconscious_synthesis", "consolidation",
                "chapter", "session_summary", "mirror", "composition", "work", "my_letter", "resolution",
                "understanding_from_guidance", "affection",
                "night_thought", "standing_insight", "peer_reflection", "nature")   # D-1401
_NAMES = {"study": "your study note", "understanding": "your understanding note", "essay": "your essay",
          "journal": "your journal", "journal_week": "your account of your week", "gist": "your own summary",
          "dream": "your dream", "resolution": "what you earlier came to hold", "letter": "your letter",
          "my_letter": "your letter", "peer": "your letter", "lived": "your earlier words",
          "night_thought": "your night thought", "standing_insight": "your standing insight",
          "peer_reflection": "your impression of a friend", "nature": "your nature study"}


def on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(SWITCH))
    except Exception as exc:
        logger.debug("[follow_own] switch unreadable (off): %s", exc)
        return False


def is_own(origin: str, text: str) -> bool:
    origin, head = origin or "", (text or "").lstrip()
    if ground_class({"origin": origin, "content": head}) != "ground" or origin in _OWN_ORIGINS:
        return True
    if origin == "letter":       # his unsent letters; a received one says so (the label may be stripped from his own)
        return not head.startswith(("(a letter", "[From"))
    if origin == "peer":
        return head.startswith("(my letter")
    return origin == "lived" and bool(head) and not head.startswith("[Travis said to me]")


def split_stop(out: dict) -> dict:
    """Stop 1's result with his own passages moved from `grounds` to `own`. Switch off or any failure: unchanged."""
    if not on():
        return out
    try:
        world, own = [], []
        for g in out.get("grounds") or []:
            (own if is_own(g.get("origin", ""), g.get("text", "")) else world).append(g)
        new = dict(out, grounds=world, own=own, own_split=True)
        if own and not world and out.get("grounds_outcome") != "unclear":
            new["grounds_outcome"] = OWN_ONLY      # not "empty": a slow empty would be deferred as a dead lane
        return new
    except Exception as exc:
        logger.warning("[follow_own] split failed, grounds unchanged (%s: %s)", type(exc).__name__, exc)
        return out


def _name(origin: str) -> str:
    return _NAMES.get(origin or "", "something you wrote")


def items(cargo: dict, snippet) -> list:
    """The return sections for his own passages, one per passage, whole. `snippet` is follow_line._snippet."""
    out = []
    for g in cargo.get("own") or []:
        text = snippet(g.get("text", ""), 0)
        if text:
            out.append(("own_musing", _plines.render("idle.follow.own_musing", source=_name(g.get('origin')),
                                                     age=g.get('age') or _plines.text("idle.follow.ground.age_none"), text=text)))
    return out


def mark_touch(cargo: dict, entry: dict, sentence: str) -> str:
    """An "It touches" sentence that is his own writing says so. Cargo made with the switch off: unchanged."""
    if not cargo.get("own_split") or not sentence.strip() or not is_own(entry.get("origin", ""), entry.get("text", "")):
        return sentence
    return _plines.render("idle.follow.own_musing.touch", sentence=sentence)


# ── D-1399 (J-5840, switch `own_writing_not_world`): the same list for every other world-evidence reader ──────────
WORLD_SWITCH = "own_writing_not_world"
MUSING_MARK = "(my own earlier musing, not checked, not outside support) "


def world_on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(WORLD_SWITCH))
    except Exception as exc:
        logger.debug("[follow_own] world switch unreadable (off): %s", exc)
        return False


def counts_as_own(origin: str, text: str) -> bool:
    """True when the switch is on and this row is his own writing. Off or any failure: False (old behaviour)."""
    try:
        return world_on() and is_own(origin, text)
    except Exception as exc:
        logger.warning("[follow_own] classify failed (%s: %s)", type(exc).__name__, exc)
        return False


def musing_mark(origin: str, text: str, input_type: str | None = None) -> str:
    if world_on() and not (text or "").lstrip().startswith(TOLD) and their_words(origin, text, input_type):
        return RECORD_MARK          # D-1401: a record holding both is not marked as all his own
    return MUSING_MARK if counts_as_own(origin, text) else ""


# ── D-1401: the other person's words inside `lived` records are outside ─────────────────────────────────────────
TOLD = "[Travis said to me]"
RECORD_MARK = ("(a conversation record: what was said to me is from outside; the rest is my own, "
               "not checked, not outside support) ")


def their_words(origin: str, text: str, input_type: str | None = None) -> str:
    """The other person's words in a `lived` record, only where the record marks who spoke; else "".
    Marked: the "[Travis said to me]" memory, an authored turn naming a speaker, and an old "Q: A:" turn whose
    input_type is 'human'. An old "Q:" turn with no input_type, and the "Input:" shape, do not say who spoke."""
    try:
        s = (text or "").lstrip()
        if origin != "lived":
            return ""
        if s.startswith(TOLD):
            return s[len(TOLD):].strip()
        from core import cycle_shape
        p = cycle_shape.parts(s)
        if p is None or input_type in ("internal", "timer"):
            return ""
        if p.shape == "authored":
            return "" if p.speaker.startswith("What set this turn") else p.question
        return p.question if input_type == "human" else ""
    except Exception as exc:
        logger.warning("[follow_own] speaker read failed (%s: %s)", type(exc).__name__, exc)
        return ""


def spoken_counts(conn, cutoff: float) -> tuple:
    """(things said to him since `cutoff`, each counted once however many rows hold it; rows that are only the other
    person's words and so are not self material). (0, 0) with the world switch off. Raises on a failed read."""
    if not world_on():
        return 0, 0
    said, only_theirs = set(), 0
    cols = {c[1] for c in conn.execute("PRAGMA table_info(memory_fragments)")}
    if "content" not in cols:                       # a bare counting table: no words to read
        return 0, 0
    it = "input_type" if "input_type" in cols else "NULL"
    for content, input_type in conn.execute(
            f"SELECT content, {it} FROM memory_fragments WHERE +origin='lived' AND timestamp >= ?", (cutoff,)):
        words = their_words("lived", content or "", input_type)
        if words:
            said.add(" ".join(words.split())[:300])     # a comparison key, not text anyone reads
            only_theirs += content.lstrip().startswith(TOLD)
    return len(said), only_theirs


def outside_origins(origins) -> tuple:
    """`origins` without the ones that are his own whatever the text. Only for origin lists that hold no
    text-dependent origin (lived, letter, peer, journal_week); those need counts_as_own per row."""
    return tuple(o for o in origins if not counts_as_own(o, "x"))


def render_evidence(question: str, result: dict, render, age_text, first_person: bool):
    """evidence_recall.render when some returned episodes are his own: only the outside ones go to `render` as
    evidence; his own follow, whole, labelled. None when there is nothing of his own (caller renders as before)."""
    episodes = result.get("episodes") or []
    own = [e for e in episodes if counts_as_own(e.get("origin", ""), e.get("content", ""))]
    if not own or result.get("outcome") == "unclear":
        return None
    outside = [e for e in episodes if e not in own]
    i, my = ("I", "my") if first_person else ("You", "your")
    if outside:
        head = render(question, dict(result, episodes=outside))
    else:
        head = (f"{i} went looking through {my} own past for this \u2014 {question} \u2014 and nothing from outside "
                f"{my} own writing came back.")
    lines = " ".join(f"({e['origin']}, {age_text(e['timestamp'])}) \"{' '.join(e['content'].split())}\"" for e in own)
    return (f"{head} Also came back, {my} own earlier musing, not checked and not outside support: {lines}")
