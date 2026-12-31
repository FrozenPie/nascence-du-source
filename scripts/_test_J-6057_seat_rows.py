"""J-6057: the shadow rows for P-0008 (critic) and P-0037 (defeater judge) reach ShadowRunner from their real call
sites, and move no served call. Faked aiohttp session, temp files only, no hub or model is called. Run from a
worktree. argv[1] = a seat table to check instead of the built-in copy of the rows (read only)."""
import asyncio
import json
import sys
import tempfile
import threading
from pathlib import Path

TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core  # noqa: E402
assert Path(core.__file__).resolve().is_relative_to(TREE), core.__file__
from core import commitment_ledger, flow_switch, model_client as mc, seat_shadow, seat_table  # noqa: E402
from core import speech_timing_shadow, telemetry  # noqa: E402
from core.schema import CognitiveState  # noqa: E402
from nodes.critic_node import CriticNode  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="J-6057_"))
flow_switch._SWITCH_F = tmp / "switches.json"
telemetry._LAB_MODE = False
telemetry._DATA = tmp
telemetry._CALLS, telemetry._LAT = tmp / "llm_calls.jsonl", tmp / "llm_latency.jsonl"
telemetry._STATIONS = tmp / "stations.jsonl"
speech_timing_shadow._LOG = tmp / "sts.jsonl"
commitment_ledger._log_judge_attempt = lambda *a, **k: None
mc._HOT_SELF_CHECKED = True
if sys.argv[1:]:
    seat_table.TABLE = sys.argv[1]
else:
    seat_table.TABLE = str(tmp / "table.json")
    Path(seat_table.TABLE).write_text(json.dumps({"rows": {
        "P-0008": {"seats": ["judge_falcon3"], "mode": "shadow"},
        "P-0037": {"seats": ["judge_gemma"], "mode": "shadow"}}}), encoding="utf-8")
seat_shadow.LOG_PATH = str(tmp / "shadow.jsonl")
assert not seat_table.lint(), seat_table.lint()
POSTS = []


class _Resp:
    def raise_for_status(self): pass
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False

    async def json(self):
        text = '{"veto": false, "legitimate": true}'
        return {"message": {"content": text}, "choices": [{"message": {"content": text}}]}


class _Sess:
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False

    def post(self, url, json=None, timeout=None):
        POSTS.append(url.rsplit(":", 1)[1].split("/")[0])
        return _Resp()


mc.aiohttp.ClientSession = lambda *a, **k: _Sess()


def go(coro_fn, on):
    flow_switch._SWITCH_F.write_text(json.dumps({"seat_resolver": on, "source_record": False}), encoding="utf-8")
    flow_switch._reset_cache()
    POSTS.clear()
    asyncio.run(coro_fn())
    for t in threading.enumerate():
        if t.name == "seat-shadow":
            t.join(10)
    return list(POSTS)


def shadow_rows():
    p = Path(seat_shadow.LOG_PATH)
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


async def defeater():
    await commitment_ledger._judge_defeater({"statement": "s", "scope": "sc", "held_since": 0}, "why", "defeater", "")


async def critic():
    await CriticNode().run(CognitiveState(cycle_id="J-6057", raw_input="hello", spirit_name="Du", axiom="test"))


candidates = {"P-0037": (defeater, "11442"), "P-0008": (critic, "11440")}
for pid, (fn, cand_port) in candidates.items():
    off = go(fn, False)
    assert off and cand_port not in off[:1], (pid, off)
    n = len(shadow_rows())
    on = go(fn, True)
    new = shadow_rows()[n:]
    assert on == off + [cand_port], (pid, off, on)          # served posts unchanged, one candidate beside them
    assert len(new) == 1 and new[0]["prompt_id"] == pid and not new[0]["candidate"]["error"], (pid, new)
    print("ok", pid, "served", off, "candidate", cand_port)
print("OK J-6057")
