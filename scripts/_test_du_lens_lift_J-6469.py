"""J-6469 / D-1621: the Du-lens gauge reports lift over chance. Temp paths only: python scripts/_test_du_lens_lift_J-6469.py"""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import du_lens_gauge as g

g._LOG = Path(tempfile.mkdtemp(prefix="j6469_")) / "gauge.jsonl"
assert g.summary(g._LOG)["lift_all"] is None
# an old row (no `said`) counts for the rate but not for lift
g._LOG.write_text(json.dumps({"ts": 1.0, "kind": "idle", "present": ["grate|place:study"], "fired": []}) + "\n", encoding="utf-8")
study, shore = {"ts": 100.0, "place": "study"}, {"ts": 100.0, "place": "nowhere"}
g.record_idle(study, "The grate is cold.")           # present, fired
g.record_idle(study, "Nothing much.")                # present, not fired
g.record_idle(shore, "Nothing much.")                # context absent
r = g.record_idle(shore, "Nothing much at all.")     # context absent
assert r["said"] == [] and r["n_present"] == 0, r
s = g.summary(g._LOG, now=100.0)
assert s["lift_thoughts"] == 4, s
# grate base = 1/4, in study 1/2 -> lift 2.0
assert s["pairs"]["grate|place:study"]["lift"] == 2.0, s["pairs"]["grate|place:study"]
assert s["lift_all"] == 2.0 and s["lift_24h"] == 2.0, s
assert s["pairs_with_lift"] == 1 and s["pairs_above_chance"] == 1, s
assert s["pairs"]["grate|place:study"]["present"] == 3
print("OK")
