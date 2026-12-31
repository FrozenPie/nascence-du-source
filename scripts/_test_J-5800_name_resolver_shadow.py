"""J-5800: shadow name resolver. Temp stores, no model calls, no live data. Run: python scripts/_test_J-5800_name_resolver_shadow.py"""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import flow_switch, name_resolver_shadow as n  # import core BEFORE lab_env
assert Path(n.__file__).resolve().is_relative_to(Path(__file__).resolve().parent.parent), n.__file__
tmp = Path(tempfile.mkdtemp())
n._LEDGER = tmp / "l.jsonl"; n._CAT_STATE = tmp / "c.json"; n._LOG = tmp / "log.jsonl"
n._LEDGER.write_text("\n".join(json.dumps(r) for r in [
    {"ts": 1.0, "source": "react", "text": "named her Decoy"},
    {"ts": 2.0, "source": "naming", "which": "grey", "text": "named her Smoke-Root"},
    {"ts": 3.0, "source": "naming", "which": "tom", "text": "named the black cat Ash", "name": "Ash", "key": "black_cat"}]) + "\n")
n._CAT_STATE.write_text('{"name": "Smoke-Root"}')
flow_switch._SWITCH_F = tmp / "fs.json"
t = n.table(True)
assert set(t) == {"Smoke-Root", "Ash"}, t
assert t["Smoke-Root"]["confidence"] == 0.85 and "grey cat" in t["Smoke-Root"]["what"]
assert t["Ash"]["confidence"] == 0.7 and "tom" in t["Ash"]["what"]
assert n.resolve("Decoy") is None
assert [h["name"] for h in n.find_names("Smoke-Root and Ash sat; Smoke-Roots no; Ashen no")] == ["Smoke-Root", "Ash"]
flow_switch._SWITCH_F.write_text('{"name_resolver_shadow": false}'); flow_switch._reset_cache()
assert n.observe("x", "Smoke-Root") == [] and not n._LOG.exists(), "off must log nothing"
flow_switch._SWITCH_F.write_text('{"name_resolver_shadow": true}'); flow_switch._reset_cache()
assert len(n.observe("left_lane.ground_thought", "Is Smoke-Root a plant?")) == 1
rows = [json.loads(l) for l in n._LOG.read_text().splitlines()]
assert rows[0]["site"] == "left_lane.ground_thought" and rows[0]["confidence"] == 0.85 and "grey cat" in rows[0]["would_say"], rows
assert n.observe("x", "nothing here") == []
n._LEDGER = tmp / "missing.jsonl"; assert n.table(True) == {} and n.observe("x", "Smoke-Root") == []   # fail-open
print("OK")
