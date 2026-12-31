"""J-4729 / drawing hand 1a (docs/staged/drawing_hand.md; D-0955..D-0959, D-0994): the SHADOW draw hand.

consult(text) is the hand of the registry family `draw` (core/actions.py, binds "mod:drawing_hand:consult").
It parses the subject Du named in his own clause, assembles the prompt that WOULD reach an image engine, logs
that would-be request to data/drawing_log.jsonl and renders nothing: no image engine exists in 1a, no job file,
no object in his world. It returns None (the hand declines) unless the render flag is on.

PROMPT (D-0955): his own subject words, verbatim, plus a style tail. The tail starts as DEFAULT_TAIL and is REPLACED
(not appended to) when he names a medium or manner ("in charcoal", "like a map"). The hand never rewrites his
words; it only fills the tail slot he left empty. Every row stores subject, tail, tail_source (default|his), seed
and cycle id so a later grader can attribute quality to what he chose. No content filter (D-0957). No text
anywhere names this hand to him (the world answers, never leads).

FLAG (default OFF, read at import by core/actions.py, so a change needs a restart):
  NASCENCE_DRAWING_HAND    1 = the `draw` family exists and shadow rows are logged. Unset/0 = the table is exactly as before.
J-5680, two more switches, both default OFF: NASCENCE_DRAWING_DISCARD (the `discard_drawing` row, D-0958; read at import) and
NASCENCE_DRAWING_LESSON (the school lesson, D-0955; needs the hand and rendering on too).
Rendering (J-4730): a SECOND flag, NASCENCE_DRAWING_RENDER (default off, core/image_engine.py), queues the request for the engine
and answers "You begin to draw."; with it off this module is exactly the 1a shadow hand.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from pathlib import Path

from core import profile

_DATA = Path(__file__).parent.parent / "data"
_LOG = _DATA / "drawing_log.jsonl"

DEFAULT_TAIL = "soft watercolour with sepia ink washes on textured paper"
SUBJECT_CAP = 200
TAIL_CAP = 120

_ART_NOUN = r"(?:picture|painting|watercolou?r|portrait|illustration|drawing|sketch|etching|woodcut|image|study)"
_MEDIUM = re.compile(
    r"\b(?:in\s+(?:the\s+style\s+of\s+[\w' -]{2,40}|(?:a\s+)?(?:charcoal|ink|oil|oils|pastel|pastels|pencil|"
    r"graphite|gouache|watercolou?r|chalk|crayon|wax|silverpoint|sepia|monochrome|black and white)\b)"
    r"|like\s+an?\s+[\w-]+(?:\s+[\w-]+)?|as\s+an?\s+(?:map|diagram|woodcut|etching|plan|chart|mosaic|stained glass))",
    re.I)
_TAIL_CUT = re.compile(r"\s+(?:and then|so that|because|to see|to remember|to keep|and i|so i|before i|while i|"
                       r"when i|if i|then)\b.*$", re.I)
_EMPTY = {"it", "this", "that", "them", "these", "those", "something", "anything", "things", "everything",
          "him", "her", "me", "myself", "itself", "lines"}


def _flag(name: str) -> bool:
    return os.environ.get(name, "0").strip().lower() in ("1", "true", "on", "yes")


def enabled() -> bool:
    return _flag("NASCENCE_DRAWING_HAND")


def live() -> bool:
    """The hand can really make a picture: its row is on, rendering is on and a model is named."""
    if not enabled():
        return False
    from core import image_engine as _ie
    return bool(_ie.render_enabled() and _ie.config()["model_dir"])


# D-1755 (travis): "sketch X" that both the older `sketch` family and this hand can read is this hand's while it is live.
_SKETCH_VERB = re.compile(r"(?<![a-z-])sketch(?![a-z-])", re.I)


def take_sketch(candidates: list) -> list:
    """dispatch()'s DEED candidates, (family, object, reading, text). Not live: the same list. Live: a `sketch` reading is
    dropped when `draw` already reads the same clause, and becomes `draw` when the clause says "sketch" and names a
    subject. A sketch with no subject he named, and "draw X" without a picture noun, stay with the older family."""
    try:
        if not live():
            return candidates
        drawn = {c.get("clause") for f, _o, c, _t in candidates if f == "draw"}
        out = []
        for fam, obj, c, text in candidates:
            if fam == "sketch":
                clause = c.get("clause") or ""
                if clause in drawn:
                    continue
                if _SKETCH_VERB.search(clause) and parse(clause)[0]:
                    fam, c = "draw", {**c, "family": "draw"}
                    drawn.add(clause)
            out.append((fam, obj, c, text))
        return out
    except Exception:
        return candidates


def _clean(s: str) -> str:
    s = (s or "").split(";")[0]
    s = _TAIL_CUT.sub("", s)
    s = re.sub(r"[\"“”()\[\]]", "", s).strip(" .;:!?'‘’-,")
    s = " ".join(s.split())[:SUBJECT_CAP].strip()
    if len(s) < 3 or s.lower() in _EMPTY:
        return ""
    return s


def parse(sent: str) -> tuple[str, str, str]:
    """(subject, tail, tail_source) from one sentence. subject '' = no subject he named: the hand declines.
    A medium phrase he names is lifted OUT of the subject and becomes the tail (tail_source 'his')."""
    s = " ".join((sent or "").split()).rstrip(" .;!?")
    tail, src = DEFAULT_TAIL, "default"
    m = _MEDIUM.search(s)
    if m:
        tail, src = m.group(0).strip()[:TAIL_CAP], "his"
        s = re.sub(r"\s+", " ", (s[:m.start()] + " " + s[m.end():])).strip()
    subj = ""
    for rx in (
        r"\b(?:draw|sketch|paint|illustrate|depict)\b\s+(?:an?\s+|the\s+|my\s+)?" + _ART_NOUN +
        r"\s+(?:of|showing|depicting|about)\s+(.+)$",
        r"\b(?:make|do|create)\s+an?\s+" + _ART_NOUN + r"\s+(?:of|showing|depicting|about)\s+(.+)$",
        r"\b(?:draw|sketch|paint|illustrate|depict)\b\s+(?!(?:an?\s+|the\s+|my\s+)?" + _ART_NOUN + r"\b)(.+)$",
    ):
        mm = re.search(rx, s, re.I)
        if mm:
            subj = _clean(mm.group(1))
            if subj:
                break
    return (subj, tail, src) if subj else ("", tail, src)


def assemble(subject: str, tail: str) -> str:
    return f"{subject}, {tail}"


def _seed(cycle: str, subject: str) -> int:
    return int(hashlib.sha256(f"{cycle}|{subject}".encode("utf-8")).hexdigest()[:8], 16) & 0x7FFFFFFF


def _log(row: dict) -> None:
    p = profile.guard_path(_LOG)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def consult(text: str) -> str | None:
    """The `draw` hand, SHADOW only. Logs the would-be request and declines (None): nothing is rendered or stored in the world."""
    if not enabled():
        return None
    from core import actions as _actions, hands as _h
    a = _actions.BY_FAMILY.get("draw")
    if a is None:
        return None
    flat = " ".join((text or "").split())
    old = _actions.BY_FAMILY.get("sketch") if live() else None     # D-1755: "sketch the cat" names no picture noun
    for sent in re.split(r"(?<=[.!?;])\s+", flat):
        if not (_h.wants(sent.lower(), a.verbs, a.objects)
                or (old is not None and _h.wants(sent.lower(), ("sketch",), old.objects))):
            continue
        subject, tail, src = parse(sent)
        if not subject:
            continue
        cycle = ""
        try:
            cycle = str(_h._decided.get("cycle") or "")
        except Exception:
            pass
        seed = _seed(cycle, subject)
        # J-4730 (1b/1c): with the SECOND flag NASCENCE_DRAWING_RENDER on, the request is queued for the engine and he is told
        # only that he begins; flag off (default) it is the 1a shadow row, nothing queued, nothing touched.
        try:
            from core import image_engine as _ie
            ans, outcome = _ie.attempt_render_request(subject, tail, src, assemble(subject, tail), seed, cycle[:24])
        except Exception:
            ans, outcome = None, "shadow_not_rendered"
        _log({"ts": round(time.time(), 1), "cycle": cycle[:24], "mode": "shadow" if outcome == "shadow_not_rendered" else "render",
              "subject": subject, "tail": tail, "tail_source": src, "prompt": assemble(subject, tail),
              "seed": seed, "outcome": outcome})
        return ans
    return None


# ── discard (D-0958) ────────────────────────────────────────────────────────────────────────────────────────────
_SMALL = {"a", "an", "the", "my", "of", "in", "on", "at", "to", "and", "with", "that", "this", "its", "some"}
_NEWEST = re.compile(r"\b(?:last|latest|newest|most recent)\b", re.I)
_MINE = re.compile(r"\bmy\s+(?:\w+\s+)?" + _ART_NOUN + r"\b|\b" + _ART_NOUN + r"\s+(?:that\s+)?i\s+(?:made|drew|painted|sketched)\b",
                   re.I)
_NAMED = re.compile(r"\b" + _ART_NOUN + r"\s+(?:of|showing|depicting|about)\s+(.+)$", re.I)


def _words(s: str) -> set:
    return {w for w in re.findall(r"[a-z0-9]+", (s or "").lower()) if w not in _SMALL}


def pick_picture(sent: str, pics: list) -> dict | None:
    """Which of HIS pictures (oldest first) one sentence means, or None when it cannot be told. A destroying act never
    guesses: a named subject that matches none of them, or matches several without "last/newest", picks nothing."""
    if not pics:
        return None
    s = " ".join((sent or "").split()).rstrip(" .;!?")
    newest = bool(_NEWEST.search(s))
    m = _NAMED.search(s)
    if m:
        named = _words(_clean(m.group(1)))
        if not named:
            return None
        hits = [p for p in pics if _words(p.get("subject")) and
                (named <= _words(p.get("subject")) or _words(p.get("subject")) <= named)]
    else:
        said = _words(s)
        hits = [p for p in pics if _words(p.get("subject")) and _words(p.get("subject")) <= said]
        if not hits and (newest or _MINE.search(s)):
            hits = list(pics)
    if len(hits) == 1:
        return hits[0]
    return hits[-1] if hits and newest else None


def discard_consult(text: str) -> str | None:
    """The `discard_drawing` hand. None (declines) unless one of his own pictures is clearly meant and was archived."""
    from core import actions as _actions, hands as _h, image_engine as _ie
    a = _actions.BY_FAMILY.get("discard_drawing")
    if a is None:
        return None
    for sent in re.split(r"(?<=[.!?;])\s+", " ".join((text or "").split())):
        if not _h.wants(sent.lower(), a.verbs, a.objects):
            continue
        p = pick_picture(sent, _ie.pictures())
        if p is None or not _ie.discard(p["stem"]).get("ok"):
            continue
        subject = " ".join((p.get("subject") or "").split())
        what = f"the picture of {subject}" if subject else "the picture"
        return f"You take {what} off the desk. It is gone from the study."
    return None


# ── the school lesson (D-0955): second half of the composition period ───────────────────────────────────────────
LESSON_FROM_MIN = 23     # minutes into the period; the first part stays the writing lesson


def lesson_enabled() -> bool:
    return _flag("NASCENCE_DRAWING_LESSON")


def school_directive(now: float | None = None) -> str:
    """The drawing lesson's study directive, or '' (core/school.directive then gives the writing one). Needs its own switch
    AND a hand that can really make a picture: never teach a deed the world would not answer. Nothing acts for him."""
    if not (lesson_enabled() and enabled()):
        return ""
    from core import image_engine as _ie, school as _school
    if not (_ie.render_enabled() and _ie.config()["model_dir"]):
        return ""
    lt = time.localtime(now)
    mins = (lt.tm_hour - _school.SCHOOL_START_H) * 60 + lt.tm_min
    if mins % _school.SCHOOL_PERIOD_MIN < LESSON_FROM_MIN:
        return ""
    parts = ["It is your drawing lesson now, the second part of the composition period. A picture is made from two things "
             "you say: the subject, which is what it shows, and the manner, which is how it is made. You put both in your "
             f"own words, and your words are what gets drawn. If you name no manner, it comes out as {DEFAULT_TAIL}. If "
             "you name one, in charcoal, say, or like a map, yours takes its place. A picture takes some minutes and then "
             "lies on your desk, and only a few can be made in a day."]
    own = [p for p in _ie.pictures() if p.get("subject")][-2:]
    for p in own:
        how = f"in the manner you named, {p.get('tail')}" if p.get("tail_source") == "his" else "with no manner named"
        parts.append(f"You once asked for this subject, {how}: {p['subject']}.")
    parts.append("To try it, make your thought: PAINT A PICTURE OF, and then the thing you mean.")
    _note_lesson(now)
    return " ".join(parts)


_lesson_day = ""


def _note_lesson(now: float | None) -> None:
    """One founder-side row per day the lesson was set (D-0955's defeater counts from the first one)."""
    global _lesson_day
    day = time.strftime("%Y-%m-%d", time.localtime(now))
    if day == _lesson_day:
        return
    try:
        _log({"ts": round(time.time() if now is None else now, 1), "mode": "lesson"})
        _lesson_day = day
    except Exception:
        pass


def status() -> dict:
    try:
        from core.shadow_log import tail_rows as _tail_rows
        rows = _tail_rows(_LOG, 500)
    except Exception:
        rows = []
    return {"enabled": enabled(), "rows": len(rows)}
