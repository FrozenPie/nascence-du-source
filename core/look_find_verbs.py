"""find / check / search / retrieve / get reach the LOOK hand when the named thing is present (J-6329, D-1584).

The self-ask loop test (F-7446) found the hands read none of these verbs, so a willed "I will find the oil can" did
nothing. D-1584: they may reach the look hand only, never take; nothing is picked up or moved. Behind the flow switch
`look_find_verbs`. While it is off, only a shadow row is written (data/look_find_verbs.jsonl) and dispatch's candidate
list is returned unchanged.

The rule is narrow, because these verbs are common in figures of speech (D-1584's defeater):
  - a volition opener comes before the verb in the same sentence ("I will ...", "let me ...");
  - the thing is the verb's DIRECT object ("search the shelf", not "find the quiet of the room");
  - the thing is present: in the place he stands, or carried;
  - no other hand has already read that sentence ("check the trap" stays the trap's).
"""
from __future__ import annotations

import logging
import re
import time
from pathlib import Path

from core import profile, shadow_log

logger = logging.getLogger("nascence.look_find_verbs")

SWITCH = "look_find_verbs"
VERBS = ("find", "check", "search", "retrieve", "get")
_LOG = Path(__file__).parent.parent / "data" / "look_find_verbs.jsonl"

# Fixed things of a place that no item store lists. A place's own name counts while he stands in it, except with
# "get" ("get some wood" is gathering).
_FIXTURES = {"study": ("shelf", "desk", "window", "fire", "clock", "weather glass"),
             "garden": ("letterbox", "mailbox"),
             "shore": ("tideline", "rock-pool", "rock-pools", "pools", "shingle"),
             "wood": ()}
# Words that, standing between the verb and the noun, mean the noun is not what was asked for ("find before the candle
# burns low"). The shared direct-object grammar lets them through as modifiers.
_NOT_BETWEEN = r"before|after|until|while|about|near|beside|under|through|around|whether|how|what|where|why"


def present_words(here: str) -> tuple:
    """The words for what is here or carried. A store that cannot be read adds nothing."""
    words = list(_FIXTURES.get(here, ())) + [here]
    try:
        from core import item_recall
        for it in item_recall.collect_items():
            if it["carried"] or it["place"] == here:
                words += it["words"]
    except Exception as exc:
        logger.debug("[look_find_verbs] item read failed: %s", exc)
    try:   # the study's fixed items (lamp, oil tin ...) are not carryable, so collect_items() does not list them
        if here == "study":
            from core import sensorium, study_life
            for key, it in (((sensorium.state or {}).get("study") or {}).get("items") or {}).items():
                if it.get("place") == here and not it.get("carried"):
                    words += study_life._WORDS.get(key, ())
    except Exception as exc:
        logger.debug("[look_find_verbs] study read failed: %s", exc)
    return tuple(dict.fromkeys(w[4:] if w.startswith("the ") else w for w in words if w))


def willed_thing(text: str, here: str, present: tuple) -> tuple[str, str]:
    """(thing, sentence) for the first willed find-verb whose direct object is present, else ('', '')."""
    from core import hands
    from core.literal_will import _bare_object_hit, _sentences, _volition_openers
    openers = _volition_openers()
    for sentence in _sentences(text):
        cl = " " + " ".join(sentence.lower().split()) + " "
        at = [cl.find(o) for o in openers if o in cl]
        if not at:
            continue
        tail = cl[min(at):]
        for verb in VERBS:
            objects = tuple(w for w in present if not (verb == "get" and w == here))
            thing = _bare_object_hit(tail, (verb,), objects)
            if thing and _plain_object(tail, verb, thing, here) and hands.wants(sentence, (verb,), (thing,)):
                return thing, sentence
    return "", ""


def _plain_object(clause: str, verb: str, thing: str, here: str) -> bool:
    m = re.search(r"(?<![\w-])" + verb + r"(?![\w-])(.*?)(?<![\w-])" + re.escape(thing) + r"(?![\w-])", clause)
    if not m or re.search(r"\b(?:" + _NOT_BETWEEN + r")\b", m.group(1)):
        return False
    if thing == here:   # a place word in front of another noun names that noun ("my study notes", "the garden door")
        return bool(re.match(r"\s*(?:$|[^\w\s]|(?:for|and|to|again|now)\b)", clause[m.end():]))
    return True


def add(candidates: list, thought: str, intention: str, act_kind: str, act_object: str, here: str,
        cycle_id: str = "") -> list:
    """dispatch's candidates, with one marked look candidate when the rule holds and the switch is on."""
    try:
        texts = [thought, intention]
        if (act_kind or "").lower() == "world" and act_object:
            texts.insert(0, "I will " + act_object.strip().rstrip("."))
        if not re.search(r"\b(?:" + "|".join(VERBS) + r")\b", " ".join(t or "" for t in texts).lower()):
            return candidates   # no store is read for a thought with none of the verbs
        present = present_words(here)
        for text in texts:
            thing, sentence = willed_thing(text or "", here, present)
            if thing:
                break
        else:
            return candidates
        said = " ".join(sentence.lower().split()).strip(" .!?")

        def _same(row) -> bool:
            clause = " ".join((row[2].get("clause") or "").lower().split()).strip(" .!?")
            return bool(clause) and (clause in said or said in clause)

        if any(row[0] not in ("look", "move") and _same(row) for row in candidates):
            return candidates
        from core import flow_switch
        live = flow_switch.on(SWITCH)
        shadow_log.append(profile.guard_path(_LOG), {
            "ts": round(time.time(), 1), "cycle": (cycle_id or "")[:24], "location": here, "thing": thing,
            "sentence": sentence, "live": live, "had_look": any(r[0] == "look" for r in candidates)})
        if not live:
            return candidates
        marked = {"family": "look", "object": thing, "clause": sentence, "verdict": "DEED", "find_verb": thing}
        return [r for r in candidates if r[0] != "look"] + [("look", thing, marked, text)]
    except profile.NonLiveWriteError:
        raise
    except Exception as exc:
        logger.debug("[look_find_verbs] add failed: %s", exc)
        return candidates


def look(thing: str, raw: str) -> str:
    """The look hand for a marked candidate. A look only: nothing is picked up or moved."""
    from core import sensorium, study_life
    from nodes.inner_monologue_node import _observe_target
    # J-6720: a study item's own word goes to look() as it is; _observe_target reads "oil tin" as the seed tin.
    known = any(thing in words for words in study_life._WORDS.values())
    target = thing if known else _observe_target(f"look at the {thing}") or thing
    return sensorium.look(target, (raw or "").lower())
