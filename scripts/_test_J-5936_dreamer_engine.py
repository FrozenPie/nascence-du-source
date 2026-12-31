"""J-5936 (D-1462): the :11442 switch. Both engines, each in its own process: request shape, model label, seat family,
supervisor spec. No server is contacted and no store is written (model call and telemetry are stubbed)."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHILD = r'''
import asyncio, io, sys, contextlib
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[1] + "/scripts")
want = sys.argv[2]
from core import dreamer_engine as de, model_client as mc, peers, seat_table, telemetry
from nodes import dream_node as dn
for n in ("log_llm_call", "log_thought_station", "log_llm_latency", "take_items"):
    setattr(telemetry, n, lambda *a, **k: None)
seen = []
async def fake_llama(base_url, system, user, temp, max_tokens, timeout, **kw):
    seen.append("v1"); return "ok"
mc._call_hot_llama = fake_llama
class Boom:
    def __init__(self, *a, **k): seen.append("ollama"); raise RuntimeError("stop")
mc.aiohttp.ClientSession = Boom
try:
    asyncio.run(mc.call_node(dn._DREAM_URLS[0], "s", "u", json_mode=False))
except RuntimeError:
    pass
tag = de.GEMMA_TAG if want == "gemma" else de.YI_TAG
assert seen == ["v1" if want == "gemma" else "ollama"], seen
assert mc._model_for(dn._DREAM_URLS[0]) == tag == dn._DREAM_MODEL
for p in ("darwin", "keats", "lovelace", "buddha"):
    assert peers.PERSONAS[p]["model"] == tag, p
assert seat_table.SEATS["dreamer"][1] == want
assert not de.serves_llama("http://127.0.0.1:11439") and not de.serves_llama("http://LAN-HOST:11442")
with contextlib.redirect_stdout(io.StringIO()):
    import supervisor
spec = supervisor.SERVERS["dreamer_hub"]
if want == "gemma":
    assert spec["proc_match"] == "llama-server" and spec["health_path"] == "/health", spec
    assert "--sleep-idle-seconds" in spec["args"] and "11442" in spec["args"]
else:
    assert spec["proc_match"] == "python" and spec["health_path"] == "/api/tags" and "yi:34b-v1.5" in spec["args"]
print("PASS", want)
'''

fails = 0
for engine in ("gemma", "yi"):
    env = {**os.environ, "NASCENCE_DREAMER_ENGINE": engine, "NASCENCE_TEST_FENCE": "1"}   # J-6471: the child may not write live data/
    r = subprocess.run([sys.executable, "-X", "utf8", "-c", CHILD, str(ROOT), engine], env=env, cwd=str(ROOT),
                       capture_output=True, text=True, timeout=240)
    print(r.stdout.strip() or r.stderr.strip()[-1500:])
    fails += r.returncode != 0
sys.exit(1 if fails else 0)
