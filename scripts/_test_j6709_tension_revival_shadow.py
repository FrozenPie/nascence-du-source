"""J-6709: the revival shadow logs a match, changes nothing, and is silent with the switch off. Temp paths only."""
import copy
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import flow_switch, tension_revival_shadow as trv  # noqa: E402

tmp = Path(tempfile.mkdtemp())
flow_switch._SWITCH_F = tmp / "flow_switches.json"
trv.ARCHIVE, trv.LOG = tmp / "arch.jsonl", tmp / "log.jsonl"
trv.ARCHIVE.write_text("".join(json.dumps(r) + "\n" for r in [
    {"id": "a", "label": "old a", "count": 7, "centroid": [1, 0, 0], "member_event_ids": ["e1"],
     "resolution_attempts": [{"text": "tried"}], "_demoted_why": "long_cold", "_demoted_ts": 10},
    {"id": "b", "label": "old b", "count": 3, "centroid": [0, 1, 0]}]), encoding="utf-8")
new = {"id": "n", "label": "new", "count": 3, "centroid": [0.9, 0.1, 0.0], "member_event_ids": ["e2"]}
before, arch = copy.deepcopy(new), trv.ARCHIVE.read_bytes()

os.environ.pop("NASCENCE_FLOW_TENSION_REVIVAL_SHADOW", None)
trv.observe(new)
assert not trv.LOG.exists()
os.environ["NASCENCE_FLOW_TENSION_REVIVAL_SHADOW"] = "1"
trv.observe(new)
trv.observe({"id": "m", "centroid": [0, 0, 1]})   # nothing close: no row
trv.observe({})                                   # malformed: no raise
rows = [json.loads(x) for x in trv.LOG.read_text(encoding="utf-8").splitlines()]
assert len(rows) == 1 and rows[0]["archived_id"] == "a" and rows[0]["count"] == 7, rows
assert rows[0]["resolution_attempts"] and rows[0]["_demoted_why"] == "long_cold" and rows[0]["n_shared_events"] == 0
assert new == before and trv.ARCHIVE.read_bytes() == arch
print("PASS")
