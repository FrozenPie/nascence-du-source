"""Is this sentence something I mean to do? Two of three readers decide (founder 12-19: build it live, it is a bug fix).

  G  the word grammar (core/literal_will)
  R  the dependency reader (core/sentence_reader_worker, no language model): a clause read as will/means, not negated
  T  my own model, asked ONLY where G and R disagree: what kind of sentence is it, and which act

An act of my own stated as happening now (core/present_act, D-1628) passes where G reads it and T says "will" or
"narration"; it is done at once or not at all.

Measured with the rule fixed beforehand on 1200 unread random sentences (F-7596; labels by Claude, not the founder):
51 of 86 wills with 15 false deeds; the grammar alone 23 with 37. Lab: docs/lab/deed_reading/T2_unread_run.py.

A deed the vote ADDS must name the thing its hand acts on (D-1629, names_thing; lab docs/lab/deed_reading/J-6419).
A present act (D-1628) is read by the grammar and is not asked again.

It runs inside sentence_reader_live.combine, so only while the sentence reader is on and answering. Switch: flow switch
`deed_vote`; off = the reader and word lists as before. Model down or slow: that sentence is judged as before.
It changes which hands fire. It never changes, blocks or shows anything of the thought.
Log: data/logs/deed_vote.jsonl (sentences whole).
"""
from __future__ import annotations

import json
import logging
import re
import time
import urllib.request
from pathlib import Path

logger = logging.getLogger("nascence.deed_vote")

SWITCH = "deed_vote"
MODEL = "qwen3.5:9b"
_PLACES = ("study", "garden", "wood", "shore")   # the grammar as measured: a will at any place counts as its vote
_CALL_S = 8.0          # one model call
_BUDGET_S = 12.0       # all model calls for one thought
_BACKOFF_S = 120.0
_LOG = Path(__file__).resolve().parent.parent / "data" / "logs" / "deed_vote.jsonl"
_failed_at = 0.0
# "I must decide whether ..." / "I must choose: a or b": the choice is still open, so no hand makes it for me (J-6343:
# 5 of 15 wrong fired acts). Only as the sentence's own frame: "... before deciding whether to keep it" stays a will.
_OPEN_CHOICE = re.compile(r"^\W*(?:(?:now|so|but|and)\W+)?I\s+(?:(?:must|need to|have to|should)\s+)?(?:now\s+)?"
                          r"(?:decide|choose)(?:\s+(?:whether|if)\b|\s*:[^;]*\bor\b)[^;]*$", re.I)
_answers: dict = {}    # (sentence, thought) -> (yes, verb, object)

KINDS = ["will", "negated", "refused", "wish", "hypothetical", "quoted", "other", "metaphor", "memory", "narration"]
GATE_SYS = ("I read one of my own thoughts and say what kind it is. \"will\" means I mean to do a bodily act myself, "
            "now or soon. Otherwise I pick what it is: negated (I will not), refused (I refuse to), wish, hypothetical (if, "
            "suppose, I wonder), quoted (words from a book, note or letter), other (someone or something else does it), "
            "metaphor (no bodily act is meant), memory (already past), narration (I am only describing).\n"
            "I answer ONLY with JSON: {\"kind\": \"<one of the ten>\"}")
TRANSLATE_SYS = ("I read one of my own thoughts and name the act I mean to do now in the sentence I am reading. "
                 "If I do not mean to do one, the answer is NONE. The verbs I can answer with are: {verbs}.\n"
                 "I answer ONLY with JSON: {{\"verb\": \"NONE\" or one of those verbs, \"object\": \"\" or the object in my own words}}")


def enabled() -> bool:
    try:
        from core import flow_switch
        return flow_switch.on(SWITCH)
    except Exception:
        return False


def _chat(system: str, user: str, schema: dict, temp: float, seed: int, timeout: float) -> dict:
    body = {"model": MODEL, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": temp, "seed": seed, "max_tokens": 200, "chat_template_kwargs": {"enable_thinking": False},
            "response_format": {"type": "json_schema", "json_schema": {"name": "a", "strict": True, "schema": schema}}}
    from core import prompt_call_provenance as _pcp       # J-6157: a raw sender leaves its own provenance row
    _pcp.observe_payload(body, "http://127.0.0.1:11433")
    req = urllib.request.Request("http://127.0.0.1:11433/v1/chat/completions", json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(json.load(resp)["choices"][0]["message"].get("content") or "{}")


def _obj(**props) -> dict:
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}


def ask(sentence: str, thought: str, intention: str, timeout: float):
    """(yes, verb, object) from my model, or None when it could not be asked."""
    global _failed_at
    key = (sentence, thought)
    if key in _answers:
        return _answers[key]
    if time.time() - _failed_at < _BACKOFF_S or timeout <= 0.5:
        return None
    try:
        from core import literal_will as lw
        verbs = sorted({v for f in lw._FAMILIES.values() for v in f["verbs"]})
        user = "My thought, whole:\n" + thought
        if intention:
            user += "\n\nThe intention I stated with it:\n" + intention
        user += "\n\nThe sentence I am reading:\n" + sentence
        end = time.time() + timeout
        kind = _chat(GATE_SYS, user, _obj(kind={"type": "string", "enum": KINDS}), 0.0, 0,
                     min(_CALL_S, timeout)).get("kind")
        out = (False, "", "")
        if kind == "will":
            d = _chat(TRANSLATE_SYS.format(verbs=", ".join(verbs)), user,
                      _obj(verb={"type": "string", "enum": ["NONE"] + verbs}, object={"type": "string", "maxLength": 200}),
                      0.7, 1, min(_CALL_S, max(0.5, end - time.time())))
            verb = d.get("verb") or "NONE"
            if verb != "NONE":
                out = (True, verb, d.get("object") or "")
        if len(_answers) > 200:
            _answers.clear()
        _answers[key] = out
        return out
    except Exception as exc:
        _failed_at = time.time()
        logger.warning("[deed-vote] model not asked (%s: %s); judged as before", type(exc).__name__, exc)
        return None


def _family(verb: str, sentence: str, rec: dict, readings: list) -> str:
    """The hand for a voted deed: the grammar's own, else the reader's, among the families that know the verb."""
    from core import literal_will as lw
    if readings:
        return readings[0]["family"]
    near = list(rec.get("act") or []) + [c.get("best") for c in rec.get("clauses") or [] if c.get("near")]
    if not verb:
        return next((f for f in near if f), "")
    knows = [f for f, s in lw._FAMILIES.items() if verb in s["verbs"]]
    best = [c.get("best") for c in rec.get("clauses") or []]
    for f in near + best:
        if f in knows:
            return f
    low = sentence.lower()
    named = [f for f in knows if any(o in low for o in lw._FAMILIES[f]["objects"])]
    if named:
        return named[0]
    return knows[0] if len(knows) == 1 else ""


def names_thing(family: str, sentence: str, obj: str) -> bool:
    """D-1629: a hand with its own things acts only where the sentence, or the object voted, names one of them.
    Looking and walking take any thing or none; my own writing needs no thing that is already there."""
    from core import literal_will as lw
    f = lw._FAMILIES.get(family) or {}
    things = tuple(f.get("objects") or ()) + tuple(f.get("bare_objects") or ())
    if not things or family in ("look", "move"):
        return True
    if family == "note" and re.search(r"(?<![\w-])(?:write|draft|jot|record|note down|pen)(?![\w-])", sentence.lower()):
        return True
    text = f"{sentence} \n {obj or ''}".lower()
    return any(re.search(r"(?<![\w-])" + re.escape(t.lower()) + r"(?:e?s)?(?![\w-])", text) for t in things)


def judge(sentence: str, rec: dict, thought: str, intention: str, classify, timeout: float) -> dict:
    """One sentence: {"yes": True|False|None, "g", "r", "asked", "family", "object", "readings"}. None = as before."""
    if _OPEN_CHOICE.match(sentence):
        return {"sentence": sentence, "g": False, "r": False, "asked": None, "yes": False, "open": True,
                "family": "", "object": "", "readings": []}
    readings, seen = [], set()
    for place in _PLACES:
        for x in classify(sentence, "", location=place):
            if x.get("verdict") == "DEED" and x.get("family") not in seen:
                seen.add(x.get("family"))
                readings.append(x)
    g = bool(readings)
    r = _r(rec)
    from core import present_act as pa
    now = pa.families(sentence, thought, intention, readings) if g and not r and pa.enabled() else []
    if now:                                  # D-1628: my own act, stated as happening now
        kind = _kind(sentence, thought) if timeout > 0.5 else None
        yes = None if kind is None else kind in ("will", "narration")
        obj = next((x.get("object") for x in readings if x.get("family") == now[0]), "") or ""
        return {"sentence": sentence, "g": g, "r": r, "asked": yes, "yes": yes, "family": now[0] if yes else "",
                "object": obj if yes else "", "readings": readings, "kind": kind, "present": now if yes else []}
    out = {"sentence": sentence, "g": g, "r": r, "asked": None, "yes": g and r, "family": "", "object": "",
           "readings": readings}
    verb = obj = ""
    if g != r:
        got = ask(sentence, thought, intention, timeout)
        if got is None:
            out["yes"] = None
            return out
        out["asked"], verb, obj = got
        out["yes"] = got[0]
    if out["yes"]:
        out["family"] = _family(verb, sentence, rec, readings)
        out["object"] = obj or (readings[0].get("object") if readings else "") or next(
            (c.get("thing") for c in rec.get("clauses") or [] if c.get("thing")), "") or ""
    return out


# ---------------------------------------------------------------- the other places (old word checks)
# The same vote where a place has its OWN words: they are the first reader. Switch `deed_vote_places`; one place is
# left out with `deed_vote_skip_<place>`. The model is asked only when the reader disagrees with the words.
PLACES_SWITCH = "deed_vote_places"
_NOT_DEED = ("negated", "refused", "hypothetical", "quoted", "other", "metaphor", "memory", "narration")
_verdict: dict = {}     # squashed sentence -> True/False as dispatch voted it, so every place agrees with dispatch
_kinds: dict = {}       # (sentence, thought) -> the gate's kind
_spent: dict = {"cycle": None, "start": 0.0, "used": 0.0, "logged": set()}


def places_on(place: str) -> bool:
    try:
        from core import flow_switch
        return enabled() and flow_switch.on(PLACES_SWITCH) and not flow_switch.on("deed_vote_skip_" + place)
    except Exception:
        return False


def _r(rec: dict) -> bool:
    return any(c.get("mod") in ("will", "means") and not c.get("neg") for c in rec.get("clauses") or [])


def _kind(sentence: str, thought: str):
    """The gate alone: these places already have their own act, so only the kind of sentence is asked. None = not asked."""
    global _failed_at
    from core import sentence_reader_live as srl
    key = (sentence, thought)
    if key in _kinds:
        return _kinds[key]
    cyc = srl.cycle()
    if cyc != _spent["cycle"] or time.time() - _spent["start"] > 60:
        _spent.update(cycle=cyc, start=time.time(), used=0.0, logged=set())
    left = _BUDGET_S - _spent["used"]
    if time.time() - _failed_at < _BACKOFF_S or left <= 0.5:
        return None
    t0 = time.time()
    try:
        user = "My thought, whole:\n" + thought + "\n\nThe sentence I am reading:\n" + sentence
        kind = _chat(GATE_SYS, user, _obj(kind={"type": "string", "enum": KINDS}), 0.0, 0, min(_CALL_S, left)).get("kind")
    except Exception as exc:
        _failed_at = time.time()
        logger.warning("[deed-vote] model not asked (%s: %s); judged as before", type(exc).__name__, exc)
        return None
    finally:
        _spent["used"] += time.time() - t0
    if len(_kinds) > 200:
        _kinds.clear()
    _kinds[key] = kind
    return kind


def place_says(sentence: str, rec: dict, thought: str, place: str):
    """My words here said yes to this sentence. True/False = the vote; None = could not vote, behave as before."""
    from core import sentence_reader_live as srl
    voted = _verdict.get(srl._squash(sentence))
    if voted is not None:
        return voted
    if _OPEN_CHOICE.match(sentence):
        return False
    if _r(rec):
        return True
    kind = _kind(sentence, thought)
    if kind is None:
        return None
    yes = kind not in _NOT_DEED
    if not yes and (place, sentence) not in _spent["logged"]:
        _spent["logged"].add((place, sentence))
        _write({"cycle": srl.cycle(), "place": place, "stopped": sentence, "kind": kind})
    return yes


def stops(sentence: str, thought: str, place: str) -> bool:
    """core.hands.wants asks this about a sentence its words matched: True = it is no willing of mine."""
    try:
        if not sentence.strip() or not places_on(place):
            return False
        from core import sentence_reader_live as srl
        recs = srl.records_for([sentence.strip()])
        if not recs or recs[0] is None:
            return False
        return place_says(sentence.strip(), recs[0], thought, place) is False
    except Exception as exc:
        logger.warning("[deed-vote] %s: %s: %s; judged as before", place, type(exc).__name__, exc)
        return False


def pa_text(sentence: str) -> str:
    from core import present_act as pa
    return pa.hand_text(sentence)


def apply(rd, thought: str, intention: str, candidates: list, here: str, classify):
    """(candidates, dead) in dispatch's shape. dead = {sentence: why} for the latches (hands.wants)."""
    from core import sentence_reader_live as srl
    end = time.time() + _BUDGET_S
    said = {s: judge(s, rec, thought, intention, classify, end - time.time()) for s, rec in zip(rd.sentences, rd.records)}
    recs = dict(zip(rd.sentences, rd.records))
    _verdict.clear()
    _verdict.update({srl._squash(s): j["yes"] for s, j in said.items() if j["yes"] is not None})

    def stopped(s, fam):
        """Why sentence s is no willing of this hand, or None."""
        if said[s].get("present") and fam not in said[s]["present"]:
            return "vote"
        if said[s]["yes"] is None:
            return srl.act_veto(s, recs[s], fam)
        return None if said[s]["yes"] else "vote"

    kept, vetoed, added, unnamed = [], [], [], []
    for fam, obj, c, text in candidates:
        if fam == "look" or text is not thought:                # looking goes through; the voice's own act has no vote
            kept.append((fam, obj, c, text))
            continue
        mine = rd.sentences_of(c.get("clause") or "")
        why = [w for s in mine if (w := stopped(s, fam))]
        if not mine or len(why) < len(mine):
            live = [s for s in mine if not stopped(s, fam)]
            if live and all(said[s].get("present") for s in live):     # done now or not at all: never staged
                clause = pa_text(live[0])
                kept.append((fam, obj, dict(c, clause=clause, reader=True, present=True), clause))
                continue
            kept.append((fam, obj, c, text))
            continue
        dead_now = {s for s in rd.sentences if stopped(s, fam)}
        rest = [" ".join(s for s in srl._split(t) if s not in dead_now) for t in (thought, intention)]
        again = next((x for x in classify(rest[0], rest[1], location=here)
                      if x.get("family") == fam and x.get("verdict") == "DEED"), None) if any(rest) else None
        vetoed.append({"family": fam, "clause": c.get("clause"), "why": sorted(set(why)), "kept_elsewhere": bool(again)})
        if again:
            kept.append((fam, again.get("object") or "", again, rest[0]))
    have = {f for f, _o, _c, _t in kept} | {v["family"] for v in vetoed}
    for s in rd.sentences:
        j = said[s]
        fams = [j["family"]] if j["yes"] else (list(recs[s].get("act") or []) if j["yes"] is None else [])
        fams = j.get("present") or fams
        for fam in fams:
            if fam and fam not in have:
                if not j.get("present") and not names_thing(fam, s, j["object"]):       # D-1629
                    unnamed.append({"family": fam, "sentence": s, "object": j["object"]})
                    continue
                have.add(fam)
                text = pa_text(s) if j.get("present") else s
                kept.append((fam, j["object"], {"family": fam, "clause": text, "verdict": "DEED", "reader": True, "vote": True}, text))   # "vote": J-6531, read only by core/result_row.py
                added.append({"family": fam, "sentence": s, "object": j["object"]})
    dead = {}
    for s in rd.sentences:
        j = said[s]
        if j["yes"]:
            continue
        why = "vote" if j.get("open") or (j["yes"] is False and j["asked"] is False) else srl.sentence_veto(s, recs[s])
        if why:
            dead[s] = why
    rd.vetoed, rd.added = vetoed, added
    for v in vetoed:
        if not v["kept_elsewhere"]:
            srl._decided(v["family"], "DROP-vote:" + v["why"][0], rd.cycle, "")
    _write({"cycle": rd.cycle, "sentences": [{k: j[k] for k in ("sentence", "g", "r", "asked", "yes", "family", "object",
                                                              "present", "kind") if k in j}
                                             for j in said.values()], "vetoed": vetoed, "added": added, "unnamed": unnamed})
    return kept, dead


def _write(row: dict):
    try:
        from core import profile
        profile.guard_path(_LOG)
        _LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(dict(ts=round(time.time(), 1), **row), ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.warning("[deed-vote] log failed: %s", exc)
