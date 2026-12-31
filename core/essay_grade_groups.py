"""J-5643 / D-1302 (Travis), F-6567: grade a capstone essay in several calls when it does not fit one window.

Switch `essay_groups` (core/flow_switch.py), default OFF. An essay whose whole prompt fits goes to the single grader
in core.left_lane as before. Otherwise the notes are checked in groups of WHOLE notes: each call gets one group and a
run of WHOLE numbered essay sentences, and says which sentences that group supports. A sentence counts when any group
supports it (a claim missing from one group may sit in another, so group scores are not averaged):
    grounded       = share of essay sentences supported by a group of the notes on this book
    grounded_wider = share supported by any group, this book or the wider reading
Nothing is cut or left out. A failed or unreadable call, or a note or sentence too big for any group, leaves the essay
ungraded (None): a grade over part of the notes would understate it.
"""
from __future__ import annotations

from core.gauge_lines import hide_in_payload as _hide_in_payload
from core import prompt_call_provenance as _pcp   # J-6157: hash-only row per raw send
import json
import logging
import re

import aiohttp

logger = logging.getLogger("nascence.left_lane")

SWITCH = "essay_groups"
_ESSAY_PART_CHARS = 8000      # one run of numbered sentences; a longer essay is checked in several runs
_WRAP_CHARS = 400             # title line and the two headings
_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")

_TASK = (
    "TASK (check a capstone essay against one group of notes): The Master has finished a book and written an essay "
    "on what it taught him about the world. You are the truth-self. You are given ONE group of his notes (there are "
    "other groups, checked separately) and numbered sentences from his essay. List the numbers of the sentences that "
    "make a solid, factual claim about the world which THESE notes support. Leave out a sentence these notes do not "
    "support, and leave out impression, metaphor and self-reflection. It is normal for most sentences to be absent "
    "from one group. Be a fair but honest examiner.\n"
    "Output ONLY a valid JSON object. No preamble.\n"
    "Schema: {\"supported\": [<sentence numbers>]}  (an empty list when these notes support none)"
)


def on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(SWITCH))
    except Exception:
        return False


def note_units(text: str) -> list[str]:
    """The notes as whole units: a line opening '- ' or the earlier-reading rule starts one, other lines join it."""
    units: list[str] = []
    for line in (text or "").strip().split("\n"):
        if not line.strip():
            continue
        if not units or line.startswith(("- ", "──")):
            units.append(line)
        else:
            units[-1] += "\n" + line
    return units


def essay_units(essay: str) -> list[tuple[int | None, str]]:
    """[(number, sentence)]; a '#' heading line is kept for context with no number and is not scored."""
    out: list[tuple[int | None, str]] = []
    n = 0
    for line in (essay or "").split("\n"):
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            out.append((None, line))
            continue
        for s in _SENT_SPLIT.split(line):
            n += 1
            out.append((n, s))
    return out


def pack(items: list[str], room: int) -> list[list[int]] | None:
    """Indexes of `items` in order, grouped so each group joined by newlines fits `room`. None if one item cannot."""
    groups: list[list[int]] = []
    size = 0
    for i, item in enumerate(items):
        if len(item) > room:
            return None
        if groups and size + 1 + len(item) <= room:
            groups[-1].append(i)
            size += 1 + len(item)
        else:
            groups.append([i])
            size = len(item)
    return groups


async def _ask(system: str, user: str) -> list[int]:
    """One call to the grader hub. Raises on any failure or unreadable reply."""
    from core import dreamer_engine as _dreamer
    from core import left_lane as ll
    payload = {
        "model": ll.MODEL,
        "stream": False,
        "keep_alive": "30m",
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": user}],
        "options": {"temperature": 0.0, "num_predict": ll.MAX_TOKENS, "num_gpu": 0},
        "format": "json",
    }
    async with aiohttp.ClientSession() as session:
        ll._note_call(payload)
        _pcp.observe_payload(payload, ll.BASE_URL)
        async with ll._tel_lat.raw_http_latency(ll.BASE_URL, ll.MODEL), session.post(**_dreamer.post_args(ll.BASE_URL, _hide_in_payload(payload)),
                timeout=aiohttp.ClientTimeout(total=ll.JUDGE_TIMEOUT_S)) as resp:
            if hasattr(ll, "_log_error_body"):   # a Du booted before J-5644 holds the old left_lane
                await ll._log_error_body(resp, "essay-grade group")
            resp.raise_for_status()
            data = _dreamer.chat_reply(await resp.json())
    got = json.loads((data.get("message") or {}).get("content") or "")["supported"]
    if not isinstance(got, list):
        raise ValueError("supported is not a list")
    return [int(x) for x in got]


async def grade(title: str, book_notes: str, essay: str, wider_notes: str = "") -> dict | None:
    """Same shape as left_lane.grade_essay's result, or None (ungraded). Never raises."""
    try:
        from core import left_lane as ll
        sentences = essay_units(essay)
        lines = [s if n is None else f"{n}. {s}" for n, s in sentences]
        parts = pack(lines, _ESSAY_PART_CHARS)
        system = ll._emissary.constitution() + "\n\n" + _TASK
        total = sum(1 for n, _ in sentences if n is not None)
        if not total or parts is None:
            logger.warning("[left-lane] PROMPT OVER BUDGET: essay '%s' has no sentence to check or one too big for a "
                           "group; not sent, not cut, ungraded", title)
            return None
        calls: list[tuple[str, set, str]] = []          # (which notes, sentence numbers asked, user message)
        for part in parts:
            asked = {sentences[i][0] for i in part if sentences[i][0] is not None}
            if not asked:
                continue
            body = "\n".join(lines[i] for i in part)
            room = ll._PROMPT_CHARS - len(body) - len(title) - _WRAP_CHARS
            for which, label, notes in (("book", "on THIS book", book_notes),
                                        ("wider", "from his WIDER reading", wider_notes)):
                units = note_units(notes)
                groups = pack(units, room)
                if groups is None:
                    logger.warning("[left-lane] PROMPT OVER BUDGET: essay '%s' has a note %s too big for a group; "
                                   "not sent, not cut, ungraded", title, label)
                    return None
                for g in groups:
                    block = "\n".join(units[i] for i in g)
                    calls.append((which, asked, f"The book: '{title}'.\n\nOne group of his notes {label}:\n{block}"
                                                f"\n\nSentences from his essay:\n{body}"))
        if not calls:
            return None                                  # no notes at all: nothing to grade against
        found = {"book": set(), "wider": set()}
        per_group = []
        for k, (which, asked, user) in enumerate(calls, 1):
            try:
                got = set(await _ask(system, user)) & asked
            except Exception as exc:
                logger.info("[left-lane] essay-grade group %d of %d failed, essay ungraded: %r", k, len(calls), exc)
                return None
            found[which] |= got
            per_group.append([which, len(got), len(asked)])
        grounded = len(found["book"]) / total
        wider = len(found["book"] | found["wider"]) / total
        logger.info("[left-lane] graded essay '%s' in %d groups: grounded=%.2f wider=%.2f", title, len(calls),
                    grounded, wider)
        n_book, n_wider, n_essay = len(book_notes or ""), len(wider_notes or ""), len(essay or "")
        return {"grounded": round(grounded, 3), "grounded_wider": round(wider, 3), "feedback": "",
                "chars": {"book": n_book, "book_in": n_book, "wider": n_wider, "wider_in": n_wider,
                          "essay": n_essay, "essay_in": n_essay, "sentences": total, "groups": per_group}}
    except Exception as exc:
        logger.info("[left-lane] grouped essay-grade unavailable (fail-open): %r", exc)
        return None
