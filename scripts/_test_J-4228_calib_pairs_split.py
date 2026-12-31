"""J-4228/D-0832: calib_pairs split. Temp stores only."""
import sys, json, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import competence as c
assert str(Path(c.__file__).resolve()).startswith(str(Path(__file__).resolve().parent.parent)), c.__file__
e = c.effective_calib_pairs
assert e({"calib_pairs_drill": [[.9,.5]], "calib_pairs_verdict": [[.1,.1]], "calib_pairs": [[0,1]]}) == [[.9,.5]]
assert e({"calib_pairs_verdict": [[.1,.2]], "calib_pairs": [[0,1]]}) == [[.1,.2]]
assert e({"calib_pairs": [[0,1]]}) == [[0,1]] and e(None) == []
tmp = Path(tempfile.mkdtemp()); c._BELIEFS_FILE = tmp / "cb.json"
import core.profile as prof
try:
    prof.guard_path = lambda p: p
except Exception: pass
b = c.record_drill_accuracy("dx", 0.7, predicted=0.9)
assert b and b["calib_pairs_drill"] == [[0.9, 0.7]] and b["calib_pairs"] == [[0.9, 0.7]], b
bel = c.CapabilityBelief(domain="dx") if "domain" in c.CapabilityBelief.__dataclass_fields__ else c.CapabilityBelief()
bel.record_accuracy(0.4)
assert len(bel.calib_pairs_verdict) == 1 and len(bel.calib_pairs) == 1
assert bel.calibration_error() is not None
print("OK")
