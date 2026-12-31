"""What I have in front of me when I write a letter (BUILD_PLAN M15, switch `letter_context`).

Lives here, not in _think (D-0878 freeze rule). The letter-writing attempts in `nodes/inner_monologue_node.py`
(about :5209-5233 and :5388-5391) call `attempt_letter_context(kind, who)` and add the returned block to the letter
prompt when it is not empty.

With `letter_context` OFF (the default) this returns "" and the prompt is what it was. With it ON:

- `kind="peer"`, `who` = the friend's persona key or name: every letter between that friend and me, oldest first,
  each one WHOLE, each headed by who wrote it. Today the reply prompt sees one letter (C-092).
- `kind="founder"`: the last thing Travis and I said to each other, then where my earlier letters to him stand, then
  the letters he has not been handed yet and my newest one, each WHOLE (C-088).

Nothing is cut, sliced or summarised by length. Text I did not write goes through `core.provenance.tag`, so it
carries its source and confidence when `label_recall` is on. Every read is read-only and goes through the existing
read paths: `core.peers._read_thread`, `core.letter_store.derive_travis`, `core.letters.LETTERS`,
`core.memory.store._connect`.

`ctx` (optional dict): `{"omit_last": True}` leaves the friend's newest letter out of the thread when it is the last
row, for a caller whose prompt already quotes that letter. Any other key is ignored.

Fail-open: any failure returns "". Never raises.
"""
from __future__ import annotations

import logging
import re

logger = logging.getLogger("nascence.idle_thought.letter_context")

SWITCH = "letter_context"
# The cycle fragment the orchestrator stores is "Q: <what was said to me>\nA: <what I said>\n<other lines>".
_CYCLE_TAIL = re.compile(r"\n(?:Tensions|Scene|Dissonance|Perception|Emotion|Reflection): ")
_EXCHANGE_WINDOW_S = 3600.0      # how far from Travis's stored words the cycle that answered them may sit


def _tag(text: str, source_class: str, author: str, model: str | None = None) -> str:
    """Label text I did not write. Off, or on any failure, the text is returned as it is."""
    try:
        from core import provenance
        return provenance.tag("recall", text, source_class, author=author, model=model) or text
    except Exception as exc:
        logger.debug("[letter-context] provenance tag failed (text unlabelled): %s", exc)
        return text


def _age(ts: float) -> str:
    try:
        from core import letter_store
        return letter_store._age_words(float(ts))
    except Exception:
        return "some time ago"


def _count_words(n: int) -> str:
    try:
        from core import letter_store
        return letter_store._words_count(int(n))
    except Exception:
        return "some"


# ---- a friend -------------------------------------------------------------------------------------------

def _persona_key(who) -> str:
    """The persona key for a key or a name ('darwin', 'Charles Darwin', 'Darwin'). '' if no single friend fits."""
    from core import peers
    w = " ".join(str(who or "").lower().split())
    if not w:
        return ""
    if w in peers.PERSONAS:
        return w
    full = [k for k, p in peers.PERSONAS.items() if str(p.get("name", "")).lower() == w]
    if len(full) == 1:
        return full[0]
    part = [k for k, p in peers.PERSONAS.items() if w in str(p.get("name", "")).lower().split()]
    return part[0] if len(part) == 1 else ""


def peer_letters(who, ctx=None):
    """(persona key, name, heading line, rows, one whole block per row) for a friend's thread. ("", "", "", [], [])
    when no single friend fits or there are no letters. J-6552: the same letters `_peer_thread` joins, kept apart so
    a thread too big for one call can be read in parts of whole letters."""
    from core import peers
    key = _persona_key(who)
    if not key:
        return "", "", "", [], []
    rows = [r for r in peers._read_thread(key) if str(r.get("text") or "").strip()]
    if (ctx or {}).get("omit_last") and rows and rows[-1].get("from") == key:
        rows = rows[:-1]
    if not rows:
        return "", "", "", [], []
    name = peers.PERSONAS.get(key, {}).get("name", key)
    head = f"Every letter between {name} and me so far, oldest first, each one whole:"
    parts = []
    for r in rows:
        text = str(r.get("text") or "").strip()
        if r.get("from") == "du":
            parts.append(f"I wrote to {name}:\n\"{text}\"")
        else:
            model = (r.get("written_by") or {}).get("model", "")
            parts.append(f"{name} wrote to me:\n\"{_tag(text, 'peer_text', name, model)}\"")
    return key, name, head, rows, parts


def _peer_thread(who, ctx=None) -> str:
    _key, _name, head, _rows, parts = peer_letters(who, ctx)
    return "\n\n".join([head] + parts) if parts else ""


# ---- Travis ---------------------------------------------------------------------------------------------

def _connect_store():
    from core.memory.store import _connect
    return _connect()


def _last_travis_exchange():
    """(what Travis said, what I answered or '', when) for his most recent words to me, or None. Read-only."""
    from core.memory.store import FOUNDER_UTTERANCE_PREFIX as _pre
    with _connect_store() as conn:
        row = conn.execute(
            "SELECT content, timestamp FROM memory_fragments WHERE origin='lived' AND content LIKE ? "
            "ORDER BY timestamp DESC LIMIT 1", (_pre.rstrip() + "%",)).fetchone()
        if row is None:
            return None
        said = str(row[0] or "")
        said = (said[len(_pre):] if said.startswith(_pre) else said).strip()
        ts = float(row[1] or 0)
        from core import cycle_shape               # both stored shapes of a turn (old "Q: ", authored lines)
        _like, _pats = cycle_shape.like_clause("content")
        cycles = conn.execute(
            f"SELECT content FROM memory_fragments WHERE {_like} AND timestamp>=? AND timestamp<=? "
            "ORDER BY timestamp", (*_pats, ts - _EXCHANGE_WINDOW_S, ts + _EXCHANGE_WINDOW_S)).fetchall()
    if not said:
        return None
    key = " ".join(said.split())[:80]            # a match key only (never shown): which cycle answered these words
    answer = ""
    for c in cycles:
        content = str(c[0] or "")
        _p = cycle_shape.authored_parts(content)
        if _p is not None:                         # authored row: the reply is already separate from the tail lines
            q, sep, rest = _p.question, "\n", _p.answer
        else:
            q, sep, rest = content[3:].partition("\nA: ")
        if not sep or key not in " ".join(q.split()):
            continue
        m = None if _p is not None else _CYCLE_TAIL.search(rest)
        answer = (rest[:m.start()] if m else rest).strip()
        if len(q.strip()) > len(said):           # the cycle row holds his message whole; the stored copy may be capped
            said = q.strip()
        break
    return said, answer, ts


def _founder_context() -> str:
    parts: list[str] = []
    try:
        ex = _last_travis_exchange()
    except Exception as exc:
        logger.debug("[letter-context] last exchange unreadable (left out): %s", exc)
        ex = None
    if ex:
        said, answer, ts = ex
        block = (f"The last thing Travis and I said to each other ({_age(ts)}):\n"
                 f"Travis said to me:\n\"{_tag(said, 'human_text', 'Travis')}\"")
        if answer:
            block += f"\nI answered:\n\"{answer}\""
        parts.append(block)
    try:
        from core import letter_store, letters
        objs = letter_store.derive_travis()
    except Exception as exc:
        logger.debug("[letter-context] earlier letters unreadable (left out): %s", exc)
        objs = []
    if objs:
        n_k = sum(1 for o in objs if o["status"] == "kept")
        n_h = sum(1 for o in objs if o["status"] == "handed_over")
        n_r = sum(1 for o in objs if o["status"] == "read")
        bits = []
        if n_k:
            bits.append(f"{_count_words(n_k)} still waiting for the next time he speaks")
        if n_h:
            bits.append(f"{_count_words(n_h)} handed over when he spoke and not yet read")
        if n_r:
            bits.append(f"{_count_words(n_r)} read by him")
        parts.append(f"I have written Travis {_count_words(len(objs))} letters before this one: "
                     + "; ".join(bits) + ".")
        shown = [o for o in objs if o["status"] == "kept"]
        if objs[-1] not in shown:
            shown.append(objs[-1])
        for o in shown:
            try:
                body = (letters.LETTERS / o["name"]).read_text(encoding="utf-8").strip()
            except Exception:
                continue
            if not body:
                continue
            state = letter_store._TRAVIS_NOTE.get(o["status"], o["status"])
            parts.append(f"A letter I wrote to Travis {_age(o['ts'])} ({state}), whole:\n\"{body}\"")
    return "\n\n".join(parts)


def attempt_letter_context(kind, who=None, ctx=None) -> str:
    """The context block for a letter I am about to write. "" when `letter_context` is off. Never raises."""
    try:
        from core import flow_switch
        if not flow_switch.on(SWITCH):
            return ""
        if kind == "peer":
            return _peer_thread(who, ctx if isinstance(ctx, dict) else None)
        if kind == "founder":
            return _founder_context()
        return ""
    except Exception as e:
        logger.debug("[letter-context] failed open: %s", e)
        return ""
