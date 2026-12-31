"""Offline test for core/plant_cause_shadow.py (J-5657). Temp log only; no model, no live store."""
import json, os, sys, tempfile, types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import plant_cause_shadow as pcs  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="J-5657_")) / "log.jsonl"
pcs._write = lambda rec: tmp.open("a", encoding="utf-8").write(json.dumps(rec) + "\n")
rows = lambda: [json.loads(x) for x in tmp.read_text(encoding="utf-8").splitlines()] if tmp.exists() else []
state = types.SimpleNamespace(recent_inner_thoughts=[])


def tick(text, during=None, **kw):
    b = pcs.before_tick(state)
    if during:
        during()
    if text:
        state.recent_inner_thoughts.append({"thought": text})
    pcs.after_tick(b, state, **kw)


look = lambda: pcs.note_evidence("p1", "rosemary", ["the rosemary"])

os.environ.pop("NASCENCE_PLANT_CAUSE_SHADOW", None)
look(); tick("The rosemary died of frost.")
assert not rows() and not pcs._pending, "off: nothing"

os.environ["NASCENCE_PLANT_CAUSE_SHADOW"] = "1"
tick("Why is the rosemary like that, was it the frost?", during=look)
assert [r["kind"] for r in rows()] == ["evidence"], "the thought that willed the look is not read"
tick("")                                          # a tick with no thought
tick("The library has it.", system_note=True)     # a system sentence is not mine
long = "I think the frost got the rosemary. " + "More. " * 300
tick(long)
r = rows()[-1]
assert r["nth"] == 1 and r["thought"] == long and r["strict"][0]["causes"] == {"frost": ["frost"]}
for _ in range(pcs.READ_NEXT + 2):
    tick("Nothing much.")
assert len([x for x in rows() if x["kind"] == "thought"]) == pcs.READ_NEXT and not pcs._pending

n = ["rosemary"]
assert not pcs.strict_match("Why this, was it the frost?", n), "bare this is not the plant"
assert not pcs.strict_match("The rosemary is waterlogged.", n)
assert not pcs.strict_match("The rosemary is like a planet.", n)
assert not pcs.strict_match("The rosemary stands there. I am cold.", n)
for s in ("the rosemary froze", "the rosemary is frozen", "rosemary dried out", "birds pecked the rosemary"):
    assert pcs.strict_match(s, n), s
print("OK")
