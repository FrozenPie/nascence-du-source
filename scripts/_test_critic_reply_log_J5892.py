import sys, json, tempfile, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from core import critic_reply_log as c
from core.schema import CriticOutput
tmp = pathlib.Path(tempfile.mkdtemp()) / "cr.jsonl"
c._LOG = tmp
import core.profile as pr
pr.guard_path = lambda p: p
class S: cycle_id = "abcdef123456"
c.record(S(), CriticOutput(approved=False, confidence=0.7, identity_consistent=False, corrections=["a long correction " * 30]))
c.record(S(), CriticOutput(approved=True, confidence=0.9, identity_consistent=True, corrections=[]))
rows = [json.loads(l) for l in open(tmp, encoding="utf-8")]
assert len(rows) == 2 and rows[0]["approved"] is False and len(rows[0]["corrections"][0]) > 400 and rows[0]["cycle_id"] == "abcdef12"
c.ENABLED = False; c.record(S(), CriticOutput(approved=True, confidence=0.9, identity_consistent=True, corrections=[]))
assert len(open(tmp).readlines()) == 2
c.ENABLED = True; c.record(None, None)   # never raises
print("ALL OK")
