"""J-6491 / F-7717 offline test: the two neighbours of the run_cycle gate (core/cycle_serialise.py, J-6472).

  [A] the errand note belongs to its own human turn. Two errand turns queue at the gate; each cycle must read its
      own "Already done" line (in the cycle's task, in a child task and in a to_thread call), and one turn's clean-up
      must not wipe the other's note. Also: the same words typed twice, and a turn with no errand beside one with.
  [B] the ignition holds the gate across its Curiosity call. A human turn that arrives during the call waits, never
      runs beside it, and the ignition's own internal cycle is then not started. With nobody waiting the internal
      cycle still runs. A Curiosity call that raises gives the gate back. Kill switch off = asks before and after.

No model, no network, no live store: _run_cycle_impl and the Curiosity node are stubs, errand_hand.handle and
errand_hand.remember are replaced, the data dir is redirected to a temp dir. _human_turn is taken from
scripts/run_nascence.py by source (importing that module starts logging to the live log).

  python scripts/_test_J-6491_note_and_ignition_gate.py        # exit 0 = ALL OK
"""
from __future__ import annotations

import ast
import asyncio
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
import core  # noqa: E402  (core BEFORE any lab env)

assert Path(core.__file__).resolve().is_relative_to(ROOT), f"core loaded from {core.__file__}, not {ROOT}"
from core.schema import CognitiveState  # noqa: E402
from core.orchestrator import Orchestrator  # noqa: E402
from core import cycle_serialise as cs  # noqa: E402
from core import errand_hand as eh  # noqa: E402
from core import live_clock  # noqa: E402,F401
from core import curiosity_prefire, satisfaction, world_displacement  # noqa: E402
from nodes.idle_thought import seed_part_lingering_question  # noqa: E402
from scripts._test_isolation import redirect_data_dir  # noqa: E402

fails: list[str] = []


def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


os.environ.pop("NASCENCE_CYCLE_SERIALISE", None)
os.environ.pop("NASCENCE_CYCLE_WAIT_S", None)
tmp = Path(tempfile.mkdtemp(prefix="j6491_"))
redirect_data_dir(tmp)
for mod in (cs, eh):
    check(Path(mod.__file__).resolve().is_relative_to(ROOT), f"[0] {mod.__name__} is this tree's")

# nothing below may write or call out
remembered: list[tuple[str, str]] = []
eh.remember = lambda message, result: remembered.append((message, result.deed))
eh.DU_DIR = tmp / "bossy"
world_displacement.choose = lambda qs, **k: qs[0]
curiosity_prefire.shadow_spawn = lambda *a, **k: False
seed_part_lingering_question.mark_cycled = lambda q: None
satisfaction.record_new_caller = lambda *a, **k: None

# _human_turn, by source
_src = (ROOT / "scripts" / "run_nascence.py").read_text(encoding="utf-8")
_fn = next(n for n in ast.parse(_src).body if isinstance(n, ast.AsyncFunctionDef) and n.name == "_human_turn")
_ns: dict = {"asyncio": asyncio, "print": lambda *a, **k: None}
exec(compile(ast.Module(body=[_fn], type_ignores=[]), "run_nascence._human_turn", "exec"), _ns)
_human_turn = _ns["_human_turn"]


def deed_for(text: str, n: int) -> str:
    return f"I did job {n} for: {text}"


class Rig:
    """An Orchestrator whose _run_cycle_impl is a stub that records what the reply prompts would be shown."""

    def __init__(self):
        self.o = Orchestrator(CognitiveState("T", "ax"), {})
        self.o.climate = SimpleNamespace(log_deferred=lambda dim: self.events.append(("deferred", dim)))
        self.events: list[tuple] = []
        self.lines: list[tuple[str, str, str, str]] = []
        self.inside = 0
        self.max_inside = 0
        self.gates: dict[str, asyncio.Event] = {}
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
            st = self.o.state
            here = eh.prompt_line(st)

            async def child():
                return eh.prompt_line(st)

            in_child = await asyncio.ensure_future(child())
            in_thread = await asyncio.to_thread(eh.prompt_line, st)
            self.lines.append((raw, here, in_child, in_thread))
            return f"reply:{raw}"
        finally:
            self.inside -= 1
            self.events.append(("end", raw))


def errands(table: dict):
    """handle(text) -> the next Result for that text (None = the hand has nothing to do with it)."""
    seen: dict[str, int] = {}

    def handle(text):
        seen[text] = seen.get(text, 0) + 1
        if not table.get(text):
            return None
        return eh.Result(line=f"done {text}", deed=deed_for(text, seen[text]))
    return handle


async def part_a():
    # [A1] two errand turns queue behind a running cycle; each reads its own note
    r = Rig()
    eh.handle = errands({"water the fern": True, "feed the cat": True})
    g = r.hold("busy")
    t0 = asyncio.ensure_future(r.o.run_cycle("busy", input_type="internal"))
    await asyncio.sleep(0.02)
    ta = asyncio.ensure_future(_human_turn(r.o, "water the fern"))
    await asyncio.sleep(0.05)
    tb = asyncio.ensure_future(_human_turn(r.o, "feed the cat"))
    await asyncio.sleep(0.05)
    check(cs.gate_for(r.o).waiting() == 2, "[A1] two errand turns wait at the gate behind the running cycle")
    g.set()
    ra, rb, _ = await asyncio.gather(ta, tb, t0)
    got = {raw: (a, b, c) for raw, a, b, c in r.lines}
    for text in ("water the fern", "feed the cat"):
        want = deed_for(text, 1)
        check(all(want in x for x in got.get(text, ("", "", ""))),
              f"[A1] '{text}': its own deed reaches the reply prompt (cycle task, child task, to_thread)")
    check("feed the cat" not in got["water the fern"][0] and "water the fern" not in got["feed the cat"][0],
          "[A1] neither turn sees the other's deed")
    check(ra == ("done water the fern", "reply:water the fern") and rb == ("done feed the cat", "reply:feed the cat"),
          "[A1] both turns return the hand's line and my reply")
    check(got["busy"] == ("", "", ""), "[A1] the internal cycle sees no note")
    check(remembered == [("water the fern", deed_for("water the fern", 1)), ("feed the cat", deed_for("feed the cat", 1))],
          "[A1] each deed is remembered once, in order")
    check(r.max_inside == 1, "[A1] never two cycles inside at once")
    check(eh.prompt_line(SimpleNamespace(input_type="human", raw_input="feed the cat")) == "",
          "[A1] after the turns no note is left for anyone else")

    # [A2] the same words twice: each turn gets ITS deed, not the other one's
    r = Rig()
    remembered.clear()
    eh.handle = errands({"add milk": True})
    g = r.hold("busy")
    t0 = asyncio.ensure_future(r.o.run_cycle("busy", input_type="internal"))
    await asyncio.sleep(0.02)
    t1 = asyncio.ensure_future(_human_turn(r.o, "add milk"))
    await asyncio.sleep(0.05)
    t2 = asyncio.ensure_future(_human_turn(r.o, "add milk"))
    await asyncio.sleep(0.05)
    g.set()
    await asyncio.gather(t1, t2, t0)
    milk = [a for raw, a, _, _ in r.lines if raw == "add milk"]
    check(len(milk) == 2 and deed_for("add milk", 1) in milk[0] and deed_for("add milk", 2) in milk[1]
          and deed_for("add milk", 2) not in milk[0], "[A2] same words twice: first cycle reads deed 1, second deed 2")

    # [A3] a turn with no errand queued beside a turn with one, same words (a plain turn must not borrow a note)
    r = Rig()
    table = {"lights on": True}
    eh.handle = errands(table)
    g = r.hold("busy")
    t0 = asyncio.ensure_future(r.o.run_cycle("busy", input_type="internal"))
    await asyncio.sleep(0.02)
    t1 = asyncio.ensure_future(_human_turn(r.o, "lights on"))
    await asyncio.sleep(0.05)
    t2 = asyncio.ensure_future(r.o.run_cycle("lights on", input_type="human"))   # e.g. heard, not typed: no hand
    await asyncio.sleep(0.05)
    g.set()
    await asyncio.gather(t1, t2, t0)
    lo = [a for raw, a, _, _ in r.lines if raw == "lights on"]
    check(len(lo) == 2 and deed_for("lights on", 1) in lo[0] and lo[1] == "",
          "[A3] a plain human turn with the same words does not read the errand turn's note")

    # [A4] the REPL shape: turns awaited one after another in ONE task; nothing carries over
    r = Rig()
    eh.handle = errands({"lock the door": True})
    await _human_turn(r.o, "lock the door")
    table2 = errands({})
    eh.handle = table2
    await _human_turn(r.o, "lock the door")
    ld = [a for raw, a, _, _ in r.lines if raw == "lock the door"]
    check(len(ld) == 2 and deed_for("lock the door", 1) in ld[0] and ld[1] == "",
          "[A4] same task, next turn: the earlier turn's note is gone")


class Curiosity:
    def __init__(self, rig: Rig, questions, boom=False):
        self.rig, self.questions, self.boom = rig, questions, boom
        self.release = asyncio.Event()
        self.running = False
        self.overlap = False

    async def run(self, state):
        self.running = True
        try:
            await self.release.wait()
            if self.rig.inside:
                self.overlap = True
            if self.boom:
                raise RuntimeError("curiosity boom")
            state.background_curiosities = list(self.questions)
            return True
        finally:
            self.running = False


def rig_with_curiosity(questions, boom=False):
    r = Rig()
    cur = Curiosity(r, questions, boom)
    r.o.nodes = {"curiosity": cur}
    orig = r.impl

    async def impl(raw, input_type="human", founder_canon=True):
        if cur.running:
            cur.overlap = True
        return await orig(raw, input_type, founder_canon)
    r.o._run_cycle_impl = impl
    return r, cur


Q = "why does the tide turn back on itself"


async def part_b():
    eh.handle = errands({})
    # [B1] nobody arrives: the ignition's own cycle runs, and the gate is free afterwards
    r, cur = rig_with_curiosity([Q])
    ti = asyncio.ensure_future(r.o._on_dissonance_ignition("novelty", None))
    await asyncio.sleep(0.02)
    g = cs.gate_for(r.o)
    check(cur.running and g.busy and r.o._cycle_active is False, "[B1] the gate is held while Curiosity runs")
    cur.release.set()
    await ti
    check([e for e in r.events if e[0] == "start"] == [("start", Q)], "[B1] with nobody waiting the internal cycle runs")
    check(not g.busy and g.waiting() == 0 and r.o._cycle_active is False, "[B1] gate open afterwards")

    # [B2] a human turn arrives during the Curiosity call: it waits, runs after, and no internal cycle is started
    r, cur = rig_with_curiosity([Q])
    ti = asyncio.ensure_future(r.o._on_dissonance_ignition("novelty", None))
    await asyncio.sleep(0.02)
    th = asyncio.ensure_future(r.o.run_cycle("hello Du", input_type="human"))
    await asyncio.sleep(0.05)
    g = cs.gate_for(r.o)
    check(cur.running and g.waiting() == 1 and ("start", "hello Du") not in r.events,
          "[B2] the human turn waits while Curiosity runs (before: it started a cycle beside it)")
    refused_before = g.refused_cycles
    check(await r.o.run_cycle("another internal", input_type="internal") is None and g.refused_cycles == refused_before + 1,
          "[B2] another non-human cycle is refused meanwhile")
    cur.release.set()
    reply, _ = await asyncio.gather(th, ti)
    check(reply == "reply:hello Du", "[B2] the human turn is answered")
    check([e for e in r.events if e[0] == "start"] == [("start", "hello Du")],
          "[B2] the ignition's internal cycle is not started")
    check(("deferred", "novelty") in r.events, "[B2] the ignition leaves its deferred trace")
    check(not cur.overlap and r.max_inside == 1, "[B2] Curiosity and a cycle were never running together")
    check(not g.busy and g.waiting() == 0 and r.o._cycle_active is False and g.forced_turns == 0, "[B2] gate open afterwards")

    # [B3] a cycle is running when the ignition fires: deferred at once, Curiosity not called (as before)
    r, cur = rig_with_curiosity([Q])
    hold = r.hold("typed")
    th = asyncio.ensure_future(r.o.run_cycle("typed", input_type="human"))
    await asyncio.sleep(0.02)
    await r.o._on_dissonance_ignition("novelty", None)
    check(not cur.running and ("deferred", "novelty") in r.events, "[B3] ignition during a cycle is deferred, no Curiosity call")
    # ... and when a human turn is only WAITING (gate handed over, cycle not yet marked active)
    hold.set()
    await th
    check(not cs.gate_for(r.o).busy, "[B3] gate open after the human cycle")

    # [B4] Curiosity raises: the gate is given back, a waiting human turn still runs
    r, cur = rig_with_curiosity([Q], boom=True)
    ti = asyncio.ensure_future(r.o._on_dissonance_ignition("novelty", None))
    await asyncio.sleep(0.02)
    th = asyncio.ensure_future(r.o.run_cycle("still here", input_type="human"))
    await asyncio.sleep(0.02)
    cur.release.set()
    reply, _ = await asyncio.gather(th, ti)
    g = cs.gate_for(r.o)
    check(reply == "reply:still here" and not g.busy and g.waiting() == 0, "[B4] Curiosity raised: gate given back, human turn ran")
    r, cur = rig_with_curiosity([Q], boom=True)
    cur.release.set()
    await r.o._on_dissonance_ignition("novelty", None)
    check(not cs.gate_for(r.o).busy and r.events == [], "[B4] Curiosity raised with nobody waiting: gate open, no cycle")

    # [B5] no usable question: gate open, no cycle
    r, cur = rig_with_curiosity(["q1"])
    cur.release.set()
    await r.o._on_dissonance_ignition("novelty", None)
    check(not cs.gate_for(r.o).busy and r.events == [], "[B5] placeholder questions: no cycle, gate open")
    r = Rig()
    await r.o._on_dissonance_ignition("novelty", None)
    check(not cs.gate_for(r.o).busy and r.events == [], "[B5] no Curiosity node: gate open")

    # [B6] kill switch off: nothing is held, but the ignition still asks again after the call
    os.environ["NASCENCE_CYCLE_SERIALISE"] = "0"
    try:
        r, cur = rig_with_curiosity([Q])
        hold = r.hold("typed")
        ti = asyncio.ensure_future(r.o._on_dissonance_ignition("novelty", None))
        await asyncio.sleep(0.02)
        check(cur.running and not cs.gate_for(r.o).busy, "[B6] switch off: the gate is not held")
        th = asyncio.ensure_future(r.o.run_cycle("typed", input_type="human"))
        await asyncio.sleep(0.02)
        check(("start", "typed") in r.events, "[B6] switch off: the human turn starts at once (old overlap)")
        cur.release.set()
        await ti
        check(("start", Q) not in r.events and ("deferred", "novelty") in r.events,
              "[B6] switch off: asked again after the call, the internal cycle is not started")
        hold.set()
        await th
    finally:
        os.environ.pop("NASCENCE_CYCLE_SERIALISE", None)


asyncio.run(part_a())
asyncio.run(part_b())

# [C] structure: the frozen function is untouched; the ignition uses the helper; no await between release and run_cycle
tree = ast.parse((ROOT / "core" / "orchestrator.py").read_text(encoding="utf-8"))
seg = {n.name: n for n in ast.walk(tree) if isinstance(n, (ast.AsyncFunctionDef, ast.FunctionDef))}
ign_src = ast.unparse(seg["_on_dissonance_ignition"])
check("hold_for_ignition" in ign_src and "release_after_ignition" in ign_src, "[C] the ignition asks the gate before and after")
check("hold_for_ignition" not in ast.unparse(seg["_run_cycle_impl"]) and "errand" not in ast.unparse(seg["_run_cycle_impl"]),
      "[C] nothing added inside _run_cycle_impl")
awaits = [ast.unparse(n) for n in ast.walk(seg["_on_dissonance_ignition"]) if isinstance(n, ast.Await)]
check(len(awaits) == 2 and "curiosity" in awaits[0] + awaits[1] and any("run_cycle" in a for a in awaits),
      "[C] the ignition has exactly two awaits: the Curiosity call and run_cycle (none between release and run_cycle)")
check("_note_var" in (ROOT / "core" / "errand_hand.py").read_text(encoding="utf-8")
      and "global _note" not in (ROOT / "core" / "errand_hand.py").read_text(encoding="utf-8"),
      "[C] the errand note is no longer one module value")

print()
if fails:
    print(f"{len(fails)} FAILED")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("ALL OK")
