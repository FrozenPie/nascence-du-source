"""Recognise a stored conversation-turn memory in either shape it has been written in.

Two shapes exist in `memory_fragments.content`:

- OLD (core/orchestrator.py `_persist_cycle`, every turn while switch `cycle_authorship` is off):
      "Q: <what was said or what set the turn going>\nA: <my reply>\nTensions: ...\nScene: ..."
- AUTHORED (core/cycle_fragment.py `build`, switch `cycle_authorship` on): first-person labelled lines,
      "Travis said this to me: <text>"  |  "someone said this to me: <text>"  |
      "What set this turn going, from inside me (no one spoke): <text>"
      then "I answered: <reply>"  |  "I gave no answer aloud."
      then any of "Tensions I held in this: ", "The moment as I held it: ", "What did not fit: ",
      "I thought privately: ".

Readers that guard against echoes and self-quotes used to test only for "Q:" and went silent on the authored shape.
They ask here instead. The wording is read from core.cycle_fragment's constants, so a reworded line stays recognised
for new rows (rows already stored under an older wording are only recognised if that wording is added to
`_EXTRA_HEADS`).

Pure text work: no model call, no store access, never raises.
"""
from __future__ import annotations

import re
from typing import NamedTuple

OLD_LIKE = "Q: %"                      # the SQL LIKE pattern for the old shape
_EXTRA_HEADS: tuple = ()               # earlier authored wordings of the first line, if the wording is ever changed


class CycleParts(NamedTuple):
    shape: str          # "qa" (old) or "authored"
    question: str       # what was said to me, or what set the turn going (stripped)
    answer: str         # my reply aloud ("" when none), without the tail lines
    tail: str           # the lines after the reply (tensions, scene, reflection ...), "" when none
    speaker: str        # authored only: the label before the colon ("Travis said this to me"); "" for old rows


def _wording() -> dict:
    """The authored line wording, from core.cycle_fragment; the literals are the fallback if it cannot be imported."""
    w = {
        "other": "{label}: {text}",
        "inner": "What set this turn going, from inside me (no one spoke): {text}",
        "reply": "I answered: {text}",
        "no_reply": "I gave no answer aloud.",
        "tails": ("Tensions I held in this: {text}", "The moment as I held it: {text}",
                  "What did not fit: {text}", "I thought privately: {text}"),
        "founder": "Travis",
        "fallback": "{author} said this to me",
    }
    try:
        from core import cycle_fragment as cf
        w.update(other=cf.LINE_OTHER, inner=cf.LINE_INNER, reply=cf.LINE_REPLY, no_reply=cf.LINE_NO_REPLY,
                 tails=(cf.LINE_TENSIONS, cf.LINE_SCENE, cf.LINE_DISSONANCE, cf.LINE_REFLECTION),
                 founder=cf.FOUNDER_NAME, fallback=cf.LINE_OTHER_FALLBACK)
    except Exception:
        pass
    return w


def _prefix(fmt: str) -> str:
    """The fixed words of a line format that come before its {text}."""
    return str(fmt).split("{text}", 1)[0]


def _other_labels() -> list:
    """Every label a line of another person's words can open with ('Travis said this to me', 'someone said ...')."""
    w = _wording()
    labels = []
    try:
        from core import provenance
        for author in (w["founder"], ""):
            lab = provenance.label_for("cycle", "human_text", author)
            if lab:
                labels.append(lab)
    except Exception:
        pass
    for author in (w["founder"], "someone"):
        labels.append(str(w["fallback"]).format(author=author))
    out = []
    for lab in labels:
        if lab and lab not in out:
            out.append(lab)
    return out


def _heads() -> list:
    """The literal openings of an authored first line, each ending just before the text."""
    w = _wording()
    heads = [_prefix(str(w["other"]).replace("{label}", lab)) for lab in _other_labels()]
    heads.append(_prefix(w["inner"]))
    heads.extend(_EXTRA_HEADS)
    return [h for h in heads if h]


def _generic_other_re():
    """'<any name> said this to me: ' at the very start: an author other than the two known labels."""
    w = _wording()
    tmpl = _prefix(str(w["other"]).replace("{label}", str(w["fallback"])))      # "{author} said this to me: "
    before, _, after = tmpl.partition("{author}")
    if before or not after:
        return None
    return re.compile(r"[^\n:]{1,80}?" + re.escape(after))


def like_patterns() -> tuple:
    """SQL LIKE patterns (no ESCAPE clause needed) that select rows of either shape by their opening words.
    A pre-filter only: pass each selected row through `parts()` / `split_cycle()` before trusting it."""
    try:
        pats = [OLD_LIKE]
        for h in _heads():
            if "%" in h or "_" in h:          # would act as a wildcard; leave it to the Python check
                continue
            p = h + "%"
            if p not in pats:
                pats.append(p)
        return tuple(pats)
    except Exception:
        return (OLD_LIKE,)


def like_clause(column: str = "content") -> tuple:
    """('(content LIKE ? OR content LIKE ? ...)', params) for both shapes."""
    pats = like_patterns()
    return "(" + " OR ".join(f"{column} LIKE ?" for _ in pats) + ")", pats


def _authored(text: str, partial: bool = False):
    s = text.lstrip()
    head = next((h for h in _heads() if s.startswith(h)), None)
    if head is None:
        rx = _generic_other_re()
        m = rx.match(s) if rx is not None else None
        if not m:
            return None
        head = m.group(0)
    body = s[len(head):]
    w = _wording()
    reply_pre = "\n" + _prefix(w["reply"])
    no_reply = "\n" + str(w["no_reply"])
    i, j = body.find(reply_pre), body.find(no_reply)
    speaker = head.rstrip().rstrip(":")
    if i < 0 and j < 0:
        if not partial:
            return None                      # a first line alone is not proof of a cycle row
        return CycleParts("authored", body.strip(), "", "", speaker)
    if i >= 0 and (j < 0 or i < j):
        question, rest = body[:i], body[i + len(reply_pre):]
    else:
        question, rest = body[:j], ""
        after = body[j + len(no_reply):]
        rest = after                          # only tail lines can follow "I gave no answer aloud."
    cut = -1
    for t in w["tails"]:
        k = rest.find("\n" + _prefix(t))
        if k >= 0 and (cut < 0 or k < cut):
            cut = k
    if i >= 0 and (j < 0 or i < j):
        answer, tail = (rest[:cut], rest[cut:]) if cut >= 0 else (rest, "")
    else:
        answer, tail = "", (rest[cut:] if cut >= 0 else "")
    return CycleParts("authored", question.strip(), answer.strip(), tail.strip(), speaker)


_OLD_TAIL = re.compile(r"\n(?:Tensions|Scene|Dissonance|Perception|Emotion|Reflection): ")


def _old(text: str):
    s = text.lstrip()
    if not s.startswith("Q:"):
        return None
    body = s[2:]
    q, sep, rest = body.partition("\nA:")
    if not sep:
        m = re.search(r"\sA:\s", body)
        if not m:
            return CycleParts("qa", body.strip(), "", "", "")
        q, rest = body[:m.start()], body[m.end():]
    m2 = _OLD_TAIL.search(rest)
    answer, tail = (rest[:m2.start()], rest[m2.start():]) if m2 else (rest, "")
    return CycleParts("qa", q.strip(), answer.strip(), tail.strip(), "")


def parts(text, partial: bool = False):
    """CycleParts for a stored cycle memory of either shape, else None. `partial=True` also accepts an authored
    row whose reply line is missing (a caller that holds only the front of the text). Never raises."""
    try:
        s = str(text or "")
        if not s.strip():
            return None
        return _old(s) or _authored(s, partial=partial)
    except Exception:
        return None


def authored_parts(text, partial: bool = False):
    """CycleParts only when `text` is the AUTHORED shape (a reader that keeps its own old-shape code asks this)."""
    try:
        s = str(text or "")
        if not s.strip() or s.lstrip().startswith("Q:"):
            return None
        return _authored(s, partial=partial)
    except Exception:
        return None


def is_authored(text) -> bool:
    return authored_parts(text) is not None


def is_cycle_text(text) -> bool:
    """True for a stored conversation-turn memory in the old "Q: ... A: ..." shape or the authored shape."""
    return parts(text) is not None


def split_cycle(text):
    """(question, answer) for either shape, else None. The answer is my reply aloud only, without the tail lines."""
    p = parts(text)
    return (p.question, p.answer) if p is not None else None
