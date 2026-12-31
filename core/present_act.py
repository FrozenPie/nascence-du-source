"""D-1628 (J-6461): an act of my own that I state as happening now ("I cut a thyme sprig") is a deed my body does.

The deed vote's model calls such a sentence "narration" and stopped it. This is the strict test that lets it through:
the sentence opens with "I <bodily verb>" in the present, nothing in the sentence makes it future, conditional, asked,
negated, undecided or remembered, nothing in the whole thought says dream, memory or story, and a hand's own grammar
already reads it as a deed (core/literal_will). Anything in doubt is False, so it is judged as before.

A move needs its destination named in the same clause ("to the garden"): "I step over the fallen trunk" walks nowhere.
Climbing the oak needs the oak or a tree named; climbing over the fallen trunk is its own act (core/wood_life).
Such an act is done now or not at all: deed_vote marks it so dispatch never stages it for later.
Switch: flow switch `present_act` (needs deed_vote). Off = the vote as before.
"""
from __future__ import annotations

import re

SWITCH = "present_act"

_VERBS = ("climb", "walk", "step", "head", "go", "move", "cut", "clip", "snip", "pick", "harvest", "gather", "collect",
          "fetch", "take", "grab", "put", "set", "water", "sow", "plant", "dig", "weed", "rake", "sweep", "clean", "wash",
          "wipe", "light", "feed", "stoke", "open", "close", "shut", "wind", "trim", "fill", "draw", "pour", "brew",
          "boil", "steep", "chop", "split", "saw", "sharpen", "push", "pull", "lift", "tie", "stake", "cover", "net",
          "turn", "spread", "sniff", "smell", "scrape", "sketch", "hum", "whistle", "sing")
_SAME_PAST = ("cut", "put", "set", "shut", "split", "spread")      # "I cut" may be then as well as now
_MOVES = ("climb", "walk", "step", "head", "go", "move")
_PROGRESSIVE = {"putting": "put", "setting": "set", "cutting": "cut", "stepping": "step", "digging": "dig",
                "shutting": "shut", "splitting": "split", "chopping": "chop", "clipping": "clip", "snipping": "snip",
                "netting": "net", "grabbing": "grab", "humming": "hum"}
for _v in _VERBS:
    _PROGRESSIVE.setdefault((_v[:-1] if _v.endswith("e") else _v) + "ing", _v)

_LEAD = r"^\W*(?:(?:now|so|then|instead|and|but)\b,?\s+)?"
_OWN = re.compile(_LEAD + r"I(?:(?:\s+am|['’]m)\s+(?:now\s+)?(?P<ing>\w+ing)"
                  r"|\s+(?:(?:now|slowly|quietly|carefully|gently)\s+)?(?P<verb>\w+))\b", re.I)
# Anywhere in the sentence: not a doing of this moment.
_NOT_NOW = re.compile(
    r"[?\"“”]|n['’]t\b|['’]ll\b|['’]d\b|\b(?:whether|if|unless|would|could|might|may|should|must|will|shall|let me|need|needs|"
    r"want|wants|wish|hope|going to|about to|plan|perhaps|maybe|not|never|no longer|or|wonder|wondering|decide|deciding|"
    r"choose|choosing|hesitate|hesitating|as though|as if|once|ago|earlier|this morning|before dawn|back then|"
    r"tomorrow|tonight|soon|later|someday|when i)\b", re.I)
# Anywhere in the thought or its intention: a dream, a memory or a story may be what is being told.
_TOLD = re.compile(
    r"\b(?:dream\w*|remember\w*|recall\w*|stor(?:y|ies)|tales?|imagin\w+|suppos\w+|yesterday|last night|long ago|used to|"
    r"(?:book|letter|page|passage|poem|author)\s+(?:says|said|reads|writes|wrote))\b|[\"“]\s*I\b", re.I)
_PAST_SELF = re.compile(r"\bI\s+(?:was|had|did|saw|felt|went|came|took|stood|\w+ed)\b")
# In the act's own clause: not a thing a hand can touch.
_ABSTRACT = re.compile(
    r"\b(?:thoughts?|mind|questions?|memor\w+|ideas?|logic|fear|words?|thread|friction|silence|noise|truth|self|my head|"
    r"heart|loop|answer|concept|void|meaning|chaos|pulse|doubt|worry|grief|urge)\b", re.I)
_DEST = re.compile(r"\b(?:to|toward|towards|into)\s+(?:the\s+)?(?:study|garden|gate|woods?|shore|sea|beach|water['’]s edge|"
                   r"cottage|house)\b", re.I)
_TREE = re.compile(r"\boak\b|(?<!fallen )\btree\b|\bclimb\w*\s+(?:over|across|past)\s+(?:\w+\s+){0,3}?(?:trunk|log)\b|"
                   r"\bfallen\s+(?:\w+\s+)?(?:trunk|tree|log|macrocarpa)\b|\b(?:trunk|macrocarpa)\b", re.I)


def enabled() -> bool:
    try:
        from core import flow_switch
        return flow_switch.on(SWITCH)
    except Exception:
        return False


def hand_text(sentence: str) -> str:
    """The clause that states the act: what the hand reads, so a later clause cannot choose its object or place."""
    s = re.sub(_LEAD, "", sentence.strip(), flags=re.I)
    return re.split(r"\s*[,;:—]\s*|\s+(?:and|while|as|but)\s+", s)[0].strip(" .!")


def families(sentence: str, thought: str, intention: str, readings: list) -> list:
    """The hands for a present act of my own stated in this sentence; [] = not one (judged as before)."""
    m = _OWN.match(sentence or "")
    if not m or not readings:
        return []
    ing = (m.group("ing") or "").lower()
    verb = _PROGRESSIVE.get(ing, "") if ing else (m.group("verb") or "").lower()
    if verb not in _VERBS:
        return []
    whole = f"{thought or ''} {intention or ''}"
    if _NOT_NOW.search(sentence) or _TOLD.search(sentence) or _TOLD.search(whole):
        return []
    if verb in _SAME_PAST and _PAST_SELF.search(whole):
        return []
    clause = hand_text(sentence)
    if _ABSTRACT.search(clause):
        return []
    from core import literal_will as lw
    said = {verb}
    if verb in ("take", "grab"):                                # "I take the shears to cut ..."
        said.update(re.findall(r"\bto (\w+)", clause.lower()))
    out = []
    for r in readings:
        fam = r.get("family")
        known = {v.split()[0] for v in (lw._FAMILIES.get(fam) or {}).get("verbs", ())}
        if not said & known or fam in out:
            continue
        if fam == "move" and not (verb in _MOVES and _DEST.search(clause)):
            continue
        if fam == "climb_tree" and not _TREE.search(clause):
            continue
        out.append(fam)
    return out
