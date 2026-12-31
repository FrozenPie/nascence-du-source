"""core/creation_facts.py (J-5957): isolated empty db, no model calls, no live data. Run: python scripts/_test_J-5957_creation_facts.py"""
import asyncio
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import creation_facts, flow_switch  # noqa: E402  (import core BEFORE lab_env)
from core.memory import store  # noqa: E402
sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
import lab_env  # noqa: E402

assert Path(creation_facts.__file__).resolve().parents[1] == Path(__file__).resolve().parents[1], creation_facts.__file__

with lab_env.isolate(db="empty"):
    store._embed = lambda *_a, **_k: None
    flow_switch.on = lambda n: False
    creation_facts._CYCLE.update(id=None)
    creation_facts._OPEN.clear()
    a = store.store_fragment("off", origin="sound", context_stamp=False)
    with store._connect() as c:
        assert not c.execute("SELECT 1 FROM sqlite_master WHERE name='creation_facts'").fetchone(), "off must create nothing"

    flow_switch.on = lambda n: n == "creation_facts"
    b = store.store_fragment("no cycle yet", origin="inner_thought", context_stamp=False)
    r = creation_facts.read("fragment", b)
    assert r and r["cycle_id"] is None and r["cycle_basis"] == "none", r
    assert r["site"].endswith("<module>"), r["site"]

    creation_facts.note_cycle("cyc-1234")
    c1 = store.store_fragment("in cycle", origin="inner_thought", context_stamp=False)
    r = creation_facts.read("fragment", c1)
    assert r["cycle_id"] == "cyc-1234" and r["cycle_basis"] == "thread", r

    out = {}
    def other():
        out["fid"] = store.store_fragment("from another thread", origin="dream", context_stamp=False)
    t = threading.Thread(target=other, name="bg"); t.start(); t.join()
    r = creation_facts.read("fragment", out["fid"])
    assert r["cycle_id"] == "cyc-1234" and r["cycle_basis"] == "ambient" and r["thread"] == "bg", r

    # first write wins; a non-fragment kind works; unknown id reads None
    assert creation_facts.note("stand", "s1") and creation_facts.note("stand", "s1")
    assert creation_facts.read("stand", "s1")["cycle_id"] == "cyc-1234"
    assert creation_facts.read("fragment", "nope") is None
    # J-6156: a closed cycle is 'after', never 'thread'
    creation_facts.close_cycle()
    assert creation_facts.cycle_now() == ("cyc-1234", "after")
    d = store.store_fragment("after the cycle", origin="inner_thought", context_stamp=False)
    r = creation_facts.read("fragment", d)
    assert r["cycle_id"] == "cyc-1234" and r["cycle_basis"] == "after", r

    # J-6156: a task that was already running does not count as inside the cycle; one the cycle starts does
    async def scenario():
        seen, opened, asked = {}, asyncio.Event(), asyncio.Event()

        async def idle():
            await opened.wait()
            seen["idle"] = creation_facts.cycle_now()
            asked.set()

        async def child():
            return creation_facts.cycle_now()

        async def cycle(cid):
            creation_facts.note_cycle(cid)
            opened.set()
            await asked.wait()
            seen["own"] = creation_facts.cycle_now()
            seen["child"] = await asyncio.create_task(child())
            seen["to_thread"] = await asyncio.to_thread(creation_facts.cycle_now)
            late = asyncio.create_task(child())
            creation_facts.close_cycle()
            seen["late"] = await late

        bg = asyncio.create_task(idle())
        await asyncio.create_task(cycle("cyc-A"))
        await bg
        return seen

    s = asyncio.run(scenario())
    assert s["idle"] == ("cyc-A", "ambient"), s
    assert s["own"] == s["child"] == s["to_thread"] == ("cyc-A", "thread"), s
    assert s["late"] == ("cyc-A", "after"), s

    # overlapping cycles: each keeps its own id, and closing one leaves the other open
    async def overlap():
        seen, b_open, a_done = {}, asyncio.Event(), asyncio.Event()

        async def a():
            creation_facts.note_cycle("cyc-int")
            await b_open.wait()
            seen["a"] = creation_facts.cycle_now()
            creation_facts.close_cycle()
            a_done.set()

        async def b():
            creation_facts.note_cycle("cyc-human")
            b_open.set()
            await a_done.wait()
            seen["b"] = creation_facts.cycle_now()
            creation_facts.close_cycle()

        await asyncio.gather(a(), b())
        return seen

    s = asyncio.run(overlap())
    assert s == {"a": ("cyc-int", "thread"), "b": ("cyc-human", "thread")}, s
    assert not creation_facts._OPEN
    creation_facts.note_cycle("cyc-1234")

    # fail-open: a broken connection never raises
    real = store._connect
    store._connect = lambda: (_ for _ in ()).throw(RuntimeError("down"))
    assert creation_facts.note("stand", "s2") is False
    store._connect = real
    # recall columns untouched
    with store._connect() as c:
        cols = [x[1] for x in c.execute("PRAGMA table_info(memory_fragments)")]
    assert "cycle_id" not in cols
print("OK J-5957 creation_facts")
