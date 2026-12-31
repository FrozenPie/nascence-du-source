"""Hazard 2 of InnerMonologueNode._think: a model-written thought stored as origin=system_note.

The node module is NOT imported (it pulls the model client and the stores). `_tick_copy` below is a
faithful COPY of the smallest slice of `_think` that carries the defect, with the source lines cited
(working tree of 2026-12-02). The `_flow_*` wrappers it calls are the REAL source, lifted with ast into a
stand-in class (the tests/test_flow_1A.py pattern). Switch reads go to a temp file; nothing under data/
is opened and no model is called.

History: until J-5396 (F-6342) the per-attempt reset ran only under the deed_once switch, and the off-switch
test here asserted the wrong outcome (origin=system_note for his own second-attempt words). J-5396 made the
reset in `_flow_attempt_reset` unconditional; the tests below now assert the right outcome with the switch
off and on, and the source anchor checks that the reset sits before the switch read.
"""
import ast
import json
import logging
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
IM = ROOT / "nodes" / "inner_monologue_node.py"
SRC = IM.read_text(encoding="utf-8")
LINES = SRC.splitlines()
TREE = ast.parse(SRC)
RUMINATION_SIM = 0.82          # nodes/inner_monologue_node.py:169

FLOW_METHODS = ("_flow_on", "_flow_attempt_reset", "_flow_deed_fired")


def _cls():
    return next(n for n in TREE.body if isinstance(n, ast.ClassDef) and n.name == "InnerMonologueNode")


def _method(name):
    return next(n for n in _cls().body
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name)


def _text(node):
    start = min([node.lineno] + [d.lineno for d in node.decorator_list])
    return "\n".join(LINES[start - 1:node.end_lineno])


@pytest.fixture
def switches(tmp_path, monkeypatch):
    import os
    from core import flow_switch
    for k in list(os.environ):
        if k.startswith("NASCENCE_FLOW_"):
            monkeypatch.delenv(k)
    f = tmp_path / "flow_switches.json"
    monkeypatch.setattr(flow_switch, "_SWITCH_F", f)
    flow_switch._reset_cache()

    def _set(**names):
        f.write_text(json.dumps(names), encoding="utf-8")
        flow_switch._reset_cache()
    yield _set
    flow_switch._reset_cache()


@pytest.fixture
def node():
    body = "\n\n".join(_text(_method(m)) for m in FLOW_METHODS)
    ns = {"logger": logging.getLogger("test.hazard2"), "re": re}
    exec("class Stand:\n" + body + "\n", ns)
    o = ns["Stand"]()
    o._moment_source, o._system_note = None, False
    return o


class _State:
    cycle_id = "cyc-hazard2"


CANNED = "I asked the library for a book about tides, and it answered: 'X' by Y lies on my desk now, unopened."


def _tick_copy(o, model_thoughts, sims):
    """COPY of the _think slice (not the function itself). Returns (stored_text, stored_origin, model_calls)."""
    o._system_note = False                                   # 4066: the reset before the loop
    calls = 0
    thought = ""
    for attempt in range(2):                                 # 4531
        o._flow_attempt_reset(attempt)                       # 4532 (real wrapper; clears the flag on every retry, J-5396)
        thought = model_thoughts[attempt]; calls += 1        # 4570-4582: the model's own words
        if "ask the library" in thought.lower():             # 5533-5547: the library latch fires on his words
            thought = CANNED                                 # 5550: the system sentence replaces the thought
            o._system_note = True                            # 5553 (same at 5498 and 5850)
            o._moment_source = "reading"                     # 5554
        sim = sims[attempt]                                  # 5853-5854
        if o._flow_deed_fired(set(), [], _State()):          # 5866 (real wrapper)
            break
        if sim < RUMINATION_SIM:                             # 5867-5869
            break
        # 5870-5877: attempt 0 repeats -> wander and regenerate; nothing here touches _system_note
    origin = "system_note" if getattr(o, "_system_note", False) else "inner_thought"   # 6279
    return thought, origin, calls


HIS_ASK = "I want to ask the library for something on the tides."
HIS_NEXT = "The weed line on the shingle is where the last high water stopped; I had not looked at it as a record."


def test_off_retry_thought_is_filed_as_his_own(switches, node):
    """J-5396 fix (deed_once off, the pre-factory-flow path). Attempt 0: his ask fires the latch, the canned
    sentence scores as a repeat (two library asks close together read alike). Attempt 1 is a fresh thought in
    his own words, no latch. Before the fix it was stored under origin=system_note, which
    core.memory.store.NON_THOUGHT_ORIGINS keeps out of every recall path; now it is inner_thought."""
    switches()                                               # no switch on
    text, origin, calls = _tick_copy(node, [HIS_ASK, HIS_NEXT], sims=[0.90, 0.30])
    assert calls == 2
    assert text == HIS_NEXT                                  # his own words
    assert origin == "inner_thought"


def test_off_latch_on_the_retry_is_still_a_system_note(switches, node):
    """The reset runs at the top of the attempt, before the latches: a latch that fires on attempt 1 sets the
    flag again and the canned sentence is stored as system_note."""
    switches()
    text, origin, calls = _tick_copy(node, ["A plain repeat.", HIS_ASK], sims=[0.90, 0.30])
    assert calls == 2
    assert (text, origin) == (CANNED, "system_note")


def test_off_latch_on_attempt_zero_without_retry_is_kept(switches, node):
    """No retry, no reset: a canned sentence that is not a repeat is stored as system_note, as before."""
    switches()
    text, origin, calls = _tick_copy(node, [HIS_ASK, HIS_NEXT], sims=[0.30, 0.30])
    assert calls == 1
    assert (text, origin) == (CANNED, "system_note")


def test_off_reset_clears_a_stale_flag(switches, node):
    switches()
    node._flow_attempt_reset(0)
    node._system_note = True
    node._flow_attempt_reset(1)
    assert node._system_note is False


def test_on_deed_once_closes_it(switches, node):
    """The boot configuration (deed_once ON): a latch that set _system_note counts as a fired deed, so there is
    no second generation; the canned sentence is what is stored, correctly, as system_note."""
    switches(deed_once=True)
    text, origin, calls = _tick_copy(node, [HIS_ASK, HIS_NEXT], sims=[0.90, 0.30])
    assert calls == 1
    assert text == CANNED and origin == "system_note"


def test_on_reset_also_clears_a_stale_flag(switches, node):
    """Second guard under deed_once: even if a retry did run, attempt 1 starts with the flag cleared."""
    switches(deed_once=True)
    node._flow_attempt_reset(0)
    node._system_note = True
    node._flow_attempt_reset(1)
    assert node._system_note is False


def test_no_latch_no_leak(switches, node):
    switches()
    text, origin, _ = _tick_copy(node, ["A plain repeat.", HIS_NEXT], sims=[0.90, 0.30])
    assert (text, origin) == (HIS_NEXT, "inner_thought")


def test_source_anchor_the_copy_still_matches():
    """The copy above is only honest while _think has this shape: one reset before the retry loop, the
    per-attempt reset done by the _flow_attempt_reset call that opens the loop body (not by a block inside
    _think), three latch sets inside the loop, and the store reading the flag."""
    think = _method("_think")
    loop = next(n for n in ast.walk(think) if isinstance(n, ast.For)
                and isinstance(n.iter, ast.Call) and getattr(n.iter.func, "id", "") == "range"
                and getattr(n.target, "id", "") == "attempt")

    def _sets(root, value):
        return [n.lineno for n in ast.walk(root) if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Attribute) and t.attr == "_system_note" for t in n.targets)
                and isinstance(n.value, ast.Constant) and n.value.value is value]
    resets_all, resets_in_loop = _sets(think, False), _sets(loop, False)
    assert len(resets_all) == 1 and resets_all[0] < loop.lineno
    assert resets_in_loop == []                              # _think is frozen: the reset lives in the helper
    first = loop.body[0]                                     # the helper call is the first statement of the loop
    assert (isinstance(first, ast.Expr) and isinstance(first.value, ast.Call)
            and getattr(first.value.func, "attr", "") == "_flow_attempt_reset")
    assert len(_sets(loop, True)) == 3
    seg = "\n".join(LINES[loop.end_lineno:think.end_lineno])
    assert 'origin     = ("system_note" if getattr(self, "_system_note", False) else "inner_thought")' in seg


def test_source_anchor_the_reset_is_not_behind_the_switch():
    """J-5396: inside _flow_attempt_reset the _system_note reset comes before the deed_once read, under an
    `attempt > 0` test and nothing else."""
    fn = _method("_flow_attempt_reset")
    resets = [n for n in ast.walk(fn) if isinstance(n, ast.Assign)
              and any(isinstance(t, ast.Attribute) and t.attr == "_system_note" for t in n.targets)]
    switch_reads = [n.lineno for n in ast.walk(fn) if isinstance(n, ast.Call)
                    and getattr(n.func, "attr", "") == "_flow_on"]
    assert len(resets) == 1 and len(switch_reads) == 1
    assert resets[0].lineno < switch_reads[0]
    guard = next(n for n in ast.walk(fn) if isinstance(n, ast.If) and resets[0] in n.body)
    assert ast.unparse(guard.test) == "attempt > 0"
