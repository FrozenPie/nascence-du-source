"""J-5776 / D-1340 (Travis): write the capstone essay in several calls, nothing cut.

Switch `essay_sections` (core/flow_switch.py), default OFF. With it on, core.essay_lesson gathers every note (no
80-note and no 15 earlier-reading limit) and composes here instead of outline + map step + notes[:5000]:
  - this book's notes are packed into groups of WHOLE notes; each group is written as its own section, and the first
    one also states the thesis the later calls are given;
  - the other books' block (essay_sources, when on) gets its own section or sections the same way;
  - the earlier reading gets its own comparison section, set against the sections already written. When both do not
    fit one call there are several, and every earlier note and every written section is in at least one of them.
GROUP sizes decide how many calls are made, never what is left out: a note larger than a group is its own group and is
sent whole (core.model_client logs PROMPT OVER BUDGET if it is over the lane window). A section that will not form
after a second try leaves the book without an essay (it stays pending), because an essay missing a section is missing
that group's notes.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.essay_sections")

SWITCH = "essay_sections"
# Sized for the smallest lane in the author chain (:11441, 4096 tokens): notes + the whole previous section + 900 out.
_GROUP_CHARS = 5000
_PRIOR_CHARS = 3000      # earlier-reading notes in one comparison call
_WRITTEN_CHARS = 4000    # written sections in one comparison call
_TRIES = 2


def on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(SWITCH))
    except Exception:
        return False


def pack(units: list[str], room: int) -> list[str]:
    """Whole units in order, joined into blocks of at most `room`; a unit larger than `room` is a block by itself."""
    blocks: list[str] = []
    for u in units:
        if blocks and len(blocks[-1]) + 1 + len(u) <= room:
            blocks[-1] += "\n" + u
        else:
            blocks.append(u)
    return blocks


def _units(block: str) -> list[str]:
    """The notes of a block as whole units, without its '──' heading line."""
    from core.essay_grade_groups import note_units
    return [u for u in note_units(block) if not u.startswith("──")]


async def _write(call_json, base_urls, system: str, user: str, temperature: float) -> dict:
    """One section call, tried twice. Returns the reply with a usable 'section', or {}."""
    for _ in range(_TRIES):
        try:
            data = await call_json(base_urls, system, user, max_tokens=900, temperature=temperature)
        except Exception as exc:
            logger.info("[essay] section call failed: %r", exc)
            continue
        if isinstance(data, dict) and len(str(data.get("section", "")).strip()) >= 60:
            return data
    return {}


def _system(title: str, thesis: str, headings: list[str], prev: str, task: str, schema: str) -> str:
    return (
        "/no_think\nI am writing one section of my essay on '" + title + "'. It is scholarship about the book's "
        "subject, never about myself, grounded in what my notes say.\n"
        + (("My essay argues: " + thesis + "\n") if thesis else "")
        + (("Sections I have already headed: " + "; ".join(headings) + "\n") if headings else "")
        + (("My previous section:\n" + prev + "\nI go on from it and do not say again what it says.\n") if prev else "")
        + task + " I write it from what I remember and understand, in my own voice. 200-350 words, no heading "
        "inside the text. Output ONLY JSON: " + schema
    )


async def compose_once(call_json, base_urls, title: str, body: str, other_section: str, prior_section: str,
                       sources_line: str, regen: bool = False) -> tuple[str, dict]:
    """(essay, path record). essay is '' when any section failed to form."""
    own = pack(_units(body), _GROUP_CHARS)
    other = pack(_units(other_section), _GROUP_CHARS)
    earlier = pack(_units(prior_section), _PRIOR_CHARS)
    if not own and not other:                      # only an earlier reading exists: it is the material
        own, earlier = pack(_units(prior_section), _GROUP_CHARS), []
    temp = 0.7 if regen else 0.5
    thesis, prev = "", ""
    chunks: list[str] = []
    heads: list[str] = []
    words: list[int] = []

    def failed(what: str) -> tuple[str, dict]:
        return "", {"path": "none", "reason": ("section calls: " + what + " did not form")[:160]}

    groups = [("own", b) for b in own] + [("other", b) for b in other]
    for i, (kind, block) in enumerate(groups, 1):
        first = not chunks
        if kind == "own":
            task = ("This is one group of my notes on the book (%d of %d); the other groups are written as their own "
                    "sections." % (i, len(own)))
            user = "My notes on '" + title + "':\n" + block
        else:
            task = ("These notes are from OTHER books, not from '" + title + "'. I write how they bear on it and say "
                    "which book each thing came from.")
            user = "My notes from other books:\n" + block + sources_line
        if first:
            task += (" This section opens the essay: I state the one organising claim my essay argues and set out "
                     "its ground.")
            schema = "{\"thesis\": \"<the claim>\", \"section\": \"...\"}"
        else:
            schema = "{\"heading\": \"<a short heading>\", \"section\": \"...\"}"
        data = await _write(call_json, base_urls, _system(title, thesis, heads, prev, task, schema), user, temp)
        if not data:
            return failed("section %d of %d" % (i, len(groups)))
        text = str(data["section"]).strip()
        if first:
            thesis = str(data.get("thesis", "")).strip()
            chunks.append(text)
        else:
            head = str(data.get("heading", "")).strip() or "Section %d" % i
            heads.append(head)
            chunks.append("## " + head + "\n\n" + text)
        words.append(len(text.split()))
        prev = text

    if earlier:
        written = pack(list(chunks), _WRITTEN_CHARS)
        n = max(len(earlier), len(written))
        compared: list[str] = []
        for k in range(n):
            head = "What I understood before" + ("" if n == 1 else " (%d of %d)" % (k + 1, n))
            task = ("This section compares an earlier reading of this book with what I have written now: what I "
                    "understand that I did not before, or what held up.")
            user = ("My notes from an EARLIER reading of '" + title + "':\n" + earlier[k % len(earlier)]
                    + "\n\nWhat I have written this time:\n" + written[k % len(written)])
            data = await _write(call_json, base_urls,
                                _system(title, thesis, [], compared[-1] if compared else "", task,
                                        "{\"section\": \"...\"}"), user, temp)
            if not data:
                return failed("comparison section %d of %d" % (k + 1, n))
            text = str(data["section"]).strip()
            compared.append(text)
            heads.append(head)
            chunks.append("## " + head + "\n\n" + text)
            words.append(len(text.split()))

    plan = {"thesis": thesis[:300], "words": words,
            "sections": [{"heading": h[:80], "covers": ""} for h in [""] + heads],
            "groups": {"own": len(own), "other": len(other), "comparison": len(chunks) - len(groups)}}
    return "\n\n".join(chunks), {"path": "section_calls", "plan": plan}
