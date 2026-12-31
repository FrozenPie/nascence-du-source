"""J-6674: the hot-lane hold. No model call: the "hot lane" here is a dead local port. Writes only to a temp dir."""
import asyncio
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import hot_lane_hold as h          # noqa: E402
from core import model_client, profile       # noqa: E402

assert Path(h.__file__).is_relative_to(ROOT), h.__file__
TMP = Path(tempfile.mkdtemp(prefix="hot_hold_"))
DEAD = "http://127.0.0.1:9"
h._LOG = TMP / "hot_lane_hold.jsonl"
h._hot_urls = lambda: {DEAD}
h.POLL_S = 0.01
profile.guard_path = lambda p: Path(p)
on = {"v": True}
h.enabled = lambda: on["v"]


def rows():
    return [json.loads(x) for x in h._LOG.read_text(encoding="utf-8").splitlines()] if h._LOG.exists() else []


def as_module(name):
    """A coroutine function whose frame belongs to module `name`."""
    g = {"__name__": name, "h": h}
    exec("async def call(url):\n    await h.wait_turn(url)\n    return 'ran'\n", g)
    return g["call"]


async def main():
    bg = as_module("core.self_implication")
    # switch off / stop notice / internal turn: no hold at all
    on["v"] = False
    assert h.begin("human") is None
    on["v"] = True
    assert h.begin("human", False) is None and h.begin("internal") is None
    assert await asyncio.wait_for(bg(DEAD), 1) == "ran" and rows() == []
    # held, then released at Voice start: the call runs later, and both rows are there
    tok = h.begin("human")
    t = asyncio.create_task(bg(DEAD))
    await asyncio.sleep(0.05)
    assert not t.done() and [r["ev"] for r in rows()] == ["deferred"]
    assert await asyncio.wait_for(as_module("nodes.voice_node")(DEAD), 1) == "ran"      # the reply is not held
    assert await asyncio.wait_for(bg("http://127.0.0.1:11439"), 1) == "ran"             # other lanes are not held
    h.voice_start()
    assert await asyncio.wait_for(t, 1) == "ran"
    h.release(tok)
    a, b = rows()
    assert (a["ev"], b["ev"], b["why"]) == ("deferred", "ran", "released") and a["id"] == b["id"]
    # many held calls: every "deferred" id gets a "ran"
    h._LOG.unlink()
    tok = h.begin("human")
    ts = [asyncio.create_task(as_module(m)(DEAD)) for m in sorted(h.DEFERRABLE) for _ in range(3)]
    await asyncio.sleep(0.05)
    h.release(tok)                                   # cycle ended without voicing
    assert await asyncio.wait_for(asyncio.gather(*ts), 2) == ["ran"] * len(ts)
    d = {r["id"] for r in rows() if r["ev"] == "deferred"}
    assert len(d) == len(ts) and d == {r["id"] for r in rows() if r["ev"] == "ran"}
    # backstop: a hold nobody releases ends by itself
    h._LOG.unlink()
    h.MAX_HOLD_S = 0.05
    h.begin("human")
    assert await asyncio.wait_for(bg(DEAD), 1) == "ran" and rows()[-1]["why"] == "deadline"
    h._holds.clear()
    h.MAX_HOLD_S = 300.0
    # cancellation is recorded as such, not as run
    h._LOG.unlink()
    h.begin("human")
    t = asyncio.create_task(bg(DEAD))
    await asyncio.sleep(0.03)
    t.cancel()
    await asyncio.gather(t, return_exceptions=True)
    assert rows()[-1]["ev"] == "cancelled"
    h._holds.clear()
    # wiring: call_node asks the hold, with the awaiting module, before anything is sent (cancelled while held)
    h._LOG.unlink()
    h.begin("human")
    g = {"__name__": "core.guidance_learning", "mc": model_client}
    exec("async def call(url):\n    await mc.call_node(url, 's', 'u')\n", g)
    with model_client.prompt_seat(model_client.SEAT_PIN):
        t = asyncio.create_task(g["call"](DEAD))
    await asyncio.sleep(0.05)
    assert not t.done() and rows()[-1]["caller"] == "core.guidance_learning", rows()
    t.cancel()
    await asyncio.gather(t, return_exceptions=True)
    h._holds.clear()
    src = (ROOT / "core" / "orchestrator.py").read_text(encoding="utf-8")
    assert "_hlh.begin(input_type, founder_canon)" in src and "_hlh.release(_bg_hold)" in src
    assert src.index("_hlv.voice_start()") < src.index('async with _pss.stage("voice")')
    print("OK hot_lane_hold")


asyncio.run(main())
