"""J-6493: per-server lane slots (flag off = record only) and the cycle id on the llm_latency row. Temp files only;
the aiohttp session is faked, so no hub or model is called. Run from a worktree."""
import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

os.environ["NASCENCE_HOT_LLAMA"] = "1"
os.environ.pop("NASCENCE_LANE_PER_SERVER", None)
TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core  # noqa: E402
assert Path(core.__file__).resolve().is_relative_to(TREE), core.__file__
from core import creation_facts, flow_switch, lane_scheduler as lane, lane_server_slots as lss  # noqa: E402
from core import model_client as mc, speech_timing_shadow, telemetry  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="J-6493_"))
flow_switch._SWITCH_F = tmp / "switches.json"
flow_switch._SWITCH_F.write_text(json.dumps({"seat_resolver": False, "source_record": False}), encoding="utf-8")
flow_switch._reset_cache()
telemetry._LAB_MODE = False
telemetry._DATA = tmp
telemetry._CALLS, telemetry._LAT = tmp / "llm_calls.jsonl", tmp / "llm_latency.jsonl"
telemetry._STATIONS = tmp / "stations.jsonl"
speech_timing_shadow._LOG = tmp / "sts.jsonl"
mc._HOT_SELF_CHECKED = True
HOT, OTHER = "http://127.0.0.1:11433", "http://127.0.0.1:11439"
DELAY = 0.05


class _Resp:
    def __init__(self, d): self.d = d
    def raise_for_status(self): pass
    async def json(self):
        await asyncio.sleep(DELAY)
        return self.d
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False


class _Sess:
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False

    def post(self, url, json=None, timeout=None):
        if url.startswith(HOT):
            return _Resp({"choices": [{"message": {"content": "a served answer"}}]})
        return _Resp({"message": {"content": "another served answer"}})


mc.aiohttp.ClientSession = _Sess


def rows():
    p = telemetry._LAT
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


def clean():
    lss._inflight.clear(); lss._held.clear(); lss._waiters.clear()
    assert lane._active == 0 and not [w for w in lane._waiters if not w[2].done()], lane.status()


async def t_off_records_only():
    """Flag off: three hot calls run together exactly as before; the rows say how many were ahead."""
    assert lss.ENABLED is False
    n0 = len(rows())
    await asyncio.gather(*[mc.call_node(HOT, "sys", "user") for _ in range(3)])
    got = rows()[n0:]
    assert len(got) == 3 and sorted(r["sa"] for r in got) == [0, 1, 2], got
    assert all("sw" not in r and "cy" not in r and r["wq"] < DELAY for r in got), got
    assert lss._held == {} and lss._inflight == {"11433": 0}, lss.status()
    clean()


async def t_cycle_id():
    """A call inside an open cycle carries its id; after the cycle closes, or outside one, it carries none."""
    async def one_cycle():
        creation_facts.note_cycle("0123456789abcdef-cycle")
        try:
            await mc.call_node(HOT, "sys", "user")
            await asyncio.gather(mc.call_node(OTHER, "sys", "user"))       # a child task inherits it
        finally:
            creation_facts.close_cycle()
        await mc.call_node(HOT, "sys", "user")                             # the cycle is closed
    n0 = len(rows())
    await asyncio.create_task(one_cycle())
    await mc.call_node(HOT, "sys", "user")
    got = rows()[n0:]
    assert [r.get("cy") for r in got] == ["0123456789ab", "0123456789ab", None, None], got
    assert got[1]["node"] == "11439" and got[1]["sa"] == 0, got
    clean()


async def t_on_orders_by_tier():
    """Flag on: one hot call at a time, the waiting ones leave in tier order, and a call to another server is not held."""
    lss.ENABLED = True
    try:
        order, peak = [], [0, 0]

        async def call(name, tier):
            async with lane.slot(tier, HOT):
                peak[0] += 1
                peak[1] = max(peak[1], peak[0])
                order.append(name)
                await asyncio.sleep(DELAY)
                peak[0] -= 1

        first = asyncio.create_task(call("first", lane.TIER_IDLE))
        await asyncio.sleep(0)
        later = [asyncio.create_task(call(n, t)) for n, t in
                 (("idle_a", lane.TIER_IDLE), ("monitor", lane.TIER_MONITOR), ("idle_b", lane.TIER_IDLE),
                  ("human", lane.TIER_CONVERSATION))]
        await asyncio.sleep(0)
        assert lane._active == 1 and lss.status()["waiting"] == {"11433": 4}, (lane.status(), lss.status())
        n0 = len(rows())
        await mc.call_node(OTHER, "sys", "user")                 # the other server is free: no wait at all
        assert order == ["first"] and rows()[n0]["wq"] < DELAY, (order, rows()[n0])
        await asyncio.gather(first, *later)
        assert order == ["first", "human", "idle_a", "idle_b", "monitor"], order
        assert peak[1] == 1, peak
        assert lss._held == {"11433": 0} and lss._inflight["11433"] == 0, lss.status()
        clean()

        # through model_client: the second hot call's row shows the server wait
        n0 = len(rows())
        await asyncio.gather(mc.call_node(HOT, "sys", "user"), mc.call_node(HOT, "sys", "user"))
        got = rows()[n0:]
        assert [r["sa"] for r in got] == [0, 0] and "sw" not in got[0] and got[1]["sw"] >= DELAY * 0.8, got
        assert got[1]["wq"] >= got[1]["sw"] * 0.9, got            # the server wait is inside wq
        clean()

        # fail-open: a waiter proceeds after SERVER_MAX_WAIT_S, and the count comes back to zero
        lss.SERVER_MAX_WAIT_S, keep = 0.02, lss.SERVER_MAX_WAIT_S
        try:
            t0 = lss._stats["timed_out"]
            order.clear(); peak[1] = 0
            await asyncio.gather(call("a", 2), call("b", 2))
            assert order == ["a", "b"] and peak[1] == 2 and lss._stats["timed_out"] == t0 + 1, (order, peak, lss._stats)
            assert lss._held == {"11433": 0}, lss.status()
        finally:
            lss.SERVER_MAX_WAIT_S = keep
        clean()

        # a cancelled waiter leaves no slot held and does not block the next one
        hold = asyncio.create_task(call("hold", 2))
        await asyncio.sleep(0)
        gone = asyncio.create_task(call("gone", 0))
        nxt = asyncio.create_task(call("next", 2))
        await asyncio.sleep(0)
        gone.cancel()
        await asyncio.gather(hold, nxt, gone, return_exceptions=True)
        assert gone.cancelled() and order[-2:] == ["hold", "next"], order
        assert lss._held == {"11433": 0}, lss.status()
        clean()

        # BYPASS (another thread's loop) never reaches the gate
        tok = lane.BYPASS.set(True)
        try:
            async with lane.slot(2, HOT), lane.slot(2, HOT):
                assert not lss._held.get("11433") and not lss._inflight.get("11433"), lss.status()
        finally:
            lane.BYPASS.reset(tok)
    finally:
        lss.ENABLED = False


def t_keys():
    assert lss.server_key(HOT) == "11433" and lss.server_key(HOT + "/") == "11433"
    assert lss.server_key("") == "" and lss.server_key(None) == "" and lss.server_key("http://host") == ""


async def main():
    t_keys()
    await t_off_records_only()
    await t_cycle_id()
    await t_on_orders_by_tier()
    assert not any(str(p).startswith("C:\\Nascence\\data") for p in (telemetry._LAT, telemetry._CALLS))
    print("J-6493 OK:", len(rows()), "rows in", tmp)


asyncio.run(main())
