"""The idle prompt body in first person (D-1356, plan docs/staged/idle_prompt_first_person.md). Switch
`idle_first_person`.

Only text THE CODE WROTE is turned. The string literals of the files that feed the idle prompt are read once (AST),
and a second-person word in a finished seed part is turned only when it sits inside one of those literals and outside
quotation marks. What Travis said, what a book says, recalled memories and my own earlier words are not literals in
the code, so their "you" stays "you". Nothing is cut or added. Any fault returns the text unchanged.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_DIRS = ("core", "nodes")
_SPLIT = re.compile(r"\{[^{}\n]*\}")                       # .format slots inside a literal
_YOU_WORD = re.compile(r"\b(?:you|your|yours|yourself|you're|you've|you'd|you'll)\b", re.I)
_CLAUSE = re.compile(r"(?<=[.;:])\s+|\s+—\s+|\n")
_MIN_CHARS = 14
_SHORT = ("to your right", "to your left", "behind you", "ahead of you", "Something you ", "you notice", "You answered:", "You smell ",
          "(you notice) You ", "came back to me: You ", "source: your ", "ago you meant to ", '" you: "', "- you can ",
          "You look around: your ", "Your own tablets stand ", "(in your study), when a want")   # J-6092: f-string stubs under _MIN_CHARS
_fragments: list | None = None

_PROTECT = (
    re.compile(r'"[^"]{0,20000}?"'),        # J-6092: the empty "" of the JSON template is a pair, or pairing shifts
    re.compile(r"“[^”]{1,20000}?”"),
    re.compile(r"(?<![A-Za-z])'(?=\S)[^\n]{1,4000}?(?<=\S)'(?![A-Za-z])"),
)

_OBJ_PREV = set(
    "to with for of from at toward towards into onto upon inside beside around in on by past near behind under above "
    "against beyond within through off about like lets let pulls pull reach reaches reached reaching finds found "
    "tells told calls gives gave brings brought takes meets met holds keeps kept leaves shows shown asks asked "
    "given draws drew carries follows watches than struck strikes moves serving serve tell show give leave keep "
    "makes made make help helps wants followed moved taught helped stirred remind reminds teach following watching bring warms offers "
    "costs regards satisfied ignoring giving herding sees hears".split())
_SUBJ_NEXT = set(
    "are were have had do did can could will would may might must shall should need go went come came make made hold "
    "held know knew asked raised wondered woke wake slept spoke said read lived cannot actually already just now last "
    "still first also never once".split())

_PHRASES = (
    ("you are", "I am"), ("are you", "am I"), ("you were", "I was"), ("were you", "was I"), ("you're", "I'm"),
    ("you've", "I've"), ("you'll", "I'll"), ("you'd", "I'd"), ("yourself", "myself"), ("yours", "mine"),
    ("your", "my"), ("you", None),
)
_WORDS = re.compile(r"\b(?:" + "|".join(p for p, _ in _PHRASES) + r")\b", re.I)
_REPL = {p: r for p, r in _PHRASES}


def _load() -> list:
    global _fragments
    if _fragments is not None:
        return _fragments
    found: set = set()
    for d in _DIRS:
        for f in (_ROOT / d).rglob("*.py"):
            try:
                tree = ast.parse(f.read_text(encoding="utf-8-sig"))
            except Exception:
                continue
            for node in ast.walk(tree):
                if not (isinstance(node, ast.Constant) and isinstance(node.value, str)):
                    continue
                for whole in _SPLIT.split(node.value):
                  for piece in (whole, *_CLAUSE.split(whole)):   # a builder may drop part of a literal
                    if not _YOU_WORD.search(piece):
                        continue
                    if len(piece.strip()) >= _MIN_CHARS or piece.lstrip().startswith("("):
                        found.add(piece)
    _fragments = sorted(found.union(_SHORT), key=len, reverse=True)
    return _fragments


def _word(m: re.Match, text: str) -> str:
    found = m.group(0)
    low = found.lower()
    new = _REPL[low]
    if new is None:
        prev = re.search(r"([A-Za-z']+)[ \t]*$", text[max(0, m.start() - 30):m.start()])
        prev = prev.group(1).lower() if prev else ""
        nxt = re.match(r"[ \t]+([A-Za-z']+)", text[m.end():m.end() + 30])
        nxt = nxt.group(1).lower() if nxt else ""
        if prev in _OBJ_PREV and nxt not in ("are", "were", "have", "had"):
            new = "me"
        elif nxt in _SUBJ_NEXT:
            new = "I"
        else:
            new = "me" if not nxt else "I"
    if found.isupper() and len(found) > 1:
        return new.upper()
    if found[0].isupper() and new[0] != "I":
        before = text[:m.start()].rstrip(" \t(")
        if not before or before[-1] in ".!?:\n":
            return new[0].upper() + new[1:]
    return new


def turn(text: str, template: list | None = None) -> str:
    """`text` with second person turned to first inside `template` spans [(start, end)], or everywhere when None
    (text that is wholly the code's own). Quoted spans are never touched."""
    kept = [m.span() for rx in _PROTECT for m in rx.finditer(text)]

    def sub(m: re.Match) -> str:
        a, b = m.span()
        if any(x <= a and b <= y for x, y in kept):
            return m.group(0)
        if template is not None and not any(x <= a and b <= y for x, y in template):
            return m.group(0)
        return _word(m, text)

    return _WORDS.sub(sub, text)


def seed_part_first_person(part: str) -> str:
    """One seed part (or the wrapper or closing line) with the code's own second person turned to first."""
    try:
        if not _YOU_WORD.search(part):
            return part
        spans = []
        for frag in _load():
            at = part.find(frag)
            while at >= 0:
                spans.append((at, at + len(frag)))
                at = part.find(frag, at + 1)
        return turn(part, spans) if spans else part
    except Exception:
        return part
