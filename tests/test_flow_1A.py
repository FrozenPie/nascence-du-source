"""Factory flow Wave 1, lane 1A: the call lines in nodes/inner_monologue_node.py.

The node module is NOT imported (it pulls the model client and the stores). The tests read its source
with ast, and run the small `_flow_*` wrapper methods in a stand-in class built from their own source text.
Every switch read goes to a temp file; nothing under data/ is opened.
"""
import ast
import asyncio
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

FLOW_METHODS = ("_flow_on", "_flow_cut", "_flow_seed_gate", "_flow_after_bind", "_flow_attempt_reset",
                "_flow_deed_fired", "_flow_look_expected")


def _cls():
    return next(n for n in TREE.body if isinstance(n, ast.ClassDef) and n.name == "InnerMonologueNode")


def _method(name):
    return next(n for n in _cls().body
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name)


def _text(node):
    start = min([node.lineno] + [d.lineno for d in node.decorator_list])
    return "\n".join(LINES[start - 1:node.end_lineno])


def _lines_in(name, needle):
    node = _method(name)
    return [l for l in LINES[node.lineno - 1:node.end_lineno] if needle in l]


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
def Stand():
    """A stand-in class holding the real source of the _flow_* wrappers."""
    body = "\n\n".join(_text(_method(m)) for m in FLOW_METHODS)
    ns = {"logger": logging.getLogger("test.flow1a"), "re": re, "call_node_json": object()}
    exec("class Stand:\n" + body + "\n", ns)
    cls = ns["Stand"]

    def make(**attrs):
        o = cls()
        o._train_len, o._train_kind, o._train_thread = 0, None, ""
        o.conscious_urls = ["u"]
        o._moment_source, o._system_note = None, False
        for k, v in attrs.items():
            setattr(o, k, v)
        return o
    return make


class _State:
    cycle_id = "cyc-1"


# ── source checks: each new call exists once, is one line, and is guarded ─────────────────────────────

def test_think_call_lines_present_once():
    for needle in ("self._flow_seed_gate(seed_parts, state, locals())",
                   "self._flow_attempt_reset(attempt)",
                   "self._flow_deed_fired(_acted, _dispatched, state): break",
                   "await self._flow_after_bind(thought, _inner_fid, state)"):
        assert len(_lines_in("_think", needle)) == 1, needle


def test_seed_gate_line_sits_before_the_join():
    node = _method("_think")
    seg = LINES[node.lineno - 1:node.end_lineno]
    gate = next(i for i, l in enumerate(seg) if "self._flow_seed_gate(" in l)
    join = next(i for i, l in enumerate(seg) if "base_user_prompt = _voiced(" in l)
    assert 0 < join - gate <= 3


def test_bind_line_sits_after_stamp_own_moment():
    node = _method("_think")
    seg = LINES[node.lineno - 1:node.end_lineno]
    stamp = next(i for i, l in enumerate(seg) if "_stamp_own(_inner_fid" in l)
    bind = next(i for i, l in enumerate(seg) if "self._flow_after_bind(" in l)
    assert 0 < bind - stamp <= 4


def test_cat_latch_guard_names_switch():
    (line,) = _lines_in("_think", "_cat.react(thought, intention")
    assert '"cat" in _acted' in line and 'self._flow_on("deed_once")' in line
    assert "else _cat.react(thought, intention, _cat_sens.where())" in line


def test_tension_cycle_id_gated_by_lineage():
    assert not _lines_in("_think", 'cycle_id="monologue",') or all(
        "check_and_resolve_internal_tension" not in l for l in _lines_in("_think", 'cycle_id="monologue",'))
    (line,) = _lines_in("_think", "# C-013")
    assert 'self._flow_on("lineage")' in line and 'else "monologue")' in line


def test_route_act_guards():
    (dest,) = _lines_in("_route_act", "dest = _move_dest(o)")
    # lane 2A moved the garden default (C-050) to its own switch; off is still a walk to the garden
    assert '("" if self._flow_on("no_garden_default") else "garden")' in dest
    assert _lines_in("_route_act", 'if not self._flow_on("deed_once"):')
    assert _lines_in("_route_act", 'scene = _room.look(obj or "")')          # the off path, word for word
    (cut,) = _lines_in("_route_act", '_am.record("observe", self._flow_cut(')
    assert '(obj or ""), 40' in cut
    assert not _lines_in("_route_act", '(obj or "")[:40]')


def test_every_wrapper_is_fail_open():
    for name in FLOW_METHODS:
        node = _method(name)
        tries = [n for n in ast.walk(node) if isinstance(n, ast.Try)]
        assert tries, name
        outer = node.body[1] if isinstance(node.body[0], ast.Expr) else node.body[0]
        assert isinstance(outer, ast.Try), f"{name}: body is not one try"
        assert any(isinstance(h.type, ast.Name) and h.type.id == "Exception" for h in outer.handlers), name


def test_no_flow_switch_import_at_module_level():
    for n in TREE.body:
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            assert "flow_switch" not in ast.dump(n)


def test_frozen_functions_untouched_elsewhere():
    """What the build lanes put inside frozen _think (updated by lane W3 after lane 2A; see builds/2A.md).

    NEW lines: exactly five, each one whole statement on one line (4 from lane 1A, 1 from lane 2A), plus the three
    `self._flow_give_back(why)` lines of J-5397 (F-6343), one before each early return that makes no thought. Every other
    `self._flow_` use is an edit in place on a line that already existed. Each wrapper named in _think is a method of
    the class whose body is one try/except Exception, so no call can raise into the thought."""
    node = _method("_think")
    seg = LINES[node.lineno - 1:node.end_lineno]
    new_lines = ("seed_parts = self._flow_seed_gate(", "self._flow_attempt_reset(", "self._flow_after_latches(",
                 "if self._flow_deed_fired(", "await self._flow_after_bind(")
    for start in new_lines:
        assert sum(1 for l in seg if l.strip().startswith(start)) == 1, start
    for why in ("capstone", "model_failure", "empty_thought"):                    # J-5397
        assert sum(1 for l in seg if l.strip().startswith(f'self._flow_give_back("{why}")')) == 1, why
    # no other STATEMENT in _think is a flow call (a sixth new statement fails here), bar the reading latch, whose
    # existing `thought = (...)` statement lane 2A wrapped in place (C-078)
    def _flow_call(e):
        e = e.value if isinstance(e, ast.Await) else e
        return (isinstance(e, ast.Call) and isinstance(e.func, ast.Attribute) and e.func.attr.startswith("_flow_")
                and isinstance(e.func.value, ast.Name) and e.func.value.id == "self") and e.func.attr
    whole = [_flow_call(s.test if isinstance(s, ast.If) else s.value) for s in ast.walk(node)
             if isinstance(s, (ast.Expr, ast.Assign, ast.If))]
    assert sorted(w for w in whole if w and w != "_flow_reading_thought") == [
        "_flow_after_bind", "_flow_after_latches", "_flow_attempt_reset", "_flow_deed_fired",
        "_flow_give_back", "_flow_give_back", "_flow_give_back", "_flow_seed_gate"]
    # J-6121 then edited two letter lines in place: 44 lines still, two more calls (_flow_on, _flow_letter_front), so 46.
    # J-5397 added three (the give-back lines), so 44 lines. Before that: 41 lines carry a flow call today (1A: 6, 2A: 16 more, review fix R1: 19 deed sites pass _flow_deed_meta in place).
    # A change here means _think was edited: check the ratchet.
    assert sum(1 for l in seg if "self._flow_" in l) == 44
    calls = [n for n in ast.walk(node)
             if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr.startswith("_flow_")
             and isinstance(n.func.value, ast.Name) and n.func.value.id == "self"]
    assert len(calls) == 46
    # every call sits on one line, except the reading-latch wrapper, which wraps a statement that was already three lines
    assert sorted({n.func.attr for n in calls if n.lineno != n.end_lineno}) == ["_flow_reading_thought"]
    for name in sorted({n.func.attr for n in calls}):
        m = _method(name)                                   # StopIteration here = _think calls a wrapper that is not defined
        outer = m.body[1] if isinstance(m.body[0], ast.Expr) else m.body[0]
        assert isinstance(outer, ast.Try), f"{name}: body is not one try"
        assert any(isinstance(h.type, ast.Name) and h.type.id == "Exception" for h in outer.handlers), name


# ── behaviour of the wrappers with the switches off and on ────────────────────────────────────────────

def test_off_seed_gate_returns_same_list(switches, Stand):
    o = Stand()
    parts = ["a", "b"]
    out = o._flow_seed_gate(parts, _State(), {"_scene": "s", "_trail": "t"})
    assert out is parts and parts == ["a", "b"]


def test_seed_gate_helper_error_leaves_seed(monkeypatch, switches, Stand):
    import nodes.idle_thought.seed_part_gate as m

    def boom(seed_parts, ctx=None):
        raise RuntimeError("x")
    monkeypatch.setattr(m, "seed_part_gate", boom)
    parts = ["a"]
    assert Stand()._flow_seed_gate(parts, _State(), {}) is parts


def test_seed_gate_ctx_keys(monkeypatch, switches, Stand):
    import nodes.idle_thought.seed_part_gate as m
    seen = {}

    def spy(seed_parts, ctx=None):
        seen.update(ctx)
        return seed_parts
    monkeypatch.setattr(m, "seed_part_gate", spy)
    Stand(_moment_source="percept")._flow_seed_gate(["a"], _State(), {"_scene": "sc", "_trail": "tr"})
    assert seen == {"_sysp": None, "_scene": "sc", "_trail": "tr", "cycle_id": "cyc-1",
                    "_moment_source": "percept", "mid_train": False,
                    "mid": None, "defer_row": True}


def test_off_after_bind_does_nothing_and_never_raises(monkeypatch, switches, Stand):
    assert asyncio.run(Stand()._flow_after_bind("a thought", "fid-1", _State())) is None
    import nodes.idle_thought.after_thought_bind as m

    async def boom(*a, **k):
        raise RuntimeError("x")
    monkeypatch.setattr(m, "after_thought_bind", boom)
    assert asyncio.run(Stand()._flow_after_bind("a thought", "fid-1", _State())) is None


def test_off_helpers_return_inputs(switches):
    from nodes.idle_thought.seed_part_gate import seed_part_gate
    from nodes.idle_thought.after_thought_bind import after_thought_bind
    parts = ["one", "two"]
    out = seed_part_gate(parts, {"cycle_id": "c"})
    assert out == ["one", "two"]
    assert asyncio.run(after_thought_bind("t", None, None, None, None, {"cycle_id": "c"})) is None


def test_off_switch_and_cut_are_legacy(switches, Stand):
    o = Stand()
    assert o._flow_on("deed_once") is False and o._flow_on("lineage") is False
    assert o._flow_cut("x" * 60, 40, "t") == "x" * 40


def test_on_cut_is_whole(switches, Stand):
    switches(whole_text=True)
    assert Stand()._flow_cut("x" * 60, 40, "t") == "x" * 60


def test_off_attempt_reset_clears_only_the_system_note_flag(switches, Stand):
    """J-5396 (F-6342): with the switch off a retry still clears _system_note; the origin hint is left alone."""
    o = Stand(_moment_source="percept")
    o._flow_attempt_reset(0)
    o._system_note, o._moment_source = True, "reading"
    o._flow_attempt_reset(1)
    assert o._system_note is False and o._moment_source == "reading"
    assert not hasattr(o, "_flow_ms0")                       # nothing remembered while the switch is off


def test_off_attempt_zero_leaves_the_flag(switches, Stand):
    o = Stand(_system_note=True)
    o._flow_attempt_reset(0)
    assert o._system_note is True


def test_on_attempt_reset_restores_origin(switches, Stand):
    switches(deed_once=True)
    o = Stand(_moment_source="percept")
    o._flow_attempt_reset(0)
    o._system_note, o._moment_source = True, "reading"
    o._flow_attempt_reset(1)
    assert o._system_note is False and o._moment_source == "percept"


def test_off_deed_fired_is_false(switches, Stand):
    o = Stand(_system_note=True)
    o._flow_attempt_reset(0)
    assert o._flow_deed_fired({"move"}, [("fire", "lit")], _State()) is False


def test_on_deed_fired(monkeypatch, switches, Stand):
    switches(deed_once=True)
    from core import hands
    monkeypatch.setattr(hands, "fired_set", lambda cid="": set())
    o = Stand()
    o._flow_attempt_reset(0)
    assert o._flow_deed_fired(set(), [], _State()) is False            # nothing acted: the retry may run
    assert o._flow_deed_fired({"cat"}, [], _State()) is True
    assert o._flow_deed_fired(set(), [("look", "the sea")], _State()) is True
    o._moment_source = "letter"                                         # a latch set the origin hint
    assert o._flow_deed_fired(set(), [], _State()) is True
    o._moment_source = None
    o._system_note = True                                               # a latch sentence replaced the thought
    assert o._flow_deed_fired(set(), [], _State()) is True
    o._system_note = False
    monkeypatch.setattr(hands, "fired_set", lambda cid="": {"listen"})
    assert o._flow_deed_fired(set(), [], _State()) is True


def test_look_expected_fails_closed(monkeypatch, switches, Stand):
    from core import dispatch
    monkeypatch.setattr(dispatch, "DISPATCH_LIVE", False)
    assert Stand()._flow_look_expected("I will look at the sea.", "") is False
