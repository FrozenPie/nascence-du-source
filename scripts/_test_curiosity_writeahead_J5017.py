"""J-5017: tests for core/curiosity_writeahead.py. No store, no model: readers and the model call are replaced.
Run: python scripts/_test_curiosity_writeahead_J5017.py
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

from core import curiosity_flow as cf   # noqa: E402
from core import curiosity_writeahead as wa   # noqa: E402
from core import model_client as mc   # noqa: E402

fails = []


def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


state_items = [(2.0, "A thought I had", "x")]
cf.last_cycle = lambda: {"content": "Q: why?\nA: because", "ts": 1.0, "input_type": "internal"}
cf.since_items = lambda t0, t1=None: list(state_items)
cf.bored = lambda: False
wa._log = lambda *a, **k: LOG.append((a, k))
LOG = []
calls = []


async def fake_call(urls, system, prompt, **kw):
    calls.append((urls, system, prompt, kw))
    return {"questions": [{"q": "Is it so?", "from": "1"}]}
mc.call_node_json = fake_call


class Node:
    base_urls = ["http://x"]
    max_tokens = 100
    _flow_meta = None
    wrote = None

    def _temperature(self, s):
        return 0.2

    async def _write_output(self, state, data):
        self.wrote = data


async def main():
    n = Node()
    wa.WRITE_AHEAD_LIVE = False
    check("flag off: take is False and nothing called", not await wa.take(n, None) and not calls)
    check("flag off: ensure_started starts nothing", (wa.ensure_started(None), wa._task)[1] is None)
    wa.WRITE_AHEAD_LIVE = True
    check("nothing ready: take False", not await wa.take(n, None))
    check("prepare ok", await wa.prepare(n, None))
    check("call: whole prompt, flow system, hot lane, monitor tier",
          calls[0][1] == cf.SYSTEM and calls[0][2].startswith("1. Where my last thinking ended")
          and calls[0][0] == cf.FLOW_URLS and calls[0][3]["tier"] == 3)
    check("prepare did not touch node", n._flow_meta is None and n.wrote is None)
    check("take used when inputs stand", await wa.take(n, None) and n.wrote and n._flow_meta["n_items"] == 1
          and n._last_user_prompt == calls[0][2])
    check("take consumes: second take False", not await wa.take(n, None))
    await wa.prepare(n, None)
    state_items.append((3.0, "A thought I had", "y"))
    n2 = Node()
    check("new item since: take refuses, node untouched", not await wa.take(n2, None) and n2.wrote is None)
    check("refused answer is dropped", wa._ready is None)
    await wa.prepare(n, None)
    cf.last_cycle = lambda: {"content": "Q: new", "ts": 9.0, "input_type": "internal"}
    check("new lived record: take refuses", not await wa.take(Node(), None))

    async def boom(*a, **k):
        raise RuntimeError("down")
    mc.call_node_json = boom
    check("model failure: prepare False, no ready", not await wa.prepare(n, None) and wa._ready is None)
    check("busy flag released after failure", wa._busy is False)

asyncio.run(main())
print("FAILED: %s" % fails if fails else "all passed")
sys.exit(1 if fails else 0)
