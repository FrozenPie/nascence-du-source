"""J-5181/J-5192 v1 (widened from v0 held-out misses): SHADOW detector of promised/narrated physical deeds in a reply (D-1098 B).
Pure regex, no model call, no side effects. Offline replay only; nothing here is imported by core/.
detect(text, travis_text="") -> list of {kind, form, verb, clause}   kind: world | memory
"""
import re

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
            v, m = _verb_after(c, OPEN_PROMISE)
            form = "promise"
            if v is None:
                v, m = _verb_after(c, OPEN_BARE)
                form = "bare"
            if v is None or v in SKIP or v not in PHYS:
                continue
            if NEG.search(c[: c.lower().find(v, m.end()) + len(v)]):   # negation up to the verb ("I will not go"), not "... not because"
                continue
            tail = c[c.lower().find(v, m.end()) + len(v):]
            near_w = " ".join(sents[max(0, si - 1): si + 2]) + " " + travis_text
            if not (WORLD_OBJ.search(tail) or MEMORY.search(tail)):
                # no named object: only a motion verb or a pronoun object may borrow a world noun from the neighbouring sentences
                if not ((v in MOTION or re.match(r"\s*(it|them|each)\b", tail, re.I)) and (WORLD_OBJ.search(near_w) or MEMORY.search(near_w))):
                    continue
            if FRAME.search(s[: s.find(c)] + " " + c[: m.start()]):   # "when I reach...", "if I were to"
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
        res.append({"kind": kind, "form": form, "verb": v, "clause": c[:140]})
    return res
