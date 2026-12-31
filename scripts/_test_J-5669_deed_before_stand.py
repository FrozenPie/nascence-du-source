"""J-5669: a deed older than the stand must not fulfil it. Pure functions plus _check_achievements on stubs; no stores."""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import commitment_ledger as cl

cl._dw_text = lambda cid: ""
stand = {"id": "s1", "statement": "write a letter to Darwin about barnacles", "scope": "", "held_since": 1000.0,
         "load_bearing": True}
old = {"content": "Dear Darwin, a letter about barnacles.", "origin": "letter", "ts": 999.0}
new = dict(old, content="Dear Darwin, another letter about barnacles.", ts=1001.0)

assert cl._achieved_by(stand, [old]) is None and cl._achieved_detail(stand, [old]) == {}
assert "another" in cl._achieved_by(stand, [old, new]) and "another" in cl._achieved_detail(stand, [old, new])["deed"]
assert cl._achieved_by(stand, [dict(old, ts=1000.0)]), "same instant counts"
assert cl._achieved_by(stand, [{k: v for k, v in old.items() if k != "ts"}]), "no timestamp: kept"

# an older stand in the same scan widens the fetch; the younger stand must still ignore the older deed
tmp = Path(tempfile.mkdtemp(prefix="J-5669_"))
cl._DIR, cl._LEDGER = tmp, tmp / "ledger.jsonl"
cl._recent_enactments = lambda since: [old]
cl._log_event = cl._stakes = lambda *a, **k: (_ for _ in ()).throw(AssertionError("nothing may retire"))
other = dict(stand, id="s0", statement="mend the kettle", held_since=1.0)
assert len(cl._check_achievements([other, dict(stand)], "c", 2000.0)) == 2
print("J-5669 ok")
