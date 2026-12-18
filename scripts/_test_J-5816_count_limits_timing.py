"""J-5816: count_limits switch on/off, item notes, latency row fields, report grouping. No model, no live data."""
import asyncio, json, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import count_limits, flow_switch, telemetry, model_client  # noqa: E402  (core before lab_env)
sys.path.insert(0, str(Path.home() / ".claude" / "skills" / "job-queue"))
import lab_env  # noqa: E402,F401

tmp = Path(tempfile.mkdtemp())
sw = tmp / "sw.json"
flow_switch._SWITCH_F = sw
telemetry._DATA, telemetry._LAT, telemetry._CALLS = tmp, tmp / "llm_latency.jsonl", tmp / "llm_calls.jsonl"
telemetry._STATIONS = tmp / "stations.jsonl"
telemetry._LAB_MODE = False


def switch(on):
    sw.write_text(json.dumps({"count_limits_off": on}))
    flow_switch._cache.update({"ts": 0.0, "v": {}, "path": None})


xs = list(range(10))
switch(False)
assert count_limits.first(xs, 6, "a") == xs[:6] and count_limits.last(xs, 4, "b") == xs[-4:]
assert telemetry.take_items() == {"a": [6, 10], "b": [4, 10]} and telemetry.take_items() is None
switch(True)
assert count_limits.first(xs, 6, "a") == xs and count_limits.last(xs, 4, "b") == xs


class _Resp:
    def raise_for_status(self): pass
    async def json(self): return {"message": {"content": "ok"}}
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False


class _Sess(_Resp):
    def post(self, *a, **k): return _Resp()


model_client.aiohttp.ClientSession = lambda *a, **k: _Sess()
model_client._hot_llama_on = lambda url: False
try:
    from core import speech_timing_shadow
    speech_timing_shadow.log_call = lambda *a, **k: None
except Exception:
    pass
assert asyncio.run(model_client.call_node("http://127.0.0.1:11433", "sys", "hello", json_mode=False)) == "ok"
row = json.loads(telemetry._LAT.read_text().splitlines()[-1])
assert row["pc"] == 5 and row["sc"] == 3 and row["wq"] >= 0 and row["it"]["a"] == [10, 10], row

sys.path.insert(0, str(ROOT / "scripts"))
import prompt_timing_report as rep  # noqa: E402
rows, _ = rep.build(tmp, 1, now=time.time() + 1)
assert rows[0]["calls"] == 1 and rows[0]["med_chars"] == 8 and "a 10/10" in rows[0]["items"], rows
print("PASS J-5816")
