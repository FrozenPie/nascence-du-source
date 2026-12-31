"""J-4927: code hand publishes its daily count to the coupling registry (coordinates only, registry-only) and
monoculture reports workshop_share. Run: python scripts/_test_J4927_code_hand_coupling.py"""
import os, sys, tempfile, time, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["NASCENCE_CODE_HAND"] = "shadow"
import core
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import code_hand as ch, coupling_rides as cr, monoculture as mc
tmp = Path(tempfile.mkdtemp())
ch._LOG = tmp / "code_hand_log.jsonl"
ch._LOG.write_text("".join(json.dumps({"ts": time.time(), "outcome": "started"}) + "\n" for _ in range(2)), encoding="utf-8")
cr.COUPLING_PUBLISH = True
before = cr._LOG.stat().st_size if cr._LOG.exists() else None
ch.publish_coupling("started")
reg = cr._REG.get(ch.LOOP)
assert reg and reg["writes_today"] == 2 and reg["cap"] == ch.DAILY_WRITE_CAP and reg["headroom"] == ch.DAILY_WRITE_CAP - 2, reg
assert set(reg) == {"ts", "stop", "writes_today", "cap", "headroom", "last_outcome"}, reg
assert (cr._LOG.stat().st_size if cr._LOG.exists() else None) == before, "must not write the shared ride file"
assert "workshop_share" in mc.compute()
r = mc.workshop_share()
assert r is None or 0.0 <= r <= 1.0
print("PASS", reg, r)
