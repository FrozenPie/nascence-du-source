"""What my own notes say about the cat, my books and the room, for a conversation turn (BUILD_PLAN M12, switch
`conv_records`). Filled by lane 2B (Wave 2).

The Executive calls `render(state)`. A string is read in place of `state.self_facts`; None means "use the legacy
path", and the Executive reads `state.self_facts` exactly as it does today.

With the switch on:
  - `render(state)`      my records of the cat and of a book, as records ("my notes say ..., I last saw her N ago"),
                         never as live senses and never with her present whereabouts. "" = on, nothing to say.
  - `glance_line(state)` the keyword-fired look, labelled as a glance the question prompted (not "you just looked").
  - `first_reading(l)`   a classifier line (Perception / Emotion / Salience) marked as a first reading, not fact.
  - `scene(state)`       the scene line, rendered once per conversation cycle and shared by Executive and Voice.
Under `earned_only`, `scene` asks `sensorium.scene_line(peek=True)` so a conversation turn does not spend the
say-once clauses that were written for the idle thought.
Under `label_recall`, `deep_memory_line(note)` gives the deep-memory line with its source named (D-1191).

Nothing here cuts text. Every function fails open: None (or the unchanged input) means "do what you did before".
The trigger (which question touches the cat or a book) stays the orchestrator's: this module reads the string the
orchestrator already wrote to `state.self_facts` to learn WHICH records were asked for, then renders its own lines
from my own stores. If that string has a shape this module does not know, `render` returns None (legacy).
"""
from __future__ import annotations

import logging
import re
import time

logger = logging.getLogger("nascence.conversation_records")

SWITCH = "conv_records"

# ── WORDING (founder rules on these words; labels that exist in core/provenance.py are taken from there) ────────────
WORDS: dict = {
    # {label} = provenance "system_generated" ("a note from my own records"); {conf} = provenance confidence words.
    "records_head": "WHAT MY OWN RECORDS SAY ({label}: written down earlier, not something I am sensing now; "
                    "{conf}, and a record can be out of date):",
    "cat_named": "My notes say I have a cat and she is mine: I took her in and kept her, and I named her {name}.",
    "cat_unnamed": "My notes say I have a cat and she is mine: a stray I took in and kept. My notes hold no name "
                   "for her; I have not given her one yet, and I could choose one now if I wished.",
    "cat_seen": "I last saw her {age}. Where she is at this moment I do not know unless I look.",
    "cat_unseen": "I have no note of when I last saw her. Where she is at this moment I do not know unless I look.",
    "book_opened": "My reading log says I have opened '{title}' and been reading it.",
    "book_opened_when": "I last read from it {age}.",
    "book_unopened": "My reading log says '{title}' is on my shelf and I have not opened it, so I have not read it. "
                     "Whatever I know of it comes from somewhere other than reading it here.",
    "glance": "WHAT I SAW AT A GLANCE JUST NOW (the question turned my eyes there; a quick look the question "
              "prompted, not a look I chose to take): ",
    "first_reading": "(my first reading of what was said; a quick guess, not settled fact) ",
    # {tagged} = provenance.tag("recall", note, "model_authored")
    "deep_memory": "WHAT ROSE FROM MY DEEP MEMORY (it comes from the model beneath me, not from anything I read or "
                   "lived here; it can be hazy or wrong, so I hold it as belief and not as certainty; it is "
                   "something I may know, not who I am): {tagged}",
}

_CAT_HEADS = ("Your cat is real and yours", "You have a cat")
_BOOK_OPENED_RX = re.compile(r"On the book asked about: you HAVE opened and been reading '(.+)'\. Answer truthfully "
                             r"from that\.")
_BOOK_UNOPENED_RX = re.compile(r"On the book asked about: '(.+)' is on your shelf but you have NOT opened it yet")

# one scene per conversation cycle (C-114): cycle id -> text. Holds one entry.
_SCENE_ONCE: dict = {"cid": None, "text": ""}


def _on(name: str) -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(name))
    except Exception as e:
        logger.debug("[conv-records] switch read failed (off): %s", e)
        return False


def active() -> bool:
    """True when `conv_records` is on. Never raises."""
    return _on(SWITCH)


def age_words(seconds) -> str:
    """How long ago, in plain words. Never a clock reading."""
    try:
        s = float(seconds)
    except Exception:
        return ""
    if s < 0:
        s = 0.0
    if s < 90:
        return "a moment ago"
    if s < 3600:
        return f"about {max(2, round(s / 60))} minutes ago"
    if s < 36 * 3600:
        h = max(1, round(s / 3600))
        return f"about {h} hour{'s' if h != 1 else ''} ago"
    d = max(2, round(s / 86400))
    return f"about {d} days ago"


def _cat_record(now: float) -> str | None:
    """My notes on the cat. None when my notes do not hold a kept cat (the caller falls back to legacy)."""
    from core import cat as _cat
    cs = _cat.status()
    if cs.get("phase") not in ("kept", "companion"):
        return None
    name = cs.get("name")
    out = [WORDS["cat_named"].format(name=name) if name else WORDS["cat_unnamed"]]
    seen = None
    try:
        seen = float((getattr(_cat, "state", None) or {}).get("last_seen") or 0) or None
    except Exception:
        seen = None
    age = age_words(now - seen) if seen else ""
    out.append(WORDS["cat_seen"].format(age=age) if age else WORDS["cat_unseen"])
    return " ".join(out)


def _book_last_read(title: str) -> float | None:
    """When my reading log last moved in the book with this title. None when it holds no time."""
    try:
        from core import reading as _rd
        st = _rd._load_state()
        for bp in sorted(_rd.BOOKS_DIR.glob("*.txt")):
            if bp.stem.replace("_", " ") == title:
                ts = float((st.get(str(bp)) or {}).get("last_read_ts", 0) or 0)
                return ts or None
    except Exception as e:
        logger.debug("[conv-records] reading-log time not read: %s", e)
    return None


def _book_record(title: str, opened: bool, now: float) -> str:
    if not opened:
        return WORDS["book_unopened"].format(title=title)
    out = [WORDS["book_opened"].format(title=title)]
    ts = _book_last_read(title)
    age = age_words(now - ts) if ts else ""
    if age:
        out.append(WORDS["book_opened_when"].format(age=age))
    return " ".join(out)


def _asked(self_facts: str) -> dict | None:
    """Which records the orchestrator's string names: {"cat": bool, "book": (title, opened) | None}.
    None when the string has no part this module knows."""
    sf = str(self_facts or "")
    cat = sf.startswith(_CAT_HEADS)
    book = None
    m = _BOOK_OPENED_RX.search(sf)
    if m:
        book = (m.group(1), True)
    else:
        m = _BOOK_UNOPENED_RX.search(sf)
        if m:
            book = (m.group(1), False)
    if not cat and book is None:
        return None
    return {"cat": cat, "book": book}


def render(state) -> str | None:
    """My records for this turn as text ("" = nothing asked for), or None for the legacy path. Never raises."""
    try:
        if not active():
            return None
        sf = getattr(state, "self_facts", None)
        if not sf:
            return ""
        asked = _asked(sf)
        if asked is None:
            return None
        now = time.time()
        body = []
        if asked["cat"]:
            c = _cat_record(now)
            if c is None:
                return None
            body.append(c)
        if asked["book"] is not None:
            body.append(_book_record(asked["book"][0], asked["book"][1], now))
        if not body:
            return None
        from core import provenance
        label = provenance.label_for("conversation", "system_generated")
        conf = provenance.confidence_words("high")
        if not label or not conf:
            return None
        return "\n".join([WORDS["records_head"].format(label=label, conf=conf)] + ["  " + b for b in body])
    except Exception as e:
        logger.debug("[conv-records] failed open: %s", e)
        return None


def glance_line(state) -> str | None:
    """The keyword-fired look as a glance the question prompted. None = the legacy line. Never raises."""
    try:
        if not active():
            return None
        obs = getattr(state, "observation", None)
        if not obs:
            return None
        return WORDS["glance"] + str(obs)
    except Exception as e:
        logger.debug("[conv-records] glance failed open: %s", e)
        return None


def first_reading(line: str) -> str:
    """A classifier line marked as a first reading. The same string object when the switch is off. Never raises."""
    try:
        if not line or not active():
            return line
        return WORDS["first_reading"] + line
    except Exception:
        return line


def scene(state) -> str:
    """The scene line for a conversation turn. Both switches off: exactly `sensorium.scene_line()`.
    `earned_only` on: a peek (the say-once clauses are left for the idle thought). `conv_records` on: rendered once
    per cycle id and shared. An error inside `scene_line` itself is not caught here (the callers already catch it)."""
    from core import sensorium as _sens
    peek = _on("earned_only")
    once = _on(SWITCH)
    if not peek and not once:
        return _sens.scene_line()
    cid = getattr(state, "cycle_id", None) or None
    if once and cid and _SCENE_ONCE.get("cid") == cid:
        return _SCENE_ONCE.get("text") or ""
    text = _sens.scene_line(peek=True) if peek else _sens.scene_line()
    if once and cid:
        _SCENE_ONCE["cid"], _SCENE_ONCE["text"] = cid, text or ""
    return text


def scene_gated_off(state) -> bool:
    """Voice v2 (C-026): True when the mouth should NOT be handed the scene this turn, because the Executive was not
    either (no location question). False when the switch is off. Never raises."""
    try:
        return active() and not getattr(state, "asked_location", False)
    except Exception:
        return False


def deep_memory_line(note) -> str | None:
    """The deep-memory line with its source named, under `label_recall` (M1, C-031). None = the legacy line."""
    try:
        if not note:
            return None
        from core import provenance
        tagged = provenance.tag("recall", note, "model_authored")
        if not tagged or tagged == note:
            return None
        return WORDS["deep_memory"].format(tagged=tagged)
    except Exception as e:
        logger.debug("[conv-records] deep-memory label failed open: %s", e)
        return None
