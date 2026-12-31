"""Hermetic test for J-5693 (D-1487 option 1): core.prompt_call_provenance.observe_call. No LLM, no live data."""
from __future__ import annotations
import json, sys, tempfile, time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # BEFORE lab_env
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
from core import prompt_call_provenance as pcp, flow_switch, profile

ok_all = True
def check(name, cond):
    global ok_all
    ok_all = ok_all and bool(cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}")

tmp = Path(tempfile.mkdtemp(prefix="J-5693_"))
pcp._FILE = tmp / "prompt_call_provenance.jsonl"
# J-6587 (F-7837): the test fence refused these live-file writes; each store now points at a temp path.
import importlib as _il
for _mn, _an in (("core.telemetry", "_CALLS"), ("core.telemetry", "_STATIONS")):
    _mo = _il.import_module(_mn)
    setattr(_mo, _an, type(getattr(_mo, _an))(tmp / Path(str(getattr(_mo, _an))).name))
flow_switch._SWITCH_F = tmp / "flow_switches.json"
flow_switch._cache.update({"ts": 0.0, "v": {}, "path": None})
check("switch registered", "prompt_call_provenance" in flow_switch.SWITCHES)
SYS, USR = "You are a station.", "Secret memory text " * 50
pcp.observe_call(SYS, USR, len(USR), "http://x:1", "nodes.a:1(A)", "m", 4096, "fn")
check("off by default: no file", not pcp._FILE.exists())
flow_switch._SWITCH_F.write_text(json.dumps({"prompt_call_provenance": True}))
flow_switch._cache.update({"ts": 0.0, "v": {}, "path": None})
pcp.observe_call(SYS, USR, len(USR), "http://x:1", "nodes.a:1(A)", "m", 4096, "fn")
pcp.observe_call(SYS, USR + "!", len(USR), "http://x:1", "nodes.a:1(A)", "m", 4096, "fn")
rows = [json.loads(l) for l in pcp._FILE.read_text(encoding="utf-8").splitlines()]
check("two rows", len(rows) == 2)
check("hash-only: no prompt text stored", "Secret" not in pcp._FILE.read_text(encoding="utf-8"))
check("same system hash, different assembly hash", rows[0]["system_sha256"] == rows[1]["system_sha256"] and rows[0]["assembly_sha256"] != rows[1]["assembly_sha256"])
check("sizes and caller", rows[0]["chars_user"] == len(USR) and rows[0]["caller"] == "nodes.a:1(A)" and rows[0]["chars_delivered"] == len(USR))
pcp._FILE = tmp  # a directory: unwritable
try:
    pcp.observe_call(SYS, USR, 1)
    check("fail-open on unwritable path", True)
except Exception:
    check("fail-open on unwritable path", False)
pcp._FILE = tmp / "prompt_call_provenance.jsonl"
# through the real call layer: call_node must not change its prompt and must log a row (HTTP is stubbed to fail fast)
import asyncio
from core import model_client as mc
n0 = len(pcp._FILE.read_text(encoding="utf-8").splitlines())
try:
    asyncio.run(asyncio.wait_for(mc.call_node("http://127.0.0.1:1", SYS, "hello J-5693", timeout=1), 5))
except BaseException:
    pass
rows = [json.loads(l) for l in pcp._FILE.read_text(encoding="utf-8").splitlines()]
check("call_node writes a row before any network", len(rows) == n0 + 1 and rows[-1]["chars_user"] == len("hello J-5693"))
print("ALL PASS" if ok_all else "FAILED")
sys.exit(0 if ok_all else 1)
