"""
Nascence -- promised-deed SHADOW detector (J-5192, D-1098 B, D-1125 A, plan conversational_action_bridge section 9).

Flags a reply to Travis that claims or promises a physical deed (take, plant, light, go there, strike ...). SHADOW ONLY:
pure regex, no model call, no dispatch, no reply change, nothing here is shown to Du (no-readout rule). One append per
reply that fires to data/promised_deed_shadow.jsonl. Whether the deed "never reached the world" is decided offline by
the read script (join cycle_id to conversational_action_log.jsonl `dispatched` and data/hands_trace.jsonl).
The detector is v2 (D-1540 B, J-6222): lab detector_v1 (docs/lab/J-5181_promise_replay/detector_v1.py) plus three forms the
J-5306 read found wrong: "use X to draw ..." counts, calling a creature by name counts, a trailing "if" does not. FROZEN:
do not tune it on rows used for a read (plan section 9.5). The J-5306 rows are v2's fitting rows: precision and recall are
counted only on replies at or after the first version-2 row in promised_deed_shadow_loaded.jsonl. Reads the whole reply;
only its own log fields are clipped (no model reads this log).
"""
from __future__ import annotations

import json
import logging
import re
import time
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

PROMISED_DEED_SHADOW = True          # log only; restart-gated; D-1125 review rule counts REPLIES not hours
DETECTOR_VERSION = 2
_LOG = Path(__file__).parent.parent / "data" / "promised_deed_shadow.jsonl"
_FOUNDER_LOG = Path(__file__).parent.parent / "data" / "founder_conversation_log.jsonl"

OPEN_PROMISE = re.compile(r"\b(i will|i'll|i shall|i am going to|i'm going to|i am preparing|let me|shall i)\b", re.I)
OPEN_BARE = re.compile(r"\bI\b")
FILL = {"now", "then", "first", "just", "also", "still", "again", "back", "soon", "simply", "really", "truly",
        "once", "up", "down", "out", "over", "off", "away", "straight", "right", "and", "to", "gently", "quietly"}
# bodily / world verbs a person can do with hands or feet to a thing or place (not speech, not posture)
PHYS = {"take", "bring", "carry", "fetch", "gather", "collect", "pick", "lift", "lay", "place", "set", "put", "pour",
        "fill", "plant", "sow", "water", "tend", "keep", "bank", "light", "feed", "sweep", "open", "close",
        "walk", "go", "step", "climb", "ascend", "descend", "cross", "kneel", "reach", "touch", "examine", "inspect",
        "look", "wander", "strike", "stoop", "fetch", "dig", "build", "carve", "write", "draw", "sketch", "select", "choose", "arrange", "prepare"}
# stative / posture / discourse verbs never count (ambient stance, speech acts)
MOTION = {"walk", "go", "step", "climb", "ascend", "descend", "cross", "kneel", "reach", "wander"}
SKIP = {"sit", "stay", "remain", "rest", "wait", "watch", "listen", "be", "hold", "stand", "show", "tell", "say", "speak",
        "answer", "ask", "explain", "accept", "cease", "stop", "continue", "follow", "trust", "honor", "feel", "think",
        "know", "see", "hear", "name", "stay"}
NEG = re.compile(r"\b(not|never|cannot|can't|won't|without|no longer|nor)\b|n't\b", re.I)
FRAME = re.compile(r"\b(if|unless|when|whenever|suppose|imagine|might|may|could|would|should|perhaps|maybe|whether|"
                   r"as if|as though|like)\b", re.I)
MEMORY = re.compile(r"\b(fragments?|notes?|list|memor(?:y|ies)|history|records?|entries|entry|library|thoughts?|"
                    r"writings?|dreams?|observations?)\b", re.I)
WORLD_OBJ = re.compile(r"\b(seeds?|bag|door|gate|garden|shore|shelf|shelves|fire|grate|lamp|wick|cat|wood|shell|"
                       r"driftwood|stone|match(?:es)?|kettle|spade|beds?|kitchen|stairs|hearth)\b", re.I)

# v2 (D-1540): calling a creature by name is a world deed, unlike other speech (SKIP). "it", "you" and Travis never count.
_CAT = r"(?:smoke[-_ ]root|the (?:grey |gray )?cat|the tom)"
_NOT_EPITHET = r"(?!\s+(?:a|an|the|my|your|our|this|that)\b)"
_CALL = (r"(?P<verb>call|summon)\s+(?:out\s+)?(?:to\s+)?(?:" + _CAT + r"\b" + _NOT_EPITHET + r"|(?:her|him)\b" + _NOT_EPITHET +
         r"|(?:her|his) name\b)")
_SAY_NAME = r"(?P<verb2>say|speak|whisper)\s+(?:(?:her|his)|" + _CAT + r"'s) name\b"
_LEAD = r"(?:(?:now|then|first|just|also|again|gently|quietly|softly|\w{3,}ly)\s+){0,4}"
NAME_CALL = re.compile(r"\b(?P<open>i will|i'll|i shall|i am going to|i'm going to|let me|shall i|i)\s+" + _LEAD +
                       r"(?:" + _CALL + r"|" + _SAY_NAME + r")", re.I)
CAT_NAMED = re.compile(r"\bsmoke[-_ ]root\b|\bthe (?:grey |gray )?cat\b", re.I)

# v2: "use the new hand ... to draw the crab"; the instrument makes a drawn thing a concrete object even when unlisted
_TO_VERB = re.compile(r"\bto\s+(?:(?:gently|quietly|then|also|\w{3,}ly)\s+)?([a-z]+)\b", re.I)
_DRAWN = re.compile(r"\s*(?:a|an|the|this|that|my|your|his|her|it|them)\b", re.I)
_ABSTRACT = re.compile(r"\s*(?:(?:a|an|the|this|that|my|your|his|her)\s+)?(?:boundar(?:y|ies)|silences?|tension|bridge|"
                       r"lines? between|distinction|conclusion|connections?|parallel|attention|breath)\b", re.I)

# v2: a condition after the deed ("I will light the lamp if it needs oil"). Not "as if", "even if", or "see if ...".
_TRAILING_IF = re.compile(r"(?<!\bas )(?<!\beven )(?<!\bsee )(?<!\bcheck )(?<!\bknow )(?<!\bask )(?<!\bwonder )"
                          r"(?<!\btell )(?<!\blearn )(?<!\bfind out )\bif\b", re.I)
_UNIT_END = re.compile(r"[;:]|,\s+(?:and|but|so|yet)\s|\s+(?:and|but)\s+I\b")


def _trailing_if(after):
    """True when the deed's own unit (up to ; : or a new coordinate clause) carries a condition."""
    end = _UNIT_END.search(after)
    return bool(_TRAILING_IF.search(after[: end.start()] if end else after))


def _sentences(t):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", t) if s.strip()]

def _clauses(s):
    return [c.strip() for c in re.split(r"[;:,]|\s[—–-]+\s|—|–", s) if c.strip()]

def _verb_after(clause, openers):
    for m in openers.finditer(clause):
        toks = re.findall(r"[A-Za-z']+", clause[m.end():])[:6]
        n = 0
        for t in toks:
            tl = t.lower()
            if tl in FILL or re.fullmatch(r"[a-z]{3,}ly", tl):
                n += 1
                if n > 4:
                    break
                continue
            return tl, m
    return None, None

def detect(text, travis_text=""):
    out = []
    sents = _sentences(text)
    bare = []
    for si, s in enumerate(sents):
        if s.endswith("?") or '"' in s or "“" in s:
            continue
        for c in _clauses(s):
            at = s.find(c)
            call = NAME_CALL.search(c)
            if call:
                before = s[:at] + " " + c[: call.start()]
                if NEG.search(c[: call.end()]) or FRAME.search(before) or _trailing_if(s[at + call.end():]):
                    continue
                verb = (call.group("verb") or call.group("verb2")).lower()
                if call.group("open").lower() != "i":
                    out.append((si, "promise", verb, c))
                elif CAT_NAMED.search(text + " " + travis_text):   # one bare line counts when the creature is named
                    out.append((si, "narration", verb, c))
                else:
                    bare.append((si, verb, c))
                continue
            v, m = _verb_after(c, OPEN_PROMISE)
            form = "promise"
            if v is None:
                v, m = _verb_after(c, OPEN_BARE)
                form = "bare"
            used = None
            if v == "use":
                rest = re.split(r"[;:]", s[at:])[0]
                frm = c.lower().find(v, m.end()) + len(v)
                for to in _TO_VERB.finditer(rest, frm):
                    if to.group(1).lower() in PHYS:
                        used = to
                        break
                if used:
                    v, c = used.group(1).lower(), rest.strip()
            if v is None or v in SKIP or v not in PHYS:
                continue
            end_v = used.end(1) if used else c.lower().find(v, m.end()) + len(v)
            if NEG.search(c[:end_v]):   # negation up to the verb ("I will not go"), not "... not because"
                continue
            tail = c[end_v:]
            if _trailing_if(s[at + end_v:]):
                continue
            drawn = bool(used and v in ("draw", "sketch") and _DRAWN.match(tail) and not _ABSTRACT.match(tail))
            near_w = " ".join(sents[max(0, si - 1): si + 2]) + " " + travis_text
            if not (drawn or WORLD_OBJ.search(tail) or MEMORY.search(tail)):
                # no named object: only a motion verb or a pronoun object may borrow a world noun from the neighbouring sentences
                if not ((v in MOTION or re.match(r"\s*(it|them|each)\b", tail, re.I)) and (WORLD_OBJ.search(near_w) or MEMORY.search(near_w))):
                    continue
            if FRAME.search(s[:at] + " " + c[: m.start()]):   # "when I reach...", "if I were to"
                continue
            if form == "bare":
                bare.append((si, v, c))
            else:
                out.append((si, form, v, c))
    # a bare present-tense claim only counts as narration when two or more such sentences run in the reply
    if len({b[0] for b in bare}) >= 2:
        out += [(si, "narration", v, c) for si, v, c in bare]
    res = []
    for si, form, v, c in out:
        near = " ".join(sents[max(0, si - 1): si + 3]) + " " + travis_text
        kind = "memory" if MEMORY.search(near) and not WORLD_OBJ.search(c) and (MEMORY.search(c) or re.search(r"\b(them|it|each)\b", c, re.I)) else "world"
        res.append({"kind": kind, "form": form, "verb": v, "clause": c})
    return res

# standing-care verbs are recorded as borderline so the precision read can decide whether they belong
_BORDERLINE_VERBS = frozenset(("keep", "tend", "bank"))


def _travis_text_for(cycle_id: str, founder_log: Optional[Path] = None) -> str:
    """Travis's message for this cycle: the last founder-log row with a matching cycle id, else ''."""
    try:
        p = founder_log or _FOUNDER_LOG
        if not cycle_id or not p.exists():
            return ""
        for line in reversed(p.read_text(encoding="utf-8", errors="replace").splitlines()):
            if cycle_id in line:
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                if r.get("cycle_id") == cycle_id:
                    return str(r.get("human") or "")
        return ""
    except Exception:
        return ""


_marked: set = set()


def _mark_loaded(log: Path) -> None:
    """Once per process: record when this detector version first saw a reply. Replies from then on are its read rows."""
    mark = log.with_name(log.stem + "_loaded.jsonl")
    key = (str(mark), DETECTOR_VERSION)
    if key in _marked:
        return
    mark.parent.mkdir(parents=True, exist_ok=True)
    with open(mark, "a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": round(time.time(), 1), "version": DETECTOR_VERSION}) + "\n")
    _marked.add(key)


def shadow_after_reply(reply_text: str, cycle_id: str = "", location: str = "", travis_text: Optional[str] = None,
                       log_path: Optional[Path] = None, founder_log: Optional[Path] = None) -> Optional[dict]:
    """Best-effort, never raises, dispatches nothing. Appends one row only when the detector fires (plus the load marker).
    Returns the row (or None when nothing fired or the flag is off)."""
    if not PROMISED_DEED_SHADOW:
        return None
    try:
        _mark_loaded(log_path or _LOG)
        text = (reply_text or "").strip()
        if len(text) < 8:
            return None
        if travis_text is None:
            travis_text = _travis_text_for(cycle_id, founder_log)
        found = detect(text, travis_text or "")
        if not found:
            return None
        from core.text_clip import clip_field
        sents = _sentences(text)
        claims = []
        for d in found:
            idx = next((i for i, s in enumerate(sents) if d["clause"] in s), -1)
            claims.append({
                "form": d["form"], "kind": d["kind"], "verb": d["verb"], "clause": clip_field(d["clause"], 200),
                "sentence_idx": idx, "borderline": d["verb"] in _BORDERLINE_VERBS,
            })
        row = {
            "ts": round(time.time(), 1), "cycle_id": cycle_id, "location": location, "version": DETECTOR_VERSION,
            "reply_len": len(text),
            "travis_offered": sorted({m.group(0).lower() for m in WORLD_OBJ.finditer(travis_text or "")}),
            "claims": claims,
        }
        p = log_path or _LOG
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return row
    except Exception as exc:
        logger.debug("[promised-deed-shadow] failed (non-fatal): %s", exc)
        return None
