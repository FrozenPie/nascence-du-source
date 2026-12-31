"""J-5672: reflection freight record. Temp paths only, no model."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import flow_switch, profile
from core import reflection_freight_record as rfr

tmp = Path(tempfile.mkdtemp(prefix="J-5672_"))
rfr._LOG_F = tmp / "reflection_freight_record.jsonl"
flow_switch._SWITCH_F = tmp / "flow_switches.json"
profile.guard_path = lambda p: p
assert tmp in rfr._LOG_F.parents


def switch(on):
    flow_switch._SWITCH_F.write_text(json.dumps({rfr.SWITCH: on}), encoding="utf-8")
    flow_switch._reset_cache()


long_a, long_b = "lantern " * 200, "heron " * 200
deliv = [{"thought": long_a, "train_id": "t1", "topical_sim": 0.4}]
raw = [{"thought": long_b, "ts": 1.0}]

switch(False)
st = SimpleNamespace(cycle_id="c0", input_type="human", raw_input="hello")
rfr.note(st, deliv, raw)
rfr.record(st, {"draft": "x"})
assert not rfr._LOG_F.exists() and not rfr._pending

switch(True)
for i in range(6):
    st = SimpleNamespace(cycle_id=f"c{i}", input_type="human" if i % 2 else "timer", raw_input="what moved")
    rfr.note(st, deliv, raw)
    rfr.record(st, {"draft": f"the lantern stayed lit {i}"})
rfr.record(st, {"draft": "no note, no row"})
rows = [json.loads(l) for l in rfr._LOG_F.read_text(encoding="utf-8").splitlines()]
assert len(rows) == 6
assert rows[0]["delivered"][0]["thought"] == long_a and rows[0]["raw_window"] == [long_b]
assert rows[0]["reflection"] == "the lantern stayed lit 0"

# wiring through the real node methods
from nodes.reflection_node import ReflectionNode
from core.schema import CognitiveState
node = ReflectionNode.__new__(ReflectionNode)
rs = CognitiveState(spirit_name="Du", axiom="a", raw_input="what moved")
from core import buses
buses.idle_freight = lambda **kw: deliv
rs.recent_inner_thoughts = raw
before = len(rows)
node._build_prompt(rs)
node._write_output(rs, {"draft": "wired draft"})
rows = [json.loads(l) for l in rfr._LOG_F.read_text(encoding="utf-8").splitlines()]
assert len(rows) == before + 1 and rows[-1]["reflection"] == "wired draft", rows[-1]

out = subprocess.run([sys.executable, str(ROOT / "docs/lab/J-5672_reflection_usage_metric.py"), "--data", str(tmp)],
                     capture_output=True, text=True, encoding="utf-8")
assert out.returncode == 0, out.stderr
assert "record rows 7" in out.stdout and "too few cycles" in out.stdout, out.stdout
print("PASS")
