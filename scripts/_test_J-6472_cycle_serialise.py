"""
Proof for J-6472 (F-7705): run_cycle is serialised. A human turn waits for the running cycle instead of resetting
CognitiveState under it, a non-human cycle is still refused, and no human turn is dropped. RESTART-GATED code.
No model, no live data: _run_cycle_impl is a stub and the data dir is a temp dir.

  [0] isolation: core is imported from this tree.
  [1] gate alone (no Orchestrator): claim, refuse, FIFO hand-over, cancel while waiting, backstop.
  [2] internal cycle running + a human turn: the human turn does not start until the internal one has finished.
  [3] a non-human cycle is refused while a human cycle runs, and while a human turn is waiting.
  [4] three human turns at once (REPL, composer, ear): all answered, in arrival order, never two inside at once.
  [5] the running cycle raises: the waiting human turn still runs; guard and gate end clear.
  [6] a waiting human turn is cancelled: it leaves the line; the gate is not left stuck.
  [7] backstop: with a short NASCENCE_CYCLE_WAIT_S a human turn runs anyway, and the earlier finisher no longer
      clears _cycle_active under the cycle still running (the old line-507 fault).
  [8] kill switch NASCENCE_CYCLE_SERIALISE=0: the old overlap.
  [9] the lock is not a new block in the frozen _run_cycle_impl.

  python scripts/_test_J-6472_cycle_serialise.py        # exit 0 = ALL OK
"""
from __future__ import annotations

import ast
import asyncio
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
import core  # noqa: E402  (core BEFORE any lab env)

assert Path(core.__file__).resolve().is_relative_to(ROOT), f"core loaded from {core.__file__}, not {ROOT}"
from core.schema import CognitiveState  # noqa: E402
from core.orchestrator import Orchestrator  # noqa: E402
from core import cycle_serialise as cs  # noqa: E402
from core import live_clock  # noqa: E402,F401  (imported lazily by ClimateEngine; load it so it is redirected)
from scripts._test_isolation import redirect_data_dir  # noqa: E402

fails: list[str] = []


def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


os.environ.pop("NASCENCE_CYCLE_SERIALISE", None)
os.environ.pop("NASCENCE_CYCLE_WAIT_S", None)
tmp = Path(tempfile.mkdtemp(prefix="j6472_"))
redirect_data_dir(tmp)
check(Path(cs.__file__).resolve().is_relative_to(ROOT), "[0] core.cycle_serialise is this tree's")
check(cs.enabled() and cs.wait_deadline_s() == cs.DEFAULT_WAIT_S, "[0] default: serialising on, wait backstop 900 s")


class Rig:
    """An Orchestrator whose _run_cycle_impl is a stub that records when each cycle is inside, and can be held."""

    def __init__(self):
        self.o = Orchestrator(CognitiveState("T", "ax"), {})
        self.events: list[tuple[str, str]] = []
        self.inside = 0
        self.max_inside = 0
        self.gates: dict[str, asyncio.Event] = {}
        self.boom: set[str] = set()
        self.o._run_cycle_impl = self.impl

    def hold(self, raw: str) -> asyncio.Event:
        self.gates[raw] = asyncio.Event()
        return self.gates[raw]

    async def impl(self, raw, input_type="human", founder_canon=True):
        self.o.state.new_cycle(raw, input_type, founder_canon)
        self.inside += 1
        self.max_inside = max(self.max_inside, self.inside)
        self.events.append(("start", raw))
        try:
            if raw in self.gates:
                await self.gates[raw].wait()
            else:
                await asyncio.sleep(0.01)
            if raw in self.boom:
                raise RuntimeError("boom")
            # what F-7705 broke: the state this cycle set up must still be its own when it finishes
            self.events.append(("own_state" if self.o.state.raw_input == raw else "STATE_CLOBBERED", raw))
            return f"reply:{raw}"
        finally:
            self.inside -= 1
            self.events.append(("end", raw))

    def idle(self) -> bool:
        g = cs.gate_for(self.o)
        return (not g.busy and g.waiting() == 0 and self.o._cycle_active is False
                and getattr(self.o, "_cycles_in_flight", -1) == 0 and self.o.state.cycle_in_flight is False)


async def gate_alone():
    g = cs.CycleGate()
    check(g.try_enter() is True and g.busy, "[1] an idle gate lets a non-human cycle in")
    check(g.try_enter() is False and g.refused_cycles == 1, "[1] a second non-human cycle is refused")
    order = []

    async def human(name):
        owned = await g.enter_waiting(5.0)
        order.append((name, owned))
        await asyncio.sleep(0)
        g.leave()

    a = asyncio.ensure_future(human("a"))
    b = asyncio.ensure_future(human("b"))
    await asyncio.sleep(0.02)
    check(order == [] and g.waiting() == 2, "[1] two human turns wait while the gate is held")
    check(g.try_enter() is False, "[1] a non-human cycle is refused while human turns wait")
    g.leave()
    check(g.busy is True, "[1] leave() hands the gate straight to the first waiter (never open in between)")
    await asyncio.gather(a, b)
    check(order == [("a", True), ("b", True)] and not g.busy, "[1] waiters run in arrival order; gate open at the end")

    g.busy = True
    c = asyncio.ensure_future(g.enter_waiting(5.0))
    await asyncio.sleep(0.01)
    c.cancel()
    await asyncio.gather(c, return_exceptions=True)
    check(g.waiting() == 0 and g.busy, "[1] a cancelled waiter leaves the line and does not take the gate")
    g.leave()
    check(not g.busy, "[1] gate opens after the holder leaves with only a cancelled waiter behind it")

    g.busy = True
    owned = await g.enter_waiting(0.05)
    check(owned is False and g.forced_turns == 1 and g.busy and g.waiting() == 0,
          "[1] backstop: after the deadline the turn is told it does not hold the gate")


async def scenario():
    await gate_alone()

    # [2] internal running, human arrives
    r = Rig()
    g_int = r.hold("inner question")
    t_int = asyncio.ensure_future(r.o.run_cycle("inner question", input_type="internal"))
    await asyncio.sleep(0.02)
    t_hum = asyncio.ensure_future(r.o.run_cycle("hello Du", input_type="human"))
    await asyncio.sleep(0.05)
    check(r.events == [("start", "inner question")] and not t_hum.done(),
          "[2] the human turn has not started while the internal cycle runs")
    check(r.o.state.raw_input == "inner question" and r.o.state.input_type == "internal",
          "[2] CognitiveState still belongs to the running internal cycle (no new_cycle under it)")
    check(r.o._cycle_active is True and cs.gate_for(r.o).waiting() == 1, "[2] guard up; one human turn waiting")
    # [3a] refused while a human turn is waiting
    check(await r.o.run_cycle("another inner", input_type="internal") is None,
          "[3] a non-human cycle is refused while a cycle runs and a human turn waits")
    g_int.set()
    res = await asyncio.gather(t_int, t_hum)
    check(res == ["reply:inner question", "reply:hello Du"], "[2] both cycles returned their own reply")
    check(r.events == [("start", "inner question"), ("own_state", "inner question"), ("end", "inner question"),
                       ("start", "hello Du"), ("own_state", "hello Du"), ("end", "hello Du")],
          "[2] the two cycles did not interleave: internal start..end, then human start..end")
    check(r.max_inside == 1 and r.idle(), "[2] never two cycles inside; guard, counter and gate clear afterwards")

    # [3b] refused while a human cycle runs
    r = Rig()
    g_h = r.hold("hi")
    t_h = asyncio.ensure_future(r.o.run_cycle("hi", input_type="human"))
    await asyncio.sleep(0.02)
    r.o.state.interrupt_requested = True
    check(await r.o.run_cycle("inner", input_type="internal") is None and r.o.state.interrupt_requested is False,
          "[3] a non-human cycle is refused while a human cycle runs (and its interrupt claim is released, as before)")
    g_h.set()
    await t_h
    check(("start", "inner") not in r.events and r.idle(), "[3] the refused cycle never ran")
    check(await r.o.run_cycle("inner later", input_type="internal") == "reply:inner later",
          "[3] an internal cycle runs normally once nothing is in flight")

    # [4] three human turns at once
    r = Rig()
    g1 = r.hold("typed")
    tasks = [asyncio.ensure_future(r.o.run_cycle(x, input_type="human")) for x in ("typed", "composed", "heard")]
    await asyncio.sleep(0.05)
    check([e for e in r.events if e[0] == "start"] == [("start", "typed")] and cs.gate_for(r.o).waiting() == 2,
          "[4] three human turns arrive together: one runs, two wait")
    g1.set()
    res = await asyncio.gather(*tasks)
    check(res == ["reply:typed", "reply:composed", "reply:heard"], "[4] no human turn was dropped")
    check([e[1] for e in r.events if e[0] == "start"] == ["typed", "composed", "heard"] and r.max_inside == 1
          and not any(e[0] == "STATE_CLOBBERED" for e in r.events) and r.idle(),
          "[4] they ran in arrival order, one at a time, each finishing on its own state")
    check(cs.gate_for(r.o).waited_turns == 2 and cs.gate_for(r.o).forced_turns == 0, "[4] counters: 2 waited, 0 forced")

    # [5] the running cycle raises
    r = Rig()
    gb = r.hold("bad")
    r.boom.add("bad")
    tb = asyncio.ensure_future(r.o.run_cycle("bad", input_type="internal"))
    await asyncio.sleep(0.02)
    th = asyncio.ensure_future(r.o.run_cycle("still here?", input_type="human"))
    await asyncio.sleep(0.02)
    gb.set()
    out = await asyncio.gather(tb, th, return_exceptions=True)
    check(isinstance(out[0], RuntimeError) and out[1] == "reply:still here?" and r.idle(),
          "[5] the running cycle raised; the waiting human turn still ran; all clear after")

    # [6] a waiting human turn is cancelled
    r = Rig()
    gi = r.hold("inner")
    ti = asyncio.ensure_future(r.o.run_cycle("inner", input_type="internal"))
    await asyncio.sleep(0.02)
    tc = asyncio.ensure_future(r.o.run_cycle("never mind", input_type="human"))
    await asyncio.sleep(0.02)
    tc.cancel()
    await asyncio.gather(tc, return_exceptions=True)
    check(tc.cancelled() and cs.gate_for(r.o).waiting() == 0 and ("start", "never mind") not in r.events,
          "[6] a cancelled waiting turn left the line without running")
    gi.set()
    await ti
    check(r.idle() and await r.o.run_cycle("next", input_type="human") == "reply:next" and r.idle(),
          "[6] the gate is not stuck: the next human turn runs")

    # [7] backstop
    os.environ["NASCENCE_CYCLE_WAIT_S"] = "0.05"
    r = Rig()
    gs = r.hold("stuck inner")
    ts = asyncio.ensure_future(r.o.run_cycle("stuck inner", input_type="internal"))
    await asyncio.sleep(0.02)
    check(await r.o.run_cycle("are you there", input_type="human") == "reply:are you there",
          "[7] backstop: a human turn behind a stuck cycle runs after the deadline instead of being lost")
    check(r.o._cycle_active is True and r.o._cycles_in_flight == 1 and r.o.state.cycle_in_flight is True,
          "[7] the human cycle ending first did NOT clear _cycle_active under the cycle still running")
    check(await r.o.run_cycle("inner 2", input_type="internal") is None,
          "[7] so a non-human cycle is still refused while the stuck one runs")
    check(cs.gate_for(r.o).forced_turns == 1, "[7] the forced turn is counted")
    gs.set()
    await ts
    check(r.idle(), "[7] all clear once the stuck cycle ends")
    os.environ.pop("NASCENCE_CYCLE_WAIT_S", None)

    # [8] kill switch
    os.environ["NASCENCE_CYCLE_SERIALISE"] = "0"
    r = Rig()
    gk = r.hold("inner")
    tk = asyncio.ensure_future(r.o.run_cycle("inner", input_type="internal"))
    await asyncio.sleep(0.02)
    check(await r.o.run_cycle("hi", input_type="human") == "reply:hi" and r.max_inside == 2,
          "[8] kill switch: the human turn overlaps at once (old behaviour)")
    check(await r.o.run_cycle("inner 2", input_type="internal") is None, "[8] kill switch: non-human still refused")
    gk.set()
    await tk
    check(r.o._cycle_active is False and r.o._cycles_in_flight == 0, "[8] kill switch: guard and counter clear after")
    os.environ.pop("NASCENCE_CYCLE_SERIALISE", None)


asyncio.run(scenario())

# [9] not a new block in the frozen function
tree = ast.parse((ROOT / "core" / "orchestrator.py").read_text(encoding="utf-8"))
seg = {}
for node in ast.walk(tree):
    if isinstance(node, ast.AsyncFunctionDef) and node.name in ("run_cycle", "_run_cycle_impl"):
        seg[node.name] = ast.unparse(node)
check("cycle_serialise" in seg["run_cycle"] and "cycle_serialise" not in seg["_run_cycle_impl"]
      and "_cs." not in seg["_run_cycle_impl"], "[9] the gate is called from run_cycle only; _run_cycle_impl is untouched")

check(all(str(p).startswith(str(tmp)) for p in tmp.rglob("*")), "nothing written outside the temp dir")

print("\nALL OK" if not fails else f"\n{len(fails)} FAILED")
sys.exit(1 if fails else 0)
