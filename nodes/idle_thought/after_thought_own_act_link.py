"""The own-act link record (plan docs/staged/own_act_grounding.md section 8b; D-1216 a b, D-1218 b; job J-5424).

Called once per bound idle thought from `after_thought_bind`, after the deed record step, in a background thread.
Switch `own_act_link` (on in data/flow_switches.json since 2026-12-10). It is a join and a record: no language model, no prompt reads the file, nothing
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

Match rule changes (J-6540, F-7775, docs/reviews/own_act_link_match_rule_2026-12-25.md): of 324 meeting links 188 had
no deed of mine behind them and 183 matched a line I had already perceived. A meeting link now needs all five:
  1. a deed: the percept came back from a deed of mine (_has_deed);
  2. it is not my own failed-deed line (_is_failed_deed). This narrows D-1216 b for links only: the percept ledger and
     the deed record still keep those lines;
  3. it is not my own words coming back (_is_own_words, _world_part);
  4. the world sentence is new: no near-same sentence was perceived in the six hours before the claim thought
     (_seen_before over a sentence memory fed from every row, scene rows included);
  5. the claim sentence and the world sentence share two or more content words (_shares_two).
When the best pair is refused the next-best is tried, so a refused best thought can leave a good second one.
"I asked" links drop refusals, library piles and general-scene answers, and quoted titles and read-back notes are taken
out of the answer before matching. They stay record-only: 7 of 86 were real and no word rule passes, so the claim
return (J-5425) must not read them. Stored text is whole in every row; the cuts are for matching only.
Off switch: `own_act_link_old_rule` (data/flow_switches.json or env NASCENCE_FLOW_OWN_ACT_LINK_OLD_RULE=1) puts the
J-6094 rule back. Rows made under the new rule carry "rule": "J-6540".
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
_PERCEPT_F = _DATA / "percepts_by_moment.jsonl"    # read only, once, to fill the sentence memory after a restart
QUESTION_MIN = 0.65
THOUGHT_MIN = 0.70
_WINDOW = 200
_SKIP_FAMILIES = ("fragment_stamp", "tick.place", "intention")
_OWN_FAMILIES = ("trail", "hearing", "wake")       # rule 3: my own words or a recalled moment, not the world now
_MEM_SKIP = ("world_steer", "fragment_stamp")      # not perceived sentences
NEW_HOURS = 6.0                                    # rule 4 lookback before the claim thought
NEW_OVERLAP = 0.6                                  # rule 4: content-word overlap (shared / all) that counts as the same line
SHARED_MIN = 2                                     # rule 5
RULE = "J-6540"
_TOLD_WORDS = {"ask", "wrist", "web", "lookup", "library", "letter", "mail", "book", "read", "travis", "peer", "told"}

_lock = threading.Lock()
_state: dict = {"window": deque(maxlen=_WINDOW), "pending": [], "seen": set(), "linked": None,
                "mem": {}, "mem_warm": False, "refused": {}}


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


# ── J-6540: the meeting rules and the asked-link drops. Each is a pure function: text and times in, bool out. ──
_READBACK = "You have looked at this before"
_QUOTED = re.compile(r'["\u201c]([^"\u201c\u201d]*)["\u201d]')
_FIRST = re.compile(r"\b(?:I|I'm|I've|I'll|I'd|my|me|mine|myself)\b")
_TITLE = re.compile(r"(?<![A-Za-z])'[A-Z](?:[^']|'(?=[a-z]))*'(?![A-Za-z])(?: by [^;.]*)?")
_REFUSAL = re.compile(r"could not find a shelf|^Nothing shows itself|^You cannot see\b.*\bfrom\b|^There is nothing here\b"
                      r"|^There is no \w+ here\b|if you wish to look in it, you can go|nothing you can put a shape to", re.S)
_SCENE = re.compile(r"^(?:You look around|Your eye goes round|You take the yard in|You look the garden over)\b")


def _has_deed(asked: bool, in_deeds: bool) -> bool:
    """Rule 1: the percept came back from a deed of mine (the row is asked-for, or its text is a deed's answer).
    A scene, a sound, a tick, the wrist or an overheard line that simply arrived is not a meeting."""
    return bool(asked) or bool(in_deeds)


def _is_failed_deed(family: str, text: str) -> bool:
    """Rule 2: my own "I meant to / I could not" line says what I intended, not what the world did."""
    return family == "told" or bool(re.match(r"\s*(?:I meant to|I could not)\b", text or ""))


def _world_part(text: str) -> str:
    """The part of a percept that is the world speaking, for matching only: the read-back of my own notes in a look
    ("You have looked at this before" onward) and any quoted first-person line are taken out."""
    t = (text or "").split(_READBACK)[0]
    return _QUOTED.sub(lambda m: "" if _FIRST.search(m.group(1)) else m.group(0), t)


def _is_own_words(family: str, sentence: str) -> bool:
    """Rule 3: the sentence is my own text coming back: a trail, hearing or wake line, the read-back part of a look,
    or a quoted first-person line."""
    s = (sentence or "").strip()
    if family in _OWN_FAMILIES or _READBACK in s or "what you have noted so far" in s:
        return True
    if any(_FIRST.search(q) for q in _QUOTED.findall(s)):
        return True
    return s[:1] in "\"\u201c" and bool(_FIRST.search(s)) or (s.startswith("I ") and s[-1:] in "\"\u201d")


def _seen_before(words, claim_ts, memory: dict, hours: float = NEW_HOURS, overlap: float = NEW_OVERLAP) -> bool:
    """Rule 4: True when a near-same sentence (shared content words / all content words >= overlap) was perceived in
    the `hours` before the claim thought. `memory` maps a sentence's content-word set to the times it was perceived."""
    w = frozenset(words or ())
    if not w or claim_ts is None:
        return False
    lo, hi = float(claim_ts) - hours * 3600.0, float(claim_ts)
    for v, times in memory.items():
        inter = len(w & v)
        if inter and inter / len(w | v) >= overlap and any(lo <= t < hi for t in times):
            return True
    return False


def _shares_two(claim_sentence: str, world_sentence: str, n: int = SHARED_MIN) -> bool:
    """Rule 5: the claim sentence and the world sentence share n or more content words."""
    return len(_words(claim_sentence) & _words(world_sentence)) >= n


def _is_refusal(answer: str) -> bool:
    """An answer that says the deed found nothing or could not be done from here."""
    return bool(_REFUSAL.search((answer or "").strip()))


def _is_library_pile(answer: str) -> bool:
    """The librarian's pile of titles: books that share a word with my question, not an answer to it."""
    a = answer or ""
    return "comes back with a short pile" in a or len(re.findall(r"' by [A-Z]", a)) >= 3


def _is_general_scene(answer: str) -> bool:
    """The whole scene given back in place of the thing I looked for."""
    return bool(_SCENE.match((answer or "").strip()))


def _answer_for_match(answer: str) -> str:
    """An answer with quoted titles (and their authors) and my read-back notes taken out, for matching only."""
    return _TITLE.sub(" ", (answer or "").split(_READBACK)[0])


def _row_refusal(family: str, text: str, asked: bool, in_deeds: bool) -> str:
    """Why a percept row may not be the world side of a meeting link ("" = it may). Rules 1, 2, 3."""
    if _is_failed_deed(family, text):
        return "2 failed-deed line"
    if not _has_deed(asked, in_deeds):
        return "1 no deed"
    if family in _OWN_FAMILIES:
        return "3 own words"
    return ""


def _pair_refusal(family: str, claim_sentence: str, world_sentence: str, claim_ts, memory: dict) -> str:
    """Why one matched sentence pair is not a meeting ("" = it is). Rules 3, 5, 4."""
    if _is_own_words(family, world_sentence):
        return "3 own words"
    if not _shares_two(claim_sentence, world_sentence):
        return "5 under two shared words"
    if claim_ts is None or _seen_before(_words(world_sentence), claim_ts, memory):
        return "4 world line not new"
    return ""


def _remember(rows: list, memory: dict, gap: float = 600.0) -> None:
    """Feed the sentence memory from every perceived row (scene rows too). Times closer than `gap` are one entry."""
    for r in rows:
        text, ts = r.get("text") or "", r.get("ts")
        if not text or ts is None or (r.get("family") or "") in _MEM_SKIP:
            continue
        for s in _sentences(text) or [text]:
            w = frozenset(_words(s))
            if w:
                times = memory.setdefault(w, [])
                if not times or float(ts) - times[-1] >= gap or float(ts) < times[0]:
                    times.append(float(ts))
                    times.sort()


def _prune(memory: dict, horizon: float, keep: int = 4000) -> None:
    """Forget sentences last perceived before `horizon` once the memory is large."""
    if len(memory) > keep:
        for k in [k for k, t in memory.items() if t[-1] < horizon]:
            del memory[k]


def _warm_memory(memory: dict, now: float, tail_bytes: int = 6_000_000) -> None:
    """After a restart: what I perceived in the last hours, read once from the end of my percept ledger."""
    try:
        with open(_PERCEPT_F, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - tail_bytes))
            lines = f.read().decode("utf-8", "replace").splitlines()[1:]
        rows = []
        for line in lines:
            try:
                r = json.loads(line)
                if float(r.get("ts") or 0) >= now - NEW_HOURS * 3600.0:
                    rows.append(r)
            except Exception:
                continue
        _remember(sorted(rows, key=lambda r: float(r["ts"])), memory)
    except FileNotFoundError:
        pass
    except Exception as e:
        logger.debug("[own_act_link] sentence memory not warmed: %s", e)


def _count(why: str) -> None:
    _state["refused"][why] = _state["refused"].get(why, 0) + 1


def _candidates(world: list, wv, window, floor: float) -> list:
    """Every (score, window entry, claim sentence, world sentence) at or over the floor, best first."""
    import numpy as np
    out = []
    for w in window:
        s = w["vecs"] @ wv.T
        for i, j in zip(*np.nonzero(s >= floor)):
            out.append((float(s[i, j]), w, w["sents"][int(i)], world[int(j)]))
    out.sort(key=lambda c: -c[0])
    return out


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


def _question_links(deeds: list, mid, fid, strict: bool = True) -> list:
    """(a) my own open questions that a deed's answer is about. Record-only: the claim return does not read these."""
    deeds = [d for d in deeds if d.get("answer")]
    if strict:
        kept = []
        for d in deeds:
            a = d["answer"]
            why = ("asked: refusal" if _is_refusal(a) else "asked: library pile" if _is_library_pile(a)
                   else "asked: general scene" if _is_general_scene(a) else "")
            if why:
                _count(why)
            else:
                kept.append(d)
        deeds = kept
    qs = _my_open_questions() if deeds else []
    if not qs:
        return []
    qv = _encode([q["q"] for q in qs])
    out = []
    for d in deeds:
        world = _deed_world(dict(d, answer=_answer_for_match(d["answer"])) if strict else d)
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
            if strict:
                out[-1]["rule"] = RULE
    return out


def _meeting_links(deeds: list, rows: list, mid, fid, strict: bool = True) -> list:
    """(b) what a deed of mine gave back that is about something I said earlier (the five rules, J-6540).
    strict False is the J-6094 rule: any new percept or failed deed, best thought only."""
    by_answer = {d.get("answer"): d for d in deeds}
    out = []
    for r in rows:
        family, text = r.get("family") or "", r.get("text") or ""
        if family in _SKIP_FAMILIES or not text or text in _state["seen"]:
            continue
        if strict:
            why = _row_refusal(family, text, bool(r.get("asked")), text in by_answer)
            if why:
                _count(why)
                continue
        elif not (r.get("earned") or r.get("asked") or family == "told"):
            continue
        _state["seen"].add(text)
        world = _sentences(_world_part(text) if strict else text)
        if not world or not _state["window"]:
            continue
        wv = _encode(world)
        made = None
        for rank, (score, w, cs, ws) in enumerate(_candidates(world, wv, _state["window"], THOUGHT_MIN)):
            if family == "told" and _is_echo(text, w["thought"]):
                continue
            key = ("I met it later", w["fid"] or w["thought"])
            if not strict:
                made = None if key in _state["linked"] else (key, w, (score, cs, ws), rank)
                break
            why = "claim already linked" if key in _state["linked"] else _pair_refusal(
                family, cs, ws, w.get("ts"), _state["mem"])
            if why:
                _count(why)
                continue
            made = (key, w, (score, cs, ws), rank)
            break
        if made is None:
            continue
        key, w, hit, rank = made
        _state["linked"].add(key)
        d = by_answer.get(text) or {}
        asked = bool(d) or bool(r.get("asked"))
        act = {"hand": d.get("hand") or "", "deed": d.get("deed") or "", "place": d.get("place") or r.get("place") or "",
               "engine": r.get("engine") or ""}
        row = _link_row("I met it later", w["thought"], w["fid"], hit, act, text, family, asked, mid, fid, r.get("ts"))
        if strict:
            row.update(rule=RULE, rank=rank, claim_ts=w.get("ts"))
        out.append(row)
    return out


def _join(text: str, fid, mid, deeds: list, rows: list, now: float, mine: bool, strict: bool) -> list:
    """The two joins and the window update for one bound thought. Writes nothing. The caller holds _lock."""
    if _state["linked"] is None:
        _state["linked"] = _load_linked()
    if strict:
        if not _state["mem_warm"]:
            _state["mem_warm"] = True
            _warm_memory(_state["mem"], now)
        _remember(rows, _state["mem"])
        oldest = min([w.get("ts") or now for w in _state["window"]] + [now])
        _prune(_state["mem"], oldest - NEW_HOURS * 3600.0)
    links = []
    for part in (lambda: _question_links(deeds, mid, fid, strict), lambda: _meeting_links(deeds, rows, mid, fid, strict)):
        try:
            links += part()
        except Exception as e:
            logger.debug("[own_act_link] a join failed open: %s", e)
    sents = _sentences(text) if mine else []                # this thought is "earlier" only from the next bind on
    if sents:
        _state["window"].append({"thought": text, "fid": fid, "sents": sents, "vecs": _encode(sents), "ts": now})
    return links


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
        strict = not flow_switch.on("own_act_link_old_rule")     # off switch for the J-6540 rules
        with _lock:
            if mine and _state["pending"]:
                _append(_LINK_F, [{"kind": "after", "id": i, "ts": round(time.time(), 2), "fid": fid, "mid": mid,
                                   "thought": text} for i in _state["pending"]])
                _state["pending"] = []
            links = _join(text, fid, mid, deeds, rows, time.time(), mine, strict)
            if links and _append(_LINK_F, links):
                _state["pending"] += [r["id"] for r in links]
        return len(links)
    except Exception as e:
        logger.debug("[own_act_link] failed open: %s", e)
        return 0
