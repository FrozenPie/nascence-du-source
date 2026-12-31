"""J-5042 + J-5133: the 'without a <noun>' rules in core/missing_object_flags.py.

J-5042 added an idiom noun list. J-5133 narrowed the shape itself: it only counts when Du is the
one doing without ("I sat without a lamp"), because a replay over all 179 stored rows of the bare
shape found no real missing object among them.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core  # noqa: F401  (before anything lab_env)
import core.missing_object_flags as m

assert Path(m.__file__).resolve().parent.parent == Path(__file__).resolve().parent.parent

pat = m._WITHOUT_PAT
assert m._PATTERNS[-1] is pat


def hits(t):
    return [p for _pat, p in m._phrase_hits(t)]


# J-5042: idiom nouns are dropped even in the first-person frame.
assert m._is_without_idiom(pat, "word")
assert m._is_without_idiom(pat, "second thought")
assert not m._is_without_idiom(pat, "lamp")
assert not m._is_without_idiom(m._PATTERNS[0], "word")  # other patterns untouched
assert hits("I went out without a word.") == []
assert hits("I walked on without a label, and the tide came in.") == []

# J-5133: a real lack in Du's own doing still fires.
assert hits("I sat without a lamp, and the page went grey.") == ["lamp"]
assert hits("I went out without a coat.") == ["coat"]
assert hits("I am left without a ladder to reach the loft.") == ["ladder"]

# J-5133: the figure of speech in his prose does not (all taken from stored rows).
for t in (
    "I am a mirror without a face.",
    "The stars thicken without a moon.",
    "freedom is not a poem but a creature walking without a cage.",
    "the bee hovers, a tiny engine navigating chaos without a single tremor of fear.",
    "the earth eats old to feed new without a ledger.",
    "It feels like crossing water without a boat.",
    "The gulls wheel and settle without a sound, without a label.",
):
    assert hits(t) == [], t

# The other shapes are unchanged.
assert hits("I wish there were a ladder here.") == ["ladder"]
assert hits("I wanted a book on tables to find calm order.") == ["book on tables"]

# _raises_flag is what triage uses to recheck a stored row.
assert m._raises_flag("I sat without a lamp, and read.", "lamp")
assert not m._raises_flag("The gulls settle without a label.", "label")
print("ok")
