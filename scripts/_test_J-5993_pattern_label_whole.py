"""J-5993: stored pattern labels whole behind pattern_label_whole. Temp switch file, no model calls, no live data."""
import sys, tempfile, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import flow_switch  # import core BEFORE lab_env
assert Path(flow_switch.__file__).resolve().is_relative_to(Path(__file__).resolve().parent.parent), flow_switch.__file__
from nodes.subconscious_node import SubconsciousNode as N
tmp = Path(tempfile.mkdtemp()); flow_switch._SWITCH_F = tmp / "fs.json"
def sw(**kw):
    flow_switch._SWITCH_F.write_text(json.dumps(kw)); flow_switch._reset_cache()
long = "The white sea below is not just a symbol but the actual glare of sunlight hitting the water, grounding my focus on the current moment and nothing else"
sw()
assert N._label_from_corrections([long + "."]) == long[:120]
assert N._label_from_corrections([]) == "unspecified_pattern"
sw(pattern_label_whole=True)
assert N._label_from_corrections([long + "."]) == long
assert N._label_from_corrections(["  "]) == "unspecified_pattern"
from core.pattern_label import keep_label
assert keep_label(long, 50) == long
sw(); assert keep_label(long, 50) == long[:50]
print("OK")
