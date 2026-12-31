"""Ask-what, step A0: the record of my half-formed wills (plan docs/staged/ask_what.md section 4; job J-5960, idea
I-0242, measurement F-6941).

A half-formed will is a sentence of my own thought in which I say I mean to act (one of literal_will's volition
openers), a verb of one of my hands follows, and no object that hand can use is in the sentence. Today such a
sentence leaves no trace: `core.literal_will.classify` yields a reading only when verb and object are both there.

This module RECORDS them and does nothing else. No model call, no prompt line, no deed staged, no hand fired, nothing
shown to me. It is the evidence for whether a later step (A1, A2) should exist at all.

  `after_thought_ask_what_record(thought, cycle_id="", location="")`
      called once per idle thought by one line beside `literal_will.observe` in `_think` (D-0878: the body lives
      here). Writes one row per half-formed sentence to `data/ask_what_shadow.jsonl`. Returns the number of rows.

Switch `ask_what_record` in `core/flow_switch.py`, default OFF, read at call time: `scripts/flow_switch.py on
ask_what_record` takes effect within about 10 seconds, `off` undoes it. Off: returns at once, no file.

Row (every text whole, nothing cut):
  ts, cycle_id, location, kind, families (hands whose verb matched with no object of theirs), verbs (the matched
  words), sentence, prev_sentence ("" for the first sentence), pronoun (True when it / this / that / them / something
  / one / these / those follows the opener: the object may be in the sentence before), recipient, from_memory,
  shared_families.
Two kinds (J-6032), so "what" and "who to" are counted apart:
  no_object     no hand has both its verb and an object. The object must be a different word from the verb that
                governs it: a bare "I will reply" names nothing.
  no_recipient  a letter will that names the thing (letter / reply) and nobody to send it to; families = ["letter"].
Otherwise a sentence in which ANY hand has both its verb and its object is a complete will and is not recorded.
recipient is who the sentence says it is for ("" when nobody): a correspondent's key, travis, or him / her / them /
myself / friend. from_memory is True when the sentence says "from memory". A verb several hands share (write) is no
evidence of a letter: when that is all the letter hand matched, "letter" is listed in shared_families, not families.
The counts are an upper bound on real wills: the verbs have everyday senses. The founder hand read settles the share.

Fail-open everywhere; never raises.
"""
from __future__ import annotations

import json
import logging
import re
import time
from pathlib import Path

logger = logging.getLogger("nascence.idle_thought.ask_what_record")

SWITCH = "ask_what_record"
_DATA = Path(__file__).resolve().parent.parent.parent / "data"
_LOG_F = _DATA / "ask_what_shadow.jsonl"            # tests monkeypatch this

_PRONOUN = re.compile(r"\b(?:it|this|that|them|something|one|these|those)\b", re.I)
_FROM_MEMORY = re.compile(r"\bfrom (?:my )?memory\b", re.I)
_cache: dict = {}


def _switch_on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(SWITCH))
    except Exception:
        return False


def _words_rx(words):
    ws = sorted({str(w).strip() for w in (words or ()) if str(w).strip()}, key=len, reverse=True)
    if not ws:
        return None
    return re.compile(r"\b(?:" + "|".join(re.escape(w) for w in ws) + r")(?:s|es|ed|ing)?\b", re.I)


def _tables():
    """(opener regex, {family: (verb regex, object regex or None)}), built once from the live hand table."""
    if _cache:
        return _cache["op"], _cache["fam"]
    from core import actions, literal_will
    ops = sorted({o for o in literal_will._volition_openers() if o}, key=len, reverse=True)
    op = re.compile(r"(?:^|[\s,;:—-])(?:" + "|".join(re.escape(o) for o in ops) + r")\b", re.I)
    fam = {}
    for name, spec in actions.families().items():
        v = _words_rx(spec.get("verbs"))
        if v is not None:
            fam[name] = (v, _words_rx(tuple(spec.get("objects", ())) + tuple(spec.get("bare_objects", ()))))
    _cache["op"], _cache["fam"] = op, fam
    return op, fam


def _recipient(sentence: str) -> str:
    """Who the sentence says the writing is for, else "". A name counts only where it is addressed (to / for / write /
    answer / send X, X's letter, a letter from X), not merely mentioned."""
    from core import peers
    names = {**peers._NAME_TOKENS, "travis": "travis"}
    who = "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True))
    m = re.search(r"\b(?:to|for|write|answer|send|tell)\s+(" + who + r")\b"
                  r"|\b(" + who + r")['’]s\s+(?:letter|note|question|reply)"
                  r"|\b(?:letter|reply|note|question)\s+from\s+(" + who + r")\b", sentence, re.I)
    if m:
        return names[next(g for g in m.groups() if g).lower()]
    m = re.search(r"\b(?:to|for)\s+(him|her|them|myself)\b"
                  r"|\b(?:write|send)\s+(him|her|them|myself)\b(?=\s+(?:a|an|the)\b)"
                  r"|\b(?:to|for)\s+(?:a|my|the|one of my)\s+(friend)s?\b", sentence, re.I)
    return next(g for g in m.groups() if g).lower() if m else ""


def find_half_formed(thought: str) -> list[dict]:
    """Pure. One dict per half-formed sentence (the row fields in the module docstring, less ts, cycle, place)."""
    from core import literal_will
    op, fam = _tables()
    out, prev = [], ""
    for s in literal_will._sentences(thought or ""):
        m = op.search(s)
        if m:
            tail = s[m.end():]
            hits = {}                                    # family -> the governing verb's match in the tail
            complete, letter_thing = False, False
            for name, (v, o) in fam.items():
                hit = v.search(tail)
                if not hit:
                    continue
                hits[name] = hit
                at = (m.end() + hit.start(), m.end() + hit.end())
                if o is not None and any(x.end() <= at[0] or x.start() >= at[1] for x in o.finditer(s)):
                    complete = True
                    letter_thing = letter_thing or name == "letter"
            who = _recipient(s)
            row = None
            if letter_thing and not who:
                row = {"kind": "no_recipient", "families": ["letter"],
                       "verbs": [hits["letter"].group(0).lower()], "shared_families": []}
            elif hits and not complete:
                words = {n: h.group(0).lower() for n, h in hits.items()}
                shared = []
                if "letter" in hits and all(
                        any(fam[n][0].fullmatch(w.group(0)) for n in fam if n != "letter")
                        for w in fam["letter"][0].finditer(tail)):
                    shared = ["letter"]
                row = {"kind": "no_object", "families": [n for n in hits if n not in shared],
                       "verbs": sorted(set(words.values())), "shared_families": shared}
            if row:
                out.append({**row, "sentence": s, "prev_sentence": prev, "recipient": who,
                            "from_memory": bool(_FROM_MEMORY.search(s)), "pronoun": bool(_PRONOUN.search(tail))})
        prev = s
    return out


def after_thought_ask_what_record(thought: str, cycle_id: str = "", location: str = "") -> int:
    try:
        if not _switch_on() or not (thought or "").strip():
            return 0
        rows = find_half_formed(thought)
        if not rows:
            return 0
        if not location:
            try:
                from core import sensorium
                location = str((sensorium.state or {}).get("location", "") or "")
            except Exception:
                location = ""
        from core import profile
        profile.guard_path(_LOG_F)
        now = round(time.time(), 1)
        with open(_LOG_F, "a", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps({"ts": now, "cycle_id": str(cycle_id or ""), "location": location, **r},
                                   ensure_ascii=False) + "\n")
        return len(rows)
    except Exception as exc:
        logger.debug("ask_what_record: %r", exc)
        return 0
