"""The own-act link record (plan docs/staged/own_act_grounding.md section 8b; D-1216 a b, D-1218 b; job J-5424).

Called once per bound idle thought from `after_thought_bind`, after the deed record step, in a background thread.
Switch `own_act_link`, default OFF. It is a join and a record: no language model, no prompt reads the file, nothing
goes back to me. The only computation is the local sentence embedder my memory already uses.

Two things mark a claim of mine (D-1216):
  a) a world question I voiced myself (frontier source "asked", from my own train, still open or provisional) that a
     deed of mine then answered about;
  b) a later meeting: a percept new to this process, or a deed of mine that did not go through, that is about
     something I said in an earlier thought. Earlier thoughts are the last 200 bound while this process runs.
The claim return (D-1219) is not built here.

Standing is in words (D-1218): what a lookup or a person said is "told to me" with its source and never becomes
"checked by me". The percept ledger carries no failure flag, so "did not hold when I tried" is never written here.

Rows in data/own_act_links.jsonl, every text whole: kind "link", then kind "after" (same id) with my next thought.
A link still waiting for its next thought at a restart gets no "after" row.

Match thresholds, fixed on logged data before the build (docs/lab/J-5424_data/J-5424_calibrate.py: 99 deed records,
8501 asked questions, 249 first-time percepts, best sentence pair by cosine, samples read per score band by Claude):
below 0.65 (question) and below 0.70 (thought) the sampled pairs mostly shared a mood or one word, not a thing.
The founder's 30-row read (pass 24) is what checks them.

Match rule changes (J-6094, after a 30-row pre-read, F-7046): a failed-deed line never meets the thought its own words
came from (_is_echo), and the deed phrase is matched only when the answer says something about it (_deed_world).
"""
from __future__ import annotations

import json
import logging
import re
import threading
import time
import uuid
from collections import deque
from pathlib import Path

logger = logging.getLogger("nascence.idle_thought.own_act_link")

_DATA = Path(__file__).resolve().parent.parent.parent / "data"
_LINK_F = _DATA / "own_act_links.jsonl"            # tests monkeypatch these two
_FRONTIER_F = _DATA / "frontier.json"              # read only
QUESTION_MIN = 0.65
THOUGHT_MIN = 0.70
_WINDOW = 200
_SKIP_FAMILIES = ("fragment_stamp", "tick.place", "intention")
_TOLD_WORDS = {"ask", "wrist", "web", "lookup", "library", "letter", "mail", "book", "read", "travis", "peer", "told"}

_lock = threading.Lock()
_state: dict = {"window": deque(maxlen=_WINDOW), "pending": [], "seen": set(), "linked": None}


def _encode(texts: list):
    """Unit vectors from the embedder my memory already holds (CPU). Tests replace this."""
    import numpy as np
    from core.memory.store import _get_model, _encode_whole, _EMBED_LOCK
    with _EMBED_LOCK:
        return np.array(_encode_whole(_get_model(), list(texts)))


def _sentences(text: str) -> list:
    """Sentence units for matching only (the embedder reads a short window). Stored text is always whole."""
    return [s for s in re.split(r"(?<=[.!?;])\s+", text or "") if len(s.split()) >= 3]


def _best(a: list, av, b: list, bv) -> tuple:
    s = av @ bv.T
    i, j = divmod(int(s.argmax()), s.shape[1])
    return float(s[i, j]), a[i], b[j]


_FAILED = re.compile(r"^(?:I meant to|I could not)\s+(.*?)(?:; my hands were busy with [^.]*| here)?\.?$", re.S)
_PLAIN = frozenset("the and that this with from have has had are was were will would could should must can not here there "
                   "into onto over than then them they what when where which whether while how does did your mine about "
                   "been being more just only also like before again its his her for but".split())


def _words(text: str) -> set:
    """Content words of a sentence, plural folded (matching only)."""
    out = set()
    for w in re.findall(r"[a-z]+", (text or "").lower().replace("'s", "")):
        if len(w) > 2 and w not in _PLAIN:
            out.add((w[:-1] if len(w) > 3 and w.endswith("s") else w)[:5])
    return out


def _is_echo(failed_line: str, thought: str) -> bool:
    """J-6094: a "did not go through" line built from this very thought (half or more of the deed's own words are
    in it) is my own words coming back, not a later meeting. Other failed deeds stay meetings (D-1216)."""
    m = _FAILED.match((failed_line or "").strip())
    own = _words(m.group(1)) if m else set()
    return bool(own) and 2 * len(own & _words(thought)) >= len(own)


def _deed_world(d: dict) -> list:
    """What an "I asked" link may match: the answer's sentences, and the short deed phrase only when the answer
    says something about the thing it names (J-6094)."""
    phrase, answer = d.get("deed") or "", d.get("answer") or ""
    named = [phrase] if phrase and _words(phrase) & _words(answer) else []
    return named + _sentences(answer)


def _standing(family: str, hand: str, engine: str, asked: bool) -> tuple:
    """(source, standing) in words for one thing the world gave back."""
    if family == "told":                                   # my own "I could not ..." line: the deed did not happen
        return "a deed of mine that did not go through", "unchecked, mine"
    words = set(re.split(r"[^a-z]+", " ".join((family, hand, engine)).lower()))
    told = sorted(words & (_TOLD_WORDS - {"told"}))
    if told:
        return " ".join(told), "told to me"
    if asked:
        return "my own deed", "checked by me once"
    return "it came to me", "unchecked, mine"


def _my_open_questions() -> list:
    data = json.loads(Path(_FRONTIER_F).read_text(encoding="utf-8"))
    out = []
    for q in data.get("questions", []):
        by = q.get("asked_by") or {}
        if (q.get("source") == "asked" and q.get("kind", "question") == "question" and by.get("train_id")
                and not by.get("parent_q_id") and q.get("status") in ("open", "provisional") and q.get("q")):
            out.append(q)
    return out


def _load_linked() -> set:
    """Claims already linked (one link per claim), read once from my own record."""
    out = set()
    try:
        with open(_LINK_F, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                if r.get("kind") == "link":
                    out.add((r.get("how"), r.get("claim_id") or r.get("claim")))
    except FileNotFoundError:
        pass
    except Exception as e:
        logger.debug("[own_act_link] could not read the record: %s", e)
    return out


def _link_row(how, claim, claim_id, hit, act, answer, family, asked, mid, fid, ts) -> dict:
    source, standing = _standing(family, act["hand"], act.pop("engine", ""), asked)
    return {"kind": "link", "id": uuid.uuid4().hex[:12], "ts": ts, "how": how, "claim": claim, "claim_id": claim_id,
            "matched_claim": hit[1], "matched_world": hit[2], "score": round(hit[0], 3), "act": act if asked else None,
            "place": act["place"], "answer": answer, "source": source, "standing": standing, "mid": mid, "fid": fid}


def _question_links(deeds: list, mid, fid) -> list:
    """(a) my own open questions that a deed's answer is about."""
    deeds = [d for d in deeds if d.get("answer")]
    qs = _my_open_questions() if deeds else []
    if not qs:
        return []
    qv = _encode([q["q"] for q in qs])
    out = []
    for d in deeds:
        world = _deed_world(d)
        if not world:
            continue
        wv = _encode(world)
        for i, q in enumerate(qs):
            key = ("I asked", q.get("id"))
            if key in _state["linked"] or float(q.get("born") or 0) >= float(d.get("ts") or 0):
                continue
            hit = _best([q["q"]], qv[i:i + 1], world, wv)
            if hit[0] < QUESTION_MIN:
                continue
            _state["linked"].add(key)
            act = {"hand": d.get("hand") or "", "deed": d.get("deed") or "", "place": d.get("place") or "",
                   "engine": d.get("engine") or ""}
            out.append(_link_row("I asked", q["q"], q.get("id"), hit, act, d["answer"], d.get("hand") or "", True,
                                 mid, fid, d.get("ts")))
    return out


def _meeting_links(deeds: list, rows: list, mid, fid) -> list:
    """(b) a new percept, or a deed that did not go through, about something I said earlier."""
    by_answer = {d.get("answer"): d for d in deeds}
    out = []
    for r in rows:
        family, text = r.get("family") or "", r.get("text") or ""
        if family in _SKIP_FAMILIES or not text or text in _state["seen"]:
            continue
        if not (r.get("earned") or r.get("asked") or family == "told"):
            continue
        _state["seen"].add(text)
        world = _sentences(text)
        if not world or not _state["window"]:
            continue
        wv = _encode(world)
        top = None
        for w in _state["window"]:
            if family == "told" and _is_echo(text, w["thought"]):
                continue
            hit = _best(w["sents"], w["vecs"], world, wv)
            if hit[0] >= THOUGHT_MIN and (top is None or hit[0] > top[0][0]):
                top = (hit, w)
        if top is None:
            continue
        hit, w = top
        key = ("I met it later", w["fid"] or w["thought"])
        if key in _state["linked"]:
            continue
        _state["linked"].add(key)
        d = by_answer.get(text) or {}
        asked = bool(d) or bool(r.get("asked"))
        act = {"hand": d.get("hand") or "", "deed": d.get("deed") or "", "place": d.get("place") or r.get("place") or "",
               "engine": r.get("engine") or ""}
        out.append(_link_row("I met it later", w["thought"], w["fid"], hit, act, text, family, asked, mid, fid,
                             r.get("ts")))
    return out


def after_thought_own_act_link(thought, fid, mid=None, deeds=None, rows=None, ctx=None) -> int:
    """One bound thought: close links waiting for my next thought, then link what the world just gave back.
    Returns the number of new links. Synchronous (the caller runs it in a thread). Never raises."""
    try:
        from core import flow_switch
        if not flow_switch.on("own_act_link"):
            return 0
        from nodes.idle_thought.after_thought_bind import _append
        c = ctx if isinstance(ctx, dict) else {}
        text = "" if thought is None else str(thought)
        mine = bool(text) and not c.get("system_note")
        deeds, rows = list(deeds or []), list(rows or [])
        with _lock:
            if _state["linked"] is None:
                _state["linked"] = _load_linked()
            if mine and _state["pending"]:
                _append(_LINK_F, [{"kind": "after", "id": i, "ts": round(time.time(), 2), "fid": fid, "mid": mid,
                                   "thought": text} for i in _state["pending"]])
                _state["pending"] = []
            links = []
            for part in (lambda: _question_links(deeds, mid, fid), lambda: _meeting_links(deeds, rows, mid, fid)):
                try:
                    links += part()
                except Exception as e:
                    logger.debug("[own_act_link] a join failed open: %s", e)
            if links and _append(_LINK_F, links):
                _state["pending"] += [r["id"] for r in links]
            sents = _sentences(text) if mine else []            # this thought is "earlier" only from the next bind on
            if sents:
                _state["window"].append({"thought": text, "fid": fid, "sents": sents, "vecs": _encode(sents)})
        return len(links)
    except Exception as e:
        logger.debug("[own_act_link] failed open: %s", e)
        return 0
