"""J-5777: the ledger body with the switch on and off, on temp paths."""
import asyncio
import json
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import commitment_ledger as cl, flow_switch, model_client as mc, profile   # noqa: E402

tmp = Path(tempfile.mkdtemp())
for n in ("_LEDGER", "_ACTIVE", "_OBSERVED", "_SCAN_RAW_LOG", "_ACHIEVED_SHADOW_LOG"):
    setattr(cl, n, tmp / (n + ".json"))
cl._DIR = tmp
profile.guard_path = lambda p: p
cl._check_achievements = lambda a, *_: a
cl._spawn_deed_link_shadow = lambda *a: None
mc._num_ctx_for = lambda u: 2600
stands = [{"id": f"s{i:03d}", "statement": "z" * 300, "scope": "", "held_since": time.time(), "scans": 0}
          for i in range(30)]
for on in (False, True):
    flow_switch.on = lambda name, _on=on: _on and name == "stand_scan_batches"
    cl._ACTIVE.write_text(json.dumps(stands), encoding="utf-8")
    calls = []

    async def call(urls, system, user, **kw):
        calls.append(user)
        return None if len(calls) == 2 else {"new_commitment": None, "dissolutions": []}

    asyncio.run(cl.scan_shadow(call, ["u"], "a thought long enough to be scanned by the ledger", "c1"))
    after = json.loads(cl._ACTIVE.read_text(encoding="utf-8"))
    row = json.loads(cl._SCAN_RAW_LOG.read_text(encoding="utf-8").splitlines()[-1])
    if on:
        assert len(calls) > 2 and row["batches"] == len(calls)
        assert {c["scans"] for c in after} == {0, 1} and len(after) == 30
    else:
        assert len(calls) == 1 and "batches" not in row and {c["scans"] for c in after} == {1}
print("J-5777 ledger OK")
