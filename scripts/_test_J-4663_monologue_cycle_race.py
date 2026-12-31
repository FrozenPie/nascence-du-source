"""
Proof for J-4663 / F-5271: the idle monologue (InnerMonologueNode) vs a human cycle in flight. Touches no live data
(no Du process, no data/ writes: the Phase 0 redirect shadow log is pointed at nowhere; stubbed cycle impl).

  [1] window: while a human cycle is computing, CONVERSATIONAL_REDIRECT=False (today) lets _should_think() return True
      once IDLE_SECS has passed since the human's message ARRIVED (last_human_ts is stamped at cycle start, not end).
      A human cycle longer than IDLE_SECS is therefore not vetoed. With the flag True the in-flight veto holds.
  [2] no mid-thought stop: inside _think() the only reference to interrupt_requested is the read-burst loop; nothing
      cancels or checks between the seed, the LLM call and the commit. The gate is at the START only.
  [3] shared write (J-4740): _think() marks state.symbol_readback through seed_part_symbol_readback_mark, which
      drops the mark while a cycle is in flight, so an overlapping thought cannot enter that cycle's PRIMED corpus.
  [4] list write: recent_inner_thoughts append+trim has no await between them (atomic on the event loop), and the
      reader (reflection_node) copies the list first; new_cycle() does not reset it.

  python scripts/_test_J-4663_monologue_cycle_race.py        # exit 0 = ALL OK
"""
from __future__ import annotations

import ast
import asyncio
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
from core import schema  # noqa: E402  (core BEFORE anything else)
from core.schema import CognitiveState  # noqa: E402
from core.orchestrator import Orchestrator  # noqa: E402
from nodes import inner_monologue_node as imn  # noqa: E402
from nodes.idle_thought.seed_part_symbol_readback_mark import seed_part_symbol_readback_mark  # noqa: E402

fails: list[str] = []


def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def make_node():
    m = imn.InnerMonologueNode.__new__(imn.InnerMonologueNode)
    m._last_thought_ts = 0.0
    m._current_gap = 0.0
    return m


async def scenario():
    imn._log_redirect_shadow = lambda row: None          # no data/ write
    o = Orchestrator(CognitiveState("T", "ax"), {})
    m = make_node()
    gate = asyncio.Event()
    probe = {}

    async def fake_impl(raw, input_type="human", founder_canon=True):
        o.state.new_cycle(raw, input_type, founder_canon)
        # the human message arrived imc.IDLE_SECS + 15 s ago and the cycle is still computing
        o.state.last_human_ts = time.time() - (imn.IDLE_SECS + 15)
        probe["in_flight"] = bool(o.state.cycle_in_flight)
        old = imn.CONVERSATIONAL_REDIRECT
        try:
            imn.CONVERSATIONAL_REDIRECT = False
            probe["flag_off"] = m._should_think(o.state)
            imn.CONVERSATIONAL_REDIRECT = True
            probe["flag_on"] = m._should_think(o.state)
        finally:
            imn.CONVERSATIONAL_REDIRECT = old
        # [3] a monologue thought completing now writes the shared per-cycle surface
        seed_part_symbol_readback_mark(o.state, "the knot now means a promise kept")
        from core.symbol_tracker import SymbolTracker
        probe["corpus"] = SymbolTracker._primed_corpus(o.state)
        # [4] list write while a cycle is in flight
        o.state.recent_inner_thoughts.append({"ts": 1.0, "thought": "idle", "about": "x"})
        await gate.wait()
        return "reply"

    o._run_cycle_impl = fake_impl
    task = asyncio.create_task(o.run_cycle("hello", input_type="human"))
    await asyncio.sleep(0.05)
    gate.set()
    await task
    return o, probe


def main():
    o, probe = asyncio.run(scenario())
    check(probe["in_flight"] is True, "[1] cycle_in_flight is True while the human cycle runs")
    check(probe["flag_off"] is True,
          "[1] REDIRECT off: _should_think() is True mid human cycle once IDLE_SECS passed since arrival (the race window)")
    check(probe["flag_on"] is False, "[1] REDIRECT on: the in-flight veto holds mid human cycle")

    src = (ROOT / "nodes" / "inner_monologue_node.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    think = next(n for c in ast.walk(tree) if isinstance(c, ast.ClassDef) and c.name == "InnerMonologueNode"
                 for n in c.body if isinstance(n, ast.AsyncFunctionDef) and n.name == "_think")
    seg = ast.get_source_segment(src, think)
    refs = seg.count("interrupt_requested")
    check(refs == 1 and "cycle_in_flight" not in seg and "_redirect_veto" not in seg and seg.count("CancelledError") == 1,
          f"[2] _think() has {refs} interrupt_requested reference (read-burst loop only), no cycle_in_flight; its one CancelledError is a re-raise around _essay_lesson, not an interrupt hook")
    check("_mark(state, _sm)" in seg and "state.symbol_readback =" not in seg,
          "[3] _think() marks state.symbol_readback only through the guarded helper")
    check("the knot now means a promise kept" not in probe["corpus"],
          "[3] a mark made mid cycle stays out of that cycle's PRIMED corpus")
    s1 = CognitiveState("T", "ax")
    seed_part_symbol_readback_mark(s1, "alone")
    check(s1.symbol_readback == "alone", "[3] with no cycle in flight the mark is set as before")
    s2 = CognitiveState("T", "ax")
    s2.symbol_readback = "stale"
    s2.new_cycle("next", "human", True)
    check(s2.symbol_readback is None, "[3] new_cycle() clears it, but only at the NEXT cycle's start")

    lines = src.splitlines()
    ai = next(k for k, l in enumerate(lines) if "state.recent_inner_thoughts.append({" in l)
    block = chr(10).join(lines[ai:ai + 4])
    check("await" not in block and "KEEP_RECENT" in block,
          "[4] append and trim are adjacent with no await between them")
    s3 = CognitiveState("T", "ax")
    s3.recent_inner_thoughts.append({"ts": 1, "thought": "t", "about": "a"})
    s3.new_cycle("x", "human", True)
    check(len(s3.recent_inner_thoughts) == 1, "[4] new_cycle() does not reset recent_inner_thoughts")

    print("ALL OK" if not fails else f"{len(fails)} FAILED")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
