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


def note(text, fired=False):
    r = next(r for r in lw.classify(text) if r["family"] == "look" and r["verdict"] == "DEED")
    return lvs.note(r, text, fired, "c1", "study")


assert note("I will go out to the garden.") is True          # motion: the rule would drop it
assert note("I will bank the fire.") is True
assert note("I will look at the garden.") is False           # a real look is kept
assert note("I will observe the light hitting the desk before I write again.") is False
assert note("I will study the sea.", fired=True) is True     # the strict rule drops it ...
rows = [json.loads(l) for l in lvs._LOG.read_text(encoding="utf-8").splitlines()]
assert [r["kept_wide"] for r in rows] == [False, False, True]   # ... the wide-verb variant keeps it
assert rows[-1]["fired"] is True
assert lvs.note({"family": "move", "features": {}}, "x", False) is False
src = (ROOT / "core" / "dispatch.py").read_text(encoding="utf-8")
assert "_lvs.note(c, _text, bool(ans), cycle_id, here)" in src
print("OK J-4993 look-verb shadow")
