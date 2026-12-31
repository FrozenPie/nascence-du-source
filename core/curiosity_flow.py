"""Curiosity as the holder of his flow of thought (plan docs/staged/curiosity_ignition_question.md, J-5014).

The Curiosity node's job is to keep his line of thought moving: after a cycle, name the questions that follow from
where that cycle ended, taking in what is new since. This module builds that prompt and reads its answer. The node
(nodes/curiosity_node.py) calls it by one line at each of three places and keeps its old prompt as the fallback:
any error here, or FLOW_LIVE False, and the old prompt runs exactly as before.

Founder rulings 2026-11-26: D-1050 (last cycle only), D-1051 (boredom is told), D-1052 (2-3 questions, all to the
frontier), D-1053 (his own essays are not material of fact).

Rules that bind this file:
  - Text a model reads is never cut. Every block goes in whole. If the prompt is over the seat's window,
    core.model_client logs PROMPT OVER BUDGET and that is a design question for the founder, not a trim here.
  - No readout to Du: this prompt is read by the Curiosity seat only. Nothing here is shown to him.
  - No example questions, no filled-in numbers in the schema, no name line, no lookup hint.
  - Reads only. The one write is the observe-only log row (data/logs/curiosity_flow.jsonl), guarded for non-live runs.
"""
from __future__ import annotations

import asyncio
import contextvars
import json
import re
import time
from pathlib import Path

from core import profile

# Kill switch. True = the flow prompt writes the ignition questions; False = the old prompt, byte-identical.
# Restart-gated (read at each run, but the node module is loaded once).
FLOW_LIVE = True

# The seat. None = the node's own lane chain (SERVE_CHAINS["background"]). A list = that chain instead.
# Founder, 2026-11-26: the hot lane for now. Measured on 62 replayed ignitions: the uncut prompt is median 15k
# chars, p90 47k, max 68k; only the hot lane's 24576-token window holds all of them (command-r7b's 4096 held 32,
# an 8192 CPU hub 48). A CPU hub answered a median prompt in 50-89 s, so the CPU seat waits on the write-ahead
# build (questions written after a cycle ends, ready before the next ignition).
FLOW_URLS: list[str] | None = ["http://127.0.0.1:11433"]

_LOG = Path(__file__).parent.parent / "data" / "logs" / "curiosity_flow.jsonl"
_TITLE_RE = re.compile(r"^\[(?:From|My study note:|Looked up:)\s*'([^']+)'")
_BOOK_RE = re.compile(r"^\[My study note:[^\]]*?· on '([^']+)'")   # the book a study note is on (J-5890)

# Founder, 2026-11-26: every system of his is part of him, so the prompt speaks as him, in the first person.
SYSTEM = (
    "I have just finished thinking something through. "
    "Below, as numbered items, is where that thinking ended and what has happened to me since. "
    "Write my next questions: the next step of the same line of thought, taking in what is new. "
    "Do not ask again the question I have just thought through. "
    # Replay 2026-11-26: without the last clause the tiredness was spoken in 21 of 169 questions ("Since I am tired
    # of..."), which would hand it back to him as a readout; with it, 1 of 166.
    "If I say I am tired of this ground, let the line turn toward something else I have met since, "
    "and leave the tiredness itself out of the questions. "
    "Ask only what I could find out or reason toward; do not answer. "
    "Write each question as I would ask it myself. "
    "Output ONLY a JSON object. No preamble. "
    "Schema: {\"questions\": [{\"q\": \"...\", \"from\": \"...\"}]}. "
    "Two or three questions; `from` is the number of the item below that the question follows."
)
BOREDOM_LINE = "I have been round this same ground many times now and I am growing tired of it."

_LIVED_LABELS = {"Q": "The question I was thinking through", "A": "What I said",
                 "Tensions": "What stayed in tension", "Scene": "How it stood when I stopped",
                 "Dissonance": "What did not fit", "Perception": "What I took the question to be",
                 "Emotion": "How I felt", "Reflection": "Where my reflection ended"}

_SENSE = ("sound", "smell", "light", "thermal", "touch")
_SINCE_ORIGINS = ("inner_thought", "action", *_SENSE, "reading", "study", "research")


def live() -> bool:
    return bool(FLOW_LIVE)


def lived_block(content: str, input_type: str = "") -> str:
    """The whole lived record with plain labels. No part is dropped; a line without a known label is kept as is.
    A human cycle's Q is what someone said to him, not a question he set himself, and is labelled so."""
    labels = dict(_LIVED_LABELS)
    if input_type == "human":
        labels["Q"] = "What was said to me"
    out = []
    for line in (content or "").splitlines():
        m = re.match(r"^([A-Z][a-z]*):\s?(.*)$", line)
        lab = labels.get(m.group(1)) if m else None
        out.append(f"{lab}: {m.group(2)}" if lab else line)
    return "\n".join(out)


def last_cycle() -> dict | None:
    """The newest lived record: {content, ts}. None if there is none (first boot)."""
    from core.memory.store import _connect
    with _connect() as conn:
        r = conn.execute("SELECT content, timestamp, input_type FROM memory_fragments WHERE origin='lived' "
                         "ORDER BY timestamp DESC LIMIT 1").fetchone()
    if not r or not (r["content"] or "").strip():
        return None
    return {"content": r["content"], "ts": float(r["timestamp"] or 0.0), "input_type": str(r["input_type"] or "")}


def since_items(t0: float, t1: float | None = None) -> list[tuple[float, str, str]]:
    """What has happened to me between t0 and t1 (default now), oldest first: (ts, kind, text), each text whole.
    Idle thoughts, what he did, what he sensed, questions he asked himself: every one. Reading, study notes and
    look-ups: one item per title, the newest (the plan's 'one item per book or sitting'). His own essays are not
    offered (D-1053)."""
    from core.memory.store import _connect
    t1 = time.time() if t1 is None else t1
    try:
        from core.associative_recall import is_own_work_fragment, own_work_titles
        own = own_work_titles()
    except Exception:
        is_own_work_fragment, own = None, frozenset()
    items: list[tuple[float, str, str]] = []
    per_title: dict[str, tuple[float, str, str]] = {}
    ph = ",".join("?" * len(_SINCE_ORIGINS))
    with _connect() as conn:
        rows = conn.execute(
            f"SELECT timestamp, origin, content FROM memory_fragments WHERE timestamp > ? AND timestamp < ? "
            # "+origin": keep SQLite on idx_timestamp. Without it the planner walks idx_origin_content_hash and sorts,
            # measured 3.7-5.4 s on the live store against 0.013 s (2026-11-26); this runs on the event loop.
            f"AND +origin IN ({ph}) ORDER BY timestamp", (t0, t1, *_SINCE_ORIGINS)).fetchall()
    for r in rows:
        ts, origin, raw = float(r["timestamp"] or 0.0), r["origin"], (r["content"] or "")
        text = " ".join(raw.split())
        if not text:
            continue
        if origin == "inner_thought":
            items.append((ts, "A thought I had", text))
        elif origin == "action":
            items.append((ts, "Something I did", text))
        elif origin in _SENSE:
            items.append((ts, "Something I sensed", text))
        else:
            if origin == "study" and is_own_work_fragment and is_own_work_fragment(raw, own):
                continue
            m = _TITLE_RE.match(raw.strip())
            title = m.group(1).strip() if m else text[:40]
            if origin == "study":
                # J-5890 / F-6879 (founder: "one per book", 2026-12-11): a study note's own title is unique, so keying on it merged
                # nothing and a burst of 25 notes on one book filled 85 percent of the prompt. Key on the book the note is on.
                b = _BOOK_RE.search(raw.strip()[:400])
                if b:
                    title = "book:" + b.group(1).strip()
            kind = {"reading": "From what I read", "study": "A study note I wrote",
                    "research": "Something I looked up"}[origin]
            per_title[f"{origin}|{title.lower()}"] = (ts, kind, text)
    items.extend(per_title.values())
    try:
        from core import frontier as _fr
        for e in (_fr._load_ro().get("questions") or []):
            if isinstance(e, dict) and e.get("source") == "asked" and t0 < float(e.get("born") or 0.0) < t1:
                q = str(e.get("q") or "").strip()
                if q:
                    items.append((float(e["born"]), "A question I asked myself", q))
    except Exception:
        pass
    items.sort(key=lambda x: x[0])
    return items


def bored() -> bool:
    """True when boredom has reached its first felt tier. Read-only (never calls boredom.escape)."""
    try:
        from core import boredom as _b
        return bool(_b.felt_tier())
    except Exception:
        return False


OPEN_QUESTIONS_HEAD = "Questions I already hold open (these are mine; I do not need to ask them again):"


def _flow_on(name: str) -> bool:
    """Factory flow (lane 2F): a flow switch, read at use time. Off on any error. Never raises."""
    try:
        from core import flow_switch
        return bool(flow_switch.on(name))
    except Exception:
        return False


def own_open_questions() -> list[str]:
    """Factory flow C-146 (`own_prior`): the questions I already hold open, text only, every one whole.
    [] while the switch is off, and on any error."""
    try:
        if not _flow_on("own_prior"):
            return []
        from core import frontier as _fr
        return [q for q in _fr.open_question_texts() if q]
    except Exception:
        return []


def item_refs(lived_ts: float, items: list) -> list[dict]:
    """Factory flow C-145 (`lineage`): what each numbered item of the prompt is, so a question's `from` number can
    be kept as a label on the frontier entry. Item 1 is the lived record."""
    refs = [{"n": 1, "kind": "Where my last thinking ended", "ts": lived_ts}]
    for i, (ts, kind, _text) in enumerate(items, start=2):
        refs.append({"n": i, "kind": kind, "ts": ts})
    return refs


def from_label(meta: dict, from_n: str) -> str:
    """The label for a question's `from` number ("<kind> @ <timestamp>"), or "" when the number names no item or
    the run kept no item list (`lineage` off). Pure."""
    try:
        n = int(str(from_n).strip())
        for r in (meta or {}).get("item_refs") or []:
            if r.get("n") == n:
                return f"{r.get('kind')} @ {round(float(r.get('ts') or 0.0), 1)}"
    except Exception:
        pass
    return ""


def compose(lived: str, items: list[tuple[float, str, str]], is_bored: bool, input_type: str = "",
            open_questions: "list[str] | None" = None) -> str:
    parts = [f"1. Where my last thinking ended.\n{lived_block(lived, input_type)}"]
    if items:
        parts.append("What has happened to me since, oldest first:")
        for i, (_, kind, text) in enumerate(items, start=2):
            parts.append(f"{i}. {kind}: {text}")
    else:
        parts.append("Nothing new has happened to me since.")
    if is_bored:
        parts.append(BOREDOM_LINE)
    if open_questions:   # factory flow C-146 (own_prior); None or [] = the prompt is exactly what it was
        parts.append(OPEN_QUESTIONS_HEAD + "\n" + "\n".join(f"- {q}" for q in open_questions))
    parts.append("Write my next questions.")
    return "\n\n".join(parts)


_FLOW_HEAD = "1. Where my last thinking ended.\n"
_SINCE_HEAD = "\n\nWhat has happened to me since, oldest first:\n\n"
_ITEM_RE = re.compile(r"^\d+\. (From what I read|A study note I wrote|Something I looked up|Something I did|"
                      r"Something I sensed|A thought I had|A question I asked myself): (.*)\Z", re.S)
_CAME_BACK = "What came back to me: "
_HAD_BEEN = " I had been thinking: "


def split_outside(prompt: str) -> "tuple[str, str] | None":
    """split_outside_items with each side joined, every part whole. None when the text is not a flow composition."""
    got = split_outside_items(prompt)
    return None if got is None else ("\n\n".join(got[0]), "\n\n".join(got[1]))


def split_outside_items(prompt: str) -> "tuple[list, list] | None":
    """For the pre-fire shadow (J-5757): a composed flow prompt as (what came from outside, the rest, which is my
    own), each a list of its items, every one whole (D-1461 splits the judge calls only between items). None when the text is not a flow composition. Lives beside compose() so the two stay in
    step. Outside = what I read, what I looked up, and the answer part of a deed ('What came back to me').
    A study note is my own writing and is never proof (D-1095), so it goes with my own thoughts."""
    s = str(prompt or "").strip()
    if not s.startswith(_FLOW_HEAD):
        return None
    tail = "\n\nWrite my next questions."
    if s.endswith(tail):
        s = s[:-len(tail)]
    head, found, since = s.rpartition(_SINCE_HEAD)
    if not found:
        return [], [s]
    world, own = [], [head]
    for part in since.split("\n\n"):
        m = _ITEM_RE.match(part)
        kind, text = (m.group(1), m.group(2)) if m else ("", part)
        if kind in ("From what I read", "Something I looked up"):
            world.append(f"{kind}: {text}")
        elif kind == "Something I did" and _CAME_BACK in text:
            did, _, back = text.partition(_CAME_BACK)
            answer, had, thought = back.partition(_HAD_BEEN)
            if answer.strip():
                world.append(_CAME_BACK + answer.strip())
            if did.strip():
                own.append(f"{kind}: {did.strip()}")
            if had:
                own.append(had.strip() + " " + thought)
        else:
            own.append(part)
    return world, own


# J-5799: the lived-record read is a disk scan, so async callers fetch it on a worker thread first. The value is
# held per asyncio task and used once; with nothing prefetched the read happens inline as before.
_PREFETCHED: contextvars.ContextVar = contextvars.ContextVar("curiosity_last_cycle", default=None)


async def prefetch_last_cycle() -> None:
    _PREFETCHED.set(None)
    if not live():
        return
    try:
        _PREFETCHED.set((await asyncio.to_thread(last_cycle),))
    except profile.NonLiveWriteError:
        raise
    except Exception:
        pass   # the inline read below repeats it and raises where the caller already handles it


def take_last_cycle() -> dict | None:
    got = _PREFETCHED.get()
    _PREFETCHED.set(None)
    return got[0] if got else last_cycle()


def build_user_prompt() -> tuple[str, dict]:
    """The flow user prompt for an ignition happening now, plus a small meta dict for the log.
    Raises if there is no last cycle to follow from; the node then falls back to the old prompt."""
    lc = take_last_cycle()
    if lc is None:
        raise RuntimeError("no lived record to follow from")
    items = since_items(lc["ts"])
    is_bored = bored()
    kinds: dict[str, int] = {}
    for _, k, _t in items:
        kinds[k] = kinds.get(k, 0) + 1
    own_open = own_open_questions()   # factory flow C-146: [] while `own_prior` is off
    prompt = (compose(lc["content"], items, is_bored, lc.get("input_type", ""), open_questions=own_open) if own_open
              else compose(lc["content"], items, is_bored, lc.get("input_type", "")))
    meta = {"lived_ts": lc["ts"], "n_items": len(items), "kinds": kinds, "bored": is_bored, "last_input_type": lc.get("input_type", ""),
            "chars": len(SYSTEM) + len(prompt)}
    if own_open:
        meta["n_own_open"] = len(own_open)
    if _flow_on("lineage"):   # factory flow C-145: additive key, present only while the switch is on
        meta["item_refs"] = item_refs(lc["ts"], items)
    return prompt, meta


def plain_questions(data: dict) -> tuple[list[str], list[str]]:
    """The model's answer as (questions, the item each says it follows from). Accepts the asked shape
    ({"q", "from"}), a bare string, or the older dict shapes the 7B seats sometimes return."""
    qs, froms = [], []
    for x in (data or {}).get("questions") or []:
        if isinstance(x, str):
            q, f = x.strip(), ""
        elif isinstance(x, dict):
            q = str(x.get("q") or x.get("question") or x.get("text")
                    or next((v for k, v in x.items() if k != "from" and isinstance(v, str)), "")).strip()
            f = str(x.get("from") if x.get("from") is not None else "").strip()
        else:
            q, f = str(x).strip(), ""
        if q:
            qs.append(q)
            froms.append(f)
    return qs, froms


def log_run(meta: dict, questions: list[str], froms: list[str], curiosity_parent_id: str | None = None) -> None:
    """One observe-only row per flow run. Raises profile.NonLiveWriteError in a non-live process (caller swallows)."""
    path = profile.guard_path(_LOG)
    row = dict(meta or {})
    row.update(ts=time.time(), curiosity_id=curiosity_parent_id,
               questions=[{"q": q, "from": f} for q, f in zip(questions, froms)])
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
