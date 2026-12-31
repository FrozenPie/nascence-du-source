"""J-4479: composition_log place/sumner rows carry material_sha + material_head; other sources do not."""
import sys, json, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # BEFORE lab_env
from core import composition as co
assert str(ROOT) in str(Path(co.__file__).resolve()), co.__file__
sys.path.insert(1, str(Path.home() / '.claude' / 'skills' / 'job-queue'))
import lab_env
ok = True
def check(n, c):
    global ok; ok &= bool(c); print("  [%s] %s" % ("PASS" if c else "FAIL", n))
with lab_env.isolate(also=[(co, ["_STATE", "_LOG", "_NATURE_LOG"])], db="empty") as d:
    d = Path(d)
    co._STATE = d / "s.json"; co._LOG = d / "l.jsonl"; co._NATURE_LOG = d / "n.jsonl"
    mat = "You are in the study. What is before you:\n" + "wet grass " * 80
    co._record("describe", "t", "p" * 50, 0.5, "f", rung=1, source="place", topic="x", material=mat)
    co._record("describe", "t", "p" * 50, 0.5, "f", rung=1, source="book", topic="y", material=mat)
    co._record("describe", "t", "p" * 50, 0.5, "f", rung=1, source="sumner", topic="z", material="sea")
    rows = [json.loads(l) for l in co._LOG.read_text(encoding="utf-8").splitlines()]
    check("place row has head capped 400", rows[0]["material_head"] == mat[:400] and len(rows[0]["material_sha"]) == 16)
    check("book row has none", "material_head" not in rows[1])
    check("sumner row has head", rows[2]["material_head"] == "sea")
print("ALL PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
