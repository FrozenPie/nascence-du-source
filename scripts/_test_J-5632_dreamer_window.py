"""J-5632 / D-1298: dreamer window handshake, budget-warning caller, consolidate_hot route. No model calls, temp dirs."""
import ast
import asyncio
import json
import logging
import os
import socket
import sys
import tempfile
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["NASCENCE_DREAMER_ENGINE"] = "yi"     # J-5936: the declared window is the yi hub's; Gemma declares none
from core import model_client as mc          # noqa: E402
from core import grounded_learning as gl     # noqa: E402
from core import flow_switch                 # noqa: E402
from core.schema import SERVE_CHAINS         # noqa: E402

FAILS = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


tmp = Path(tempfile.mkdtemp())
mc._HUB_CTX_DIR = tmp
url = "http://127.0.0.1:11442"
check("no declaration: 8192", mc._num_ctx_for(url) == 8192)
(tmp / "hub_ctx_11442.json").write_text("garbage", encoding="utf-8")
check("unreadable declaration: 8192", mc._num_ctx_for(url) == 8192)

# the hub's own writer, lifted from its source so the test needs no server stack
src = (ROOT / "scripts" / "nascence_cpu_server.py").read_text(encoding="utf-8")
node = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "_declare_ctx")
ns = {"os": os, "Optional": Optional, "__file__": str(ROOT / "scripts" / "nascence_cpu_server.py")}
exec(compile(ast.Module(body=[node], type_ignores=[]), "hub", "exec"), ns)
declare = ns["_declare_ctx"]
with socket.socket() as s:
    s.bind(("127.0.0.1", 0))
    free = s.getsockname()[1]
check("free port declares", declare("127.0.0.1", free, 16384, str(tmp)))
os.replace(tmp / f"hub_ctx_{free}.json", tmp / "hub_ctx_11442.json")
check("declared 16384 is used", mc._num_ctx_for(url) == 16384)
check("another host's :11442 keeps the table", mc._num_ctx_for("http://LAN-HOST:11442") == 8192)
with socket.socket() as busy:
    busy.bind(("127.0.0.1", 0))
    busy.listen()
    check("a taken port declares nothing", not declare("127.0.0.1", busy.getsockname()[1], 16384, str(tmp)))


class _Cap(logging.Handler):
    msgs = []

    def emit(self, r):
        self.msgs.append(r.getMessage())


mc.logger.addHandler(_Cap())


async def _over():
    mc._cap_prompt("x" * 60000, url)

asyncio.run(mc.with_call_label("closure:compose_line", _over()))
check("budget warning names the labelled caller", "caller closure:compose_line" in _Cap.msgs[-1])

flow_switch._SWITCH_F = tmp / "flow_switches.json"
flow_switch.reset_cache() if hasattr(flow_switch, "reset_cache") else None
bg = SERVE_CHAINS["background"]
gl._flow_on = lambda name: False
check("switch off: background chain", gl._writer_urls(bg) is bg)
gl._flow_on = lambda name: name == "consolidate_hot"
check("switch on: hot chain", gl._writer_urls(bg) == SERVE_CHAINS["hot"])
check("switch registered", "consolidate_hot" in flow_switch.SWITCHES)

sup = (ROOT / "scripts" / "supervisor.py").read_text(encoding="utf-8")
check("supervisor launches 11442 at 8192", "_CPU_CTX = {11442: 8192}" in sup and "_CPU_CTX.get(port, 8192)" in sup)
print("FAILED" if FAILS else "ALL PASS")
sys.exit(1 if FAILS else 0)
