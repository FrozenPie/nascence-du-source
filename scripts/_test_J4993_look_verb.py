"""J-4993: the look-needs-a-verb SHADOW. Temp log only; no model, no live store.
The rule drops a look DEED made from volition + object alone; today's classifier verdict is unchanged."""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import literal_will as lw, look_verb_shadow as lvs  # noqa: E402

assert Path(lw.__file__).resolve().is_relative_to(ROOT)
lvs._LOG = Path(tempfile.mkdtemp(prefix="J4993_")) / "look_verb_shadow.jsonl"


def look(text):
    return next(r for r in lw.classify(text) if r["family"] == "look")


def note(text, fired=False):
    r = look(text)
    assert r["verdict"] == "DEED"
    return lvs.note(r, text, fired, "c1", "study")


# J-6453: motion with no look verb is no look DEED any more
for t in ("I will go out to the garden.", "I will bank the fire.", "I want to walk the tideline to see if it warms."):
    assert look(t)["verdict"] == "GRAY" and look(t)["features"]["no_willed_look"], t
# a willed look verb elsewhere in the thought keeps the look (its own sentence names nothing the table lists)
assert look("I will go down to the sea now. I want to observe the bird.")["verdict"] == "DEED"
assert next(r for r in lw.classify("I will go out to the garden.") if r["family"] == "move")["verdict"] == "DEED"
assert note("I will go out to the garden. I want to watch the gull.") is True   # the strict rule would still drop it
assert note("I will look at the garden.") is False           # a real look is kept
assert note("I will observe the light hitting the desk before I write again.") is False
assert note("I will study the sea.", fired=True) is True     # the strict rule drops it ...
rows = [json.loads(l) for l in lvs._LOG.read_text(encoding="utf-8").splitlines()]
assert [r["kept_wide"] for r in rows] == [True, True]   # ... the wide-verb variant keeps it
assert rows[-1]["fired"] is True
assert lvs.note({"family": "move", "features": {}}, "x", False) is False
# J-6142: the reader's own acts are not the rule's; the willed-verb widening keeps a real look and drops motion
assert lvs.note({"family": "look", "reader": True, "clause": "I need to see the roots."}, "x", True) is False
assert lvs.kept_willed("I need to stop measuring the sky and simply watch the hawk fall.") is True
assert lvs.kept_willed("I will go up to the garden and examine the worms.") is True
assert lvs.kept_willed("I will go out to the garden.") is False
assert lvs.kept_willed("I want to read further to see if the text reconciles them.") is False
assert lvs.kept_willed("I watch the wind. I must move through the garden now.") is False
assert look("I will check the letterbox.")["verdict"] == "DEED"      # check/open: the letterbox only
assert lvs.kept_willed("I will check the fire.") is False
src = (ROOT / "core" / "dispatch.py").read_text(encoding="utf-8")
assert "_lvs.note(c, f\"{_text} " in src
print("OK J-4993 look-verb shadow")
