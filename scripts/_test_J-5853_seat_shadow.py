"""J-5853 / J-6030 / J-5966: shadow hook, llama-server timings, hot-lane model name. Temp files only; the aiohttp
session is faked, so no hub or model is called. Run from a worktree."""
import asyncio
import json
import os
import sys
import tempfile
import threading
from pathlib import Path

os.environ["NASCENCE_HOT_LLAMA"] = "1"
TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core  # noqa: E402
assert Path(core.__file__).resolve().is_relative_to(TREE), core.__file__
from core import flow_switch, lane_scheduler, model_client as mc, seat_shadow, seat_table  # noqa: E402
from core import source_record, speech_timing_shadow, telemetry  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="J-5853_"))
flow_switch._SWITCH_F = tmp / "switches.json"
telemetry._LAB_MODE = False
telemetry._DATA = tmp
telemetry._CALLS, telemetry._LAT = tmp / "llm_calls.jsonl", tmp / "llm_latency.jsonl"
telemetry._STATIONS = tmp / "stations.jsonl"
speech_timing_shadow._LOG = tmp / "sts.jsonl"
mc._HOT_SELF_CHECKED = True
seat_table.TABLE, seat_table.REGISTRY = str(tmp / "table.json"), str(tmp / "registry.jsonl")
seat_shadow.LOG_PATH = str(tmp / "shadow.jsonl")
Path(seat_table.REGISTRY).write_text(json.dumps(
    {"id": "P-1", "kind": "call", "keys": ["__main__:caller"], "lane": "hot :11433"}) + "\n", encoding="utf-8")

BLOB = "C:\\m\\blobs\\sha256-dec52a44569a2a25341c4e4d"
HOT, CAND = "http://127.0.0.1:11433", "http://127.0.0.1:11440"
POSTS = []


class _Resp:
    def __init__(self, d): self.d = d
    def raise_for_status(self): pass
    async def json(self): return self.d
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False


class _Sess:
    timings = {"cache_n": 2612, "prompt_n": 4, "prompt_ms": 56.8, "predicted_n": 149, "predicted_ms": 3731.2}
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False

    def post(self, url, json=None, timeout=None):
        POSTS.append(url)
        if url.startswith(HOT):
            d = {"model": BLOB, "choices": [{"message": {"content": "the served answer, long enough to probe"}}]}
            if _Sess.timings is not None:
                d["timings"] = _Sess.timings
            return _Resp(d)
        return _Resp({"message": {"content": "the candidate words that must never be attributed"}})


mc.aiohttp.ClientSession = _Sess


def switches(**on):
    flow_switch._SWITCH_F.write_text(json.dumps({"seat_resolver": False, "source_record": False, **on}),
                                     encoding="utf-8")
    flow_switch._reset_cache()


def row(mode="shadow"):
    Path(seat_table.TABLE).write_text(json.dumps(
        {"rows": {"P-1": {"seats": ["judge_falcon3"], "mode": mode}}}), encoding="utf-8")


async def caller(**k):
    return await mc.call_node(HOT, "sys", "user", **k)


def go(**k):
    POSTS.clear()
    out = asyncio.run(caller(**k))
    for t in threading.enumerate():
        if t.name == "seat-shadow":
            t.join(10)
    return out


def shadow_rows():
    p = Path(seat_shadow.LOG_PATH)
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


def last_latency():
    return json.loads(telemetry._LAT.read_text(encoding="utf-8").splitlines()[-1])


# J-6030: counts off the timings block; no block = no keys
switches()
go()
assert {k: last_latency()[k] for k in ("pe", "pe_s", "ec", "ec_s")} == {"pe": 4, "pe_s": 0.057, "ec": 149, "ec_s": 3.731}
_Sess.timings = None
go()
assert not {"pe", "pe_s", "ec", "ec_s"} & set(last_latency())
assert mc._llama_counts({"timings": {"prompt_n": True, "predicted_ms": -1}}) == {} and mc._llama_counts(None) == {}

# J-5853: switch off = one post, no shadow row, whatever the table says
row()
go()
assert POSTS == [HOT + "/v1/chat/completions"] and not shadow_rows()

# switch on: served answer unchanged, candidate called once and logged, no lane slot, not noted as his words
switches(seat_resolver=True, source_record=True)
source_record._HEARD.clear()
before = dict(lane_scheduler._stats)
assert go(json_mode=False) == "the served answer, long enough to probe"
assert POSTS == [HOT + "/v1/chat/completions", CAND + "/api/chat"], POSTS
r, = shadow_rows()
assert r["prompt_id"] == "P-1" and r["incumbent"]["output"] == "the served answer, long enough to probe"
assert r["candidate"]["output"].startswith("the candidate words") and not r["candidate"]["error"], r
assert lane_scheduler._stats["acquired"] == before["acquired"] + 1
assert [e["model"] for e in source_record._HEARD] == ["qwen3.5:9b"]

# J-5966: the blob is named by the port, the sha kept as a detail; other names untouched
who = source_record.who_wrote("the served answer, long enough to probe")
assert who["model"] == "qwen3.5:9b" and who["blob"] == "sha256-dec52a44569a", who
assert source_record.stamp({}, "the served answer, long enough to probe")["written_by"]["blob"] == "sha256-dec52a44569a"
assert source_record._model_name("http://x:9999", BLOB) == ("sha256-dec52a44569a", "sha256-dec52a44569a")
assert source_record._model_name(HOT, "D:/m/yi.Q4.gguf") == ("yi.Q4.gguf", "")
assert source_record._model_name(CAND, "falcon3:7b") == ("falcon3:7b", "")

# pinned / override / live row / already-the-candidate-seat: no shadow
n = len(shadow_rows())
go(model_override="m")
with mc.prompt_seat(mc.SEAT_PIN):
    go()
row("inherit")
go()
assert len(shadow_rows()) == n

# a failing candidate is a row, never an error for the served call
row()
real = seat_shadow._runner()
good, real.call = real.call, lambda *a: (_ for _ in ()).throw(TimeoutError("slow"))
assert go() == "the served answer, long enough to probe"
assert shadow_rows()[-1]["candidate"]["error"].startswith("TimeoutError")
real.call = good
print("J-5853 / J-6030 / J-5966: PASS")
