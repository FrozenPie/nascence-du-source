"""J-5799: the three memory readers run off the asyncio loop. All readers stubbed: no model, no store, no writes."""
import asyncio, sys, threading, types
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import curiosity_flow as cf, orchestrator as orch_mod, pre_affect_offload as pao

seen = {}
def check(ok, name):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        sys.exit(1)

async def main():
    main_thread = threading.get_ident()
    def scan(text, self_echo=None):
        seen["scan"] = threading.get_ident()
        if self_echo is not None:
            self_echo["excluded"] = []
        return ("best", text)
    orch_mod.memory_store.emotional_prior_best = scan
    got = []
    fake = types.SimpleNamespace(state=types.SimpleNamespace(raw_input="hello"),
                                 _pre_affect_self_echo_ctx=lambda: {"mode": "idle"},
                                 _emotional_pre_retrieval=got.append)
    await pao.pre_retrieval(fake)
    echo, best, error = got[0]
    check(seen["scan"] != main_thread and best == ("best", "hello") and error is None, "pre-affect scan off the loop")
    check(echo == {"mode": "idle", "excluded": []}, "self_echo dict filled from the thread")

    calls = []
    cf.live = lambda: True
    cf.last_cycle = lambda: (calls.append(threading.get_ident()), {"ts": 1.0, "content": "x"})[1]
    await cf.prefetch_last_cycle()
    check(cf.take_last_cycle()["ts"] == 1.0 and len(calls) == 1 and calls[0] != main_thread, "last_cycle read off the loop, once")
    cf.take_last_cycle()
    check(len(calls) == 2 and calls[1] == main_thread, "prefetched value is used only once")

asyncio.run(main())
