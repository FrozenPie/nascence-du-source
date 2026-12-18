"""
The take works from what I know, not from the small model's training (founder ruling 2026-12-09, P-0087):
"If it is part of him, it should not be receiving World knowledge, only Du's knowledge."

Two halves. The prompt gives the small model only labelled material of mine and asks it to quote, not to answer.
A prompt cannot guarantee that, so ground() checks the reply in code and removes what cannot be traced:
  * key_facts and direct_answer survive only as a WHOLE sentence of the labelled material (the label is attached here,
    never by the model); a deterministic arithmetic result is the one other thing allowed;
  * literal_ask survives only when every word of it is a word of the moment or one of a few framing words.
What this does NOT show: that a literal_ask rearranging the moment's own words means what the moment meant, that a
quoted sentence is true, or that it bears on the moment. Memories are not here: retrieval runs after the take is fired.
Everything passes whole.
"""
from __future__ import annotations

import re
import time

_HEAD = (
    "I am taking one narrow, plain look at this moment, alongside the rest of my thinking. I work only from what is "
    "written below: the moment, and what I have with me, each part marked with where it came from. Anything not written "
    "there I do not know, and I do not fill it in from anywhere else. Nothing below is certain.\n"
)
_WHO = {
    "human": "A person is speaking to me; THE MOMENT is what they said. I begin literal_ask with 'The speaker'.\n",
    "internal": ("THE MOMENT is a question I asked myself. Nobody else is speaking. I begin literal_ask with "
                 "'The question asks'.\n"),
}
_SCHEMA = (
    "I answer only with a JSON object with exactly these three keys: literal_ask (one plain sentence saying what is "
    "asked or said, using only words that are in the moment), direct_answer (one whole sentence copied exactly from "
    "what I have with me when it answers the moment, else null; a sum I may work out), key_facts (a list of 0 to 2 "
    "whole sentences copied exactly from what I have with me that bear on the moment; an empty list when nothing there "
    "does). I do not know is a good answer: null and []."
)

_FRAME = frozenset(
    "the speaker question ask say tell want wish would like know whether about what who whom how why when where which "
    "if a an of to is are was were be been being it its they them their he she his her i me my you your we us our this "
    "that these those and or but for in on at with from by as do does did can could should will shall may might not no "
    "there some any".split())


def system(input_type: str) -> str:
    return _HEAD + _WHO.get(input_type, _WHO["human"]) + _SCHEMA


def _age(ts) -> str:
    try:
        h = (time.time() - float(ts)) / 3600.0
    except Exception:
        return "at an unknown time"
    return "within the last hour" if h < 1 else f"about {h:.0f} hours ago"


def known(state) -> list[tuple[str, str]]:
    """(where it came from, text) pairs, whole, from what the cycle holds when the take is fired. Never raises."""
    out: list[tuple[str, str]] = []
    try:
        seen = getattr(state, "observation", None)
        if seen:
            out.append(("what I see right now", str(seen)))
    except Exception:
        pass
    try:
        for ex in list(getattr(state, "conversation_history", None) or []):
            when = _age(ex.get("ts"))
            if ex.get("human"):
                out.append((f"what a person told me {when}, not checked", str(ex["human"])))
            if ex.get("entity"):
                out.append((f"what I said {when}, may be wrong", str(ex["entity"])))
    except Exception:
        pass
    try:
        last = (getattr(state, "recent_inner_thoughts", None) or [{}])[-1].get("thought")
        if last:
            out.append(("my own latest musing, not a fact", str(last)))
    except Exception:
        pass
    return out


def user(moment: str, sources: list) -> str:
    if not sources:
        return f"THE MOMENT:\n{moment}\n\nWHAT I HAVE WITH ME:\n(nothing)"
    return f"THE MOMENT:\n{moment}\n\nWHAT I HAVE WITH ME:\n" + "\n".join(f"[{label}]\n{text}" for label, text in sources)


# --- the check -----------------------------------------------------------------------------------------------------

def _norm(text: str) -> str:
    return " ".join(str(text).split()).casefold().strip(" \"'“”‘’.!?。！？")


def _sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+|(?<=[。！？])|\n+", str(text)) if s.strip()]


def _stem(word: str) -> str:
    for end in ("'s", "ing", "ed", "es", "s"):
        if word.endswith(end) and len(word) - len(end) >= 3:
            word = word[:-len(end)]
            break
    return word[:-1] if word.endswith("e") and len(word) > 3 else word


def _words(text: str) -> list[str]:
    return [_stem(w) for w in re.findall(r"[^\W_]+(?:'[^\W_]+)?", str(text).casefold().replace("’", "'"))]


def _source_of(line: str, sources: list) -> str | None:
    want = _norm(line)
    if not want:
        return None
    for label, text in sources:
        if any(_norm(s) == want for s in _sentences(text)):
            return label
    return None


def ground(take: dict, moment: str, sources: list, arithmetic: bool = False) -> tuple[dict | None, list[str]]:
    """Remove every part of a take that cannot be traced to the moment or the labelled material. Adds only labels."""
    reasons: list[str] = []
    ask = str(take.get("literal_ask") or "")
    allowed = set(_words(moment)) | {_stem(w) for w in _FRAME}
    if any(w not in allowed for w in _words(ask)):
        ask = ""
        reasons.append("dropped_untraced_ask")
    answer = take.get("direct_answer")
    facts = [f for f in (take.get("key_facts") or []) if f]
    if not arithmetic:
        if answer:
            label = _source_of(answer, sources)
            answer = f"{answer} [{label}]" if label else None
            if not label:
                reasons.append("dropped_untraced_answer")
        kept = []
        for fact in facts:
            label = _source_of(fact, sources)
            if label:
                kept.append(f"{fact} [{label}]")
            else:
                reasons.append("dropped_untraced_fact")
        facts = kept
    if not (ask or answer or facts):
        return None, reasons + ["nothing_traceable"]
    return {"literal_ask": ask, "direct_answer": answer, "key_facts": facts}, reasons
