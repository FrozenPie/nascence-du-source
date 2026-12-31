"""Hazard 3 of InnerMonologueNode._think: an early return eats consume-once inputs and makes no thought.

The node module is NOT imported. `_tick_copy` is a faithful COPY of the order of events in `_think`
(source lines cited, working tree of 2026-12-02). The consume-once stores it calls are the REAL modules
(core.follow_line, core.companion, core.broadcast) with their state in temp paths or in-memory stand-ins
and their ledger writers stubbed, so nothing under data/ is read or written and no model is called.

J-5397 (F-6343): the copy now calls the REAL helper `nodes.idle_thought.attempt_give_back.attempt_give_back`
at the three early returns, where `_think` calls `self._flow_give_back(why)`.

- Switch `give_back` OFF (the default): the tests named `test_off_...` and the first four below assert the
  behaviour as it stands (input gone, nothing produced, nothing re-offered). They are not xfail.
- Switch ON: the follow-line return goes back and the next tick is offered it. The witnessed event and the
  broadcast echo are still lost (not part of this fix).
- The waiting list on disk: written and read back across a simulated restart, on a temp path only.
"""
import ast
import asyncio
import json
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import core  # noqa: E402

assert Path(core.__file__).resolve().parents[1] == ROOT, f"core imported from {core.__file__}, not from {ROOT}"
IM = ROOT / "nodes" / "inner_monologue_node.py"
RUMINATION_SIM = 0.82


@pytest.fixture
def stores(tmp_path, monkeypatch):
    from core import broadcast, companion, flow_switch, follow_line
    # flow switches: a temp hot file (absent = everything off) and no env line for give_back
    monkeypatch.setattr(flow_switch, "_SWITCH_F", tmp_path / "flow_switches.json")
    monkeypatch.delenv("NASCENCE_FLOW_GIVE_BACK", raising=False)
    flow_switch._reset_cache()
    # the waiting list on disk: temp path, nothing in hand, not yet loaded
    monkeypatch.setattr(follow_line, "PENDING_F", tmp_path / "follow_line_pending.json")
    monkeypatch.setattr(follow_line, "_IN_HAND", {})
    monkeypatch.setattr(follow_line, "_pending_loaded", False)
    # broadcast: file-backed, pointed at a temp file
    monkeypatch.setattr(broadcast, "_F", tmp_path / "broadcast_buffer.json")
    (tmp_path / "broadcast_buffer.json").write_text(
        json.dumps([{"ts": time.time(), "kind": "conclusion", "content": "the tide keeps its own ledger"}]),
        encoding="utf-8")
    # follow line: in-memory cup; every ledger / log writer stubbed
    monkeypatch.setattr(follow_line, "FOLLOW_LINE", "live")
    monkeypatch.setattr(follow_line, "_PENDING", {"q1": {
        "ts": time.time(), "text": "You asked who built the sea wall. What came back: the harbour board, 1887.",
        "ent": {"kind": "question", "source": "claim", "slot": "who", "q": "who built the sea wall"},
        "cargo": {"status": "found"}, "judged": {}}})
    monkeypatch.setattr(follow_line, "_DELIVERED", {})
    for name in ("_set_line", "_publish", "_ride", "_expire_stale"):
        monkeypatch.setattr(follow_line, name, lambda *a, **k: None)
    # companion: in-memory event queue; presence / errand advancers stubbed
    monkeypatch.setattr(companion, "_pending_events", ["Travis comes in and sets a parcel on the desk."])
    monkeypatch.setattr(companion, "_tick_presence", lambda *a, **k: None)
    monkeypatch.setattr(companion, "_advance", lambda *a, **k: None)
    monkeypatch.setattr(companion, "_here_outdoors", lambda: "study")
    return follow_line, companion, broadcast


def _switch_on(tmp_path, **names):
    """Turn flow switches on through the temp hot file (the way scripts/flow_switch.py does on the real one)."""
    from core import flow_switch
    (tmp_path / "flow_switches.json").write_text(json.dumps({k: bool(v) for k, v in names.items()}), encoding="utf-8")
    flow_switch._reset_cache()


def _give_back(fl, why):
    """What InnerMonologueNode._flow_give_back does: call the real helper; True = forget the return for this tick."""
    from nodes.idle_thought.attempt_give_back import attempt_give_back
    return attempt_give_back(fl, why)


async def _tick_copy(stores, model, *, capstone=False, deed_once=False, sims=(0.3, 0.3), deeds=None, kept=None):
    """COPY of the _think order of events. Returns the kept thought, or None for a dropped tick.
    `deeds` collects hands that fired; `kept` collects what reached the store / monologue log."""
    follow_line, companion, broadcast = stores
    deeds = deeds if deeds is not None else []
    kept = kept if kept is not None else []
    seed = []
    fl = follow_line.take_delivery()                         # 3414
    if fl:
        seed.append(fl["text"])                              # 3428
    w = companion.consume_witnessed_event()                  # 3435
    if w:
        seed.append(f"Right now: {w}")                       # 3437
    if capstone:                                             # 3560: await self._essay_lesson(state) is True
        _give_back(fl, "capstone")                           # J-5397: self._flow_give_back("capstone")
        return None                                          # 3561
    bi = broadcast.consume()                                 # 4199
    if bi:
        seed.append("Still with you from earlier: " + bi["content"])   # 4201
    thought = ""
    for attempt in range(2):                                 # 4531
        try:
            data = await model(attempt, list(seed))          # 4570
        except Exception:
            _give_back(fl, "model_failure")                  # J-5397
            return None                                      # 4579-4581
        thought = str(data.get("thought", "")).strip()       # 4582
        if not thought:
            _give_back(fl, "empty_thought")                  # J-5397
            return None                                      # 4614-4615
        fired = bool(data.get("deed"))                       # 4621-5852: hands and latches act on this attempt
        if fired:
            deeds.append(data["deed"])
        if deed_once and fired:                              # 5866: _flow_deed_fired under the switch
            break
        if sims[attempt] < RUMINATION_SIM:                   # 5867-5869
            break
    kept.append(thought)                                     # 6267 store, 6538 monologue log
    return thought


def _run(coro):
    return asyncio.run(coro)


def _seen_by_next_tick(stores):
    seen = []

    async def model(attempt, seed):
        seen.extend(seed)
        return {"thought": "a plain next thought"}
    _run(_tick_copy(stores, model))
    return seen


def test_model_failure_eats_the_return_the_event_and_the_echo(stores):
    """Switch OFF. DEFECT, asserted as it stands: the model call fails (return at 4581). The follow-line return, the
    witnessed event and the broadcast echo were all taken for this prompt; none is offered again."""
    follow_line, companion, broadcast = stores
    seen_by_model = []

    async def model(attempt, seed):
        seen_by_model.extend(seed)
        raise RuntimeError("all servers exhausted")
    kept = []
    assert _run(_tick_copy(stores, model, kept=kept)) is None and kept == []
    assert len(seen_by_model) == 3                           # all three were in the prompt that died
    assert follow_line._PENDING == {}                        # WRONG: gone from the cup ...
    assert list(follow_line._DELIVERED) == ["q1"]            # ... parked as delivered, never met
    assert companion._pending_events == []                   # WRONG
    assert broadcast._load() == []                           # WRONG
    assert _seen_by_next_tick(stores) == []                  # WRONG: the next tick is offered none of them


def test_empty_thought_eats_them_too(stores):
    """Switch OFF. DEFECT: an empty thought (return at 4615) loses the same inputs, and writes no log line at all."""
    follow_line, companion, broadcast = stores

    async def model(attempt, seed):
        return {"thought": "   "}
    assert _run(_tick_copy(stores, model)) is None
    assert follow_line._PENDING == {} and companion._pending_events == [] and broadcast._load() == []
    assert _seen_by_next_tick(stores) == []                  # WRONG


def test_capstone_return_eats_the_return_and_the_event(stores):
    """Switch OFF. DEFECT: the capstone essay return (3561) comes after the follow-line take and the witnessed-event
    take. The broadcast echo (4199) is read later, so it survives."""
    follow_line, companion, broadcast = stores

    async def model(attempt, seed):
        raise AssertionError("no model call on a capstone tick")
    assert _run(_tick_copy(stores, model, capstone=True)) is None
    assert follow_line._PENDING == {} and companion._pending_events == []     # WRONG
    assert len(broadcast._load()) == 1                                         # not yet taken
    seen = _seen_by_next_tick(stores)
    assert len(seen) == 1 and seen[0].startswith("Still with you")             # only the echo is left


def test_off_retry_failure_drops_the_tick_after_a_deed(stores):
    """DEFECT with deed_once OFF: attempt 0 thinks and acts, scores as a repeat, attempt 1's call fails.
    The deed happened in the world; no thought is stored and no monologue row is written."""
    deeds, kept = [], []

    async def model(attempt, seed):
        if attempt == 0:
            return {"thought": "I go down to the shore.", "deed": "move:shore"}
        raise RuntimeError("all servers exhausted")
    out = _run(_tick_copy(stores, model, sims=(0.9, 0.3), deeds=deeds, kept=kept))
    assert out is None and deeds == ["move:shore"] and kept == []   # WRONG: a deed with no thought behind it


def test_on_deed_once_keeps_the_thought_that_acted(stores):
    """The boot configuration (deed_once ON): once a deed fired there is no second generation, so the thought
    that acted is the one kept. This closes only the deed-then-nothing case, not the consumed inputs."""
    deeds, kept = [], []

    async def model(attempt, seed):
        if attempt == 0:
            return {"thought": "I go down to the shore.", "deed": "move:shore"}
        raise RuntimeError("all servers exhausted")
    out = _run(_tick_copy(stores, model, deed_once=True, sims=(0.9, 0.3), deeds=deeds, kept=kept))
    assert out == "I go down to the shore." and deeds == ["move:shore"] and kept == [out]


def test_source_anchor_the_copy_still_matches():
    """The order the copy relies on, read from the source with ast: take_delivery, then
    consume_witnessed_event, then the capstone return, then broadcast consume, then the retry loop whose
    body holds the two bare returns before any hand runs. Each of the three returns has the one give-back
    call on the line before it, and nothing else in that stretch touches the waiting list."""
    src = IM.read_text(encoding="utf-8")
    lines = src.splitlines()
    cls = next(n for n in ast.parse(src).body if isinstance(n, ast.ClassDef) and n.name == "InnerMonologueNode")
    think = next(n for n in cls.body if isinstance(n, ast.AsyncFunctionDef) and n.name == "_think")

    def _line(needle):
        hits = [i + 1 for i in range(think.lineno - 1, think.end_lineno) if needle in lines[i]]
        assert hits, needle
        return hits[0]
    take, wit = _line("_fl_d.take_delivery()"), _line("_comp.consume_witnessed_event()")
    cap, bc = _line("return None                     # the capstone WAS this cycle's act"), _line("_bcast.consume()")
    loop = _line("for attempt in range(2):")
    fail, empty = _line('logger.warning("[monologue] LLM call failed: %s", exc)'), _line("if not thought:")
    assert take < wit < cap < bc < loop < fail < empty
    # `cap` is the 1-based line of the capstone return; fail / empty are the lines BEFORE the call
    assert lines[cap - 2].strip().startswith('self._flow_give_back("capstone")')
    assert lines[fail].strip().startswith('self._flow_give_back("model_failure")') and lines[fail + 1].strip() == "return"
    assert lines[empty].strip().startswith('self._flow_give_back("empty_thought")') and lines[empty + 1].strip() == "return"
    seg = "\n".join(lines[take:empty + 2])
    assert seg.count("_flow_give_back(") == 3
    assert "_PENDING[" not in seg and "requeue" not in seg and "return_delivery" not in seg
    # the wrapper is a method of the class, outside _think, and it calls the helper module
    wrap = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "_flow_give_back")
    body = "\n".join(lines[wrap.lineno - 1:wrap.end_lineno])
    assert "nodes.idle_thought.attempt_give_back" in body and "self._fl_delivered = None" in body
    assert not (think.lineno <= wrap.lineno <= think.end_lineno)


# ── J-5397: switch `give_back` ON ───────────────────────────────────────────────────────────────────────────────
RETURN_TEXT = "You asked who built the sea wall. What came back: the harbour board, 1887."


def test_on_model_failure_gives_the_return_back(stores, tmp_path):
    """The model call fails: the follow-line return goes back on the list under its old timestamp, the line state
    is set back to pending, and the next tick is offered the same text, whole."""
    follow_line, companion, broadcast = stores
    _switch_on(tmp_path, give_back=True)
    ts0 = follow_line._PENDING["q1"]["ts"]
    set_line = []
    follow_line._set_line = lambda q, **f: set_line.append((q, f))     # fixture monkeypatch restores the attribute

    async def model(attempt, seed):
        raise RuntimeError("all servers exhausted")
    kept = []
    assert _run(_tick_copy(stores, model, kept=kept)) is None and kept == []
    assert list(follow_line._PENDING) == ["q1"] and follow_line._DELIVERED == {} and follow_line._IN_HAND == {}
    assert follow_line._PENDING["q1"]["ts"] == ts0 and follow_line._PENDING["q1"]["given_back"] == 1
    assert set_line[-1] == ("q1", {"state": "pending", "given_back": "model_failure"})
    assert companion._pending_events == [] and broadcast._load() == []      # not part of this fix: still lost
    assert _seen_by_next_tick(stores) == [RETURN_TEXT]
    assert follow_line._PENDING == {} and list(follow_line._DELIVERED) == ["q1"]   # met this time


def test_on_empty_thought_and_capstone_give_the_return_back(stores, tmp_path):
    follow_line, companion, broadcast = stores
    _switch_on(tmp_path, give_back=True)

    async def empty(attempt, seed):
        return {"thought": "   "}
    assert _run(_tick_copy(stores, empty)) is None
    assert list(follow_line._PENDING) == ["q1"]

    async def never(attempt, seed):
        raise AssertionError("no model call on a capstone tick")
    assert _run(_tick_copy(stores, never, capstone=True)) is None
    assert list(follow_line._PENDING) == ["q1"] and follow_line._PENDING["q1"]["given_back"] == 2
    assert RETURN_TEXT in _seen_by_next_tick(stores)


def test_on_an_outage_does_not_empty_the_cup(stores, tmp_path):
    """Five failed ticks in a row: the same return is taken and given back each time; nothing is lost."""
    follow_line, _, _ = stores
    _switch_on(tmp_path, give_back=True)

    async def model(attempt, seed):
        raise RuntimeError("all servers exhausted")
    for _ in range(5):
        assert _run(_tick_copy(stores, model)) is None
    assert list(follow_line._PENDING) == ["q1"] and follow_line._PENDING["q1"]["given_back"] == 5
    assert follow_line._PENDING["q1"]["text"] == RETURN_TEXT


def test_on_a_kept_thought_gives_nothing_back(stores, tmp_path):
    """A tick that makes a thought never reaches the helper: the return stays delivered, waiting for settle()."""
    follow_line, _, _ = stores
    _switch_on(tmp_path, give_back=True)

    async def model(attempt, seed):
        return {"thought": "So it was the harbour board."}
    assert _run(_tick_copy(stores, model)) == "So it was the harbour board."
    assert follow_line._PENDING == {} and list(follow_line._DELIVERED) == ["q1"]


def test_empty_thought_is_logged_with_the_switch_off_and_on(stores, tmp_path, caplog):
    """The empty-thought return wrote no log line. It writes one now, whatever the switch says."""
    import logging

    async def model(attempt, seed):
        return {"thought": ""}
    for on in (False, True):
        if on:
            _switch_on(tmp_path, give_back=True)
        caplog.clear()
        with caplog.at_level(logging.WARNING, logger="nascence.idle_thought.give_back"):
            assert _run(_tick_copy(stores, model)) is None
        assert any("empty thought from the model" in r.getMessage() for r in caplog.records), on


def test_helper_is_a_no_op_without_a_return_or_with_the_switch_off(stores, tmp_path):
    from nodes.idle_thought.attempt_give_back import attempt_give_back
    follow_line, _, _ = stores
    assert attempt_give_back(None, "model_failure") is False
    assert attempt_give_back({"q_id": "q1"}, "model_failure") is False       # switch off
    _switch_on(tmp_path, give_back=True)
    assert attempt_give_back(None, "model_failure") is False
    assert attempt_give_back({"q_id": "never-delivered"}, "model_failure") is False
    assert list(follow_line._PENDING) == ["q1"]


# ── J-5397: the waiting list across a restart (temp path only) ──────────────────────────────────────────────────
def _restart(follow_line):
    """What a process stop does to the module: every in-memory cup is empty and nothing has been loaded."""
    follow_line._PENDING.clear()
    follow_line._DELIVERED.clear()
    follow_line._IN_HAND.clear()
    follow_line._pending_loaded = False


def _place(follow_line, q_id, text, ts=None):
    follow_line._place_pending(q_id, text, {"kind": "question", "source": "claim", "slot": "what", "q": q_id},
                               {"status": "found"}, {"verdict": "supported"})
    if ts is not None:
        follow_line._PENDING[q_id]["ts"] = ts
        follow_line._pending_save()


def test_off_nothing_is_written_and_nothing_is_loaded(stores, tmp_path):
    follow_line, _, _ = stores
    _place(follow_line, "q2", "A second return.")
    assert follow_line.take_delivery()["q_id"] == "q1"
    assert not follow_line.PENDING_F.exists()
    # a file left by an earlier ON period is not read while the switch is off
    follow_line.PENDING_F.write_text(json.dumps({"pending": {"q9": {
        "ts": time.time(), "text": "left over", "ent": {}, "cargo": {}, "judged": {}}}}), encoding="utf-8")
    _restart(follow_line)
    assert follow_line.take_delivery() is None and follow_line._PENDING == {}


def test_on_waiting_returns_survive_a_restart(stores, tmp_path):
    """Two returns are waiting when the process stops. After the restart both are offered, oldest first, with
    their text whole and their own timestamps."""
    follow_line, _, _ = stores
    _switch_on(tmp_path, give_back=True)
    long_text = "You asked what the tide leaves. What came back: " + "wrack and shell and a line of foam. " * 60
    _place(follow_line, "q2", long_text)
    ts = {k: v["ts"] for k, v in follow_line._PENDING.items()}
    doc = json.loads(follow_line.PENDING_F.read_text(encoding="utf-8"))
    assert set(doc["pending"]) == {"q1", "q2"} and doc["in_hand"] == {}
    _restart(follow_line)
    assert follow_line.pending_count() == 0                       # nothing in memory yet
    first = follow_line.take_delivery()
    assert first["q_id"] == "q1" and first["text"] == RETURN_TEXT
    follow_line._DELIVERED.pop("q1")                              # the tick ends, settle() reads it
    follow_line._IN_HAND.pop("q1", None)
    second = follow_line.take_delivery()
    assert second["q_id"] == "q2" and second["text"] == long_text  # whole, not cut
    assert follow_line._DELIVERED["q2"]["ts"] == ts["q2"]
    assert follow_line._DELIVERED["q2"]["judged"] == {"verdict": "supported"}


def test_on_a_return_in_hand_when_the_process_dies_is_owed_again(stores, tmp_path):
    """The tick took the return for its prompt and the process stopped before a thought was stored (14 ticks in
    30 days, 5 of them holding a return). After the restart the return is back on the list, line state pending."""
    follow_line, _, _ = stores
    _switch_on(tmp_path, give_back=True)
    assert follow_line.take_delivery()["q_id"] == "q1"
    doc = json.loads(follow_line.PENDING_F.read_text(encoding="utf-8"))
    assert doc["pending"] == {} and list(doc["in_hand"]) == ["q1"]
    _restart(follow_line)
    set_line = []
    follow_line._set_line = lambda q, **f: set_line.append((q, f))
    again = follow_line.take_delivery()
    assert again["q_id"] == "q1" and again["text"] == RETURN_TEXT
    assert ("q1", {"state": "pending", "given_back": "restart"}) in set_line


def test_on_a_settled_return_is_not_owed_after_a_restart(stores, tmp_path, monkeypatch):
    """He met the return and the tick settled it: a later restart does not offer it again."""
    follow_line, _, _ = stores
    _switch_on(tmp_path, give_back=True)
    assert follow_line.take_delivery()["q_id"] == "q1"
    monkeypatch.setattr(follow_line, "_append", lambda row: None)
    monkeypatch.setattr(follow_line, "_entry", lambda q: {})
    _run(follow_line.settle("q1", "", "a thought that says nothing about it"))
    doc = json.loads(follow_line.PENDING_F.read_text(encoding="utf-8"))
    assert doc["pending"] == {} and doc["in_hand"] == {}
    _restart(follow_line)
    assert follow_line.take_delivery() is None


def test_on_the_next_tick_clears_what_was_in_hand(stores, tmp_path):
    """A tick that ended some other way (no settle, no give-back): the next tick's take clears the in-hand mark,
    so an old return is not owed twice after a later restart."""
    follow_line, _, _ = stores
    _switch_on(tmp_path, give_back=True)
    assert follow_line.take_delivery()["q_id"] == "q1"
    assert follow_line.take_delivery() is None                    # next tick, cup empty
    assert json.loads(follow_line.PENDING_F.read_text(encoding="utf-8"))["in_hand"] == {}


def test_on_given_back_return_is_on_disk_and_survives_a_restart(stores, tmp_path):
    follow_line, _, _ = stores
    _switch_on(tmp_path, give_back=True)

    async def model(attempt, seed):
        raise RuntimeError("all servers exhausted")
    assert _run(_tick_copy(stores, model)) is None
    doc = json.loads(follow_line.PENDING_F.read_text(encoding="utf-8"))
    assert list(doc["pending"]) == ["q1"] and doc["in_hand"] == {}
    _restart(follow_line)
    assert _seen_by_next_tick(stores) == [RETURN_TEXT]


def test_on_ttl_still_counts_the_time_the_process_was_down(stores, tmp_path, monkeypatch):
    """A restored return keeps its own timestamp: one older than the TTL expires instead of being offered."""
    follow_line, _, _ = stores
    _switch_on(tmp_path, give_back=True)
    _place(follow_line, "q_old", "An old return.", ts=time.time() - follow_line.LINE_TTL_S - 60)
    _restart(follow_line)
    expired = []
    monkeypatch.setattr(follow_line, "_expire", lambda q, reason: expired.append((q, reason, follow_line._PENDING.pop(q)["text"])))
    monkeypatch.setattr(follow_line, "_expire_stale", _real_expire_stale(follow_line))
    got = follow_line.take_delivery()
    assert got["q_id"] == "q1"
    assert expired == [("q_old", "ttl", "An old return.")]


def _real_expire_stale(follow_line):
    """The module's own _expire_stale, rebuilt from source (the fixture replaced the attribute with a stub)."""
    src = Path(follow_line.__file__).read_text(encoding="utf-8")
    fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "_expire_stale")
    ns = follow_line.__dict__
    code = compile(ast.Module(body=[fn], type_ignores=[]), follow_line.__file__, "exec")
    scratch = {}
    exec(code, ns, scratch)
    return scratch["_expire_stale"]


def test_on_a_damaged_file_is_ignored(stores, tmp_path):
    follow_line, _, _ = stores
    _switch_on(tmp_path, give_back=True)
    follow_line.PENDING_F.write_text("{not json", encoding="utf-8")
    _restart(follow_line)
    assert follow_line.take_delivery() is None
    follow_line.PENDING_F.write_text(json.dumps({"pending": {"bad": {"text": 5}, "ok": {
        "ts": time.time(), "text": "A good one.", "ent": {"kind": "question"}, "cargo": {}}}}), encoding="utf-8")
    _restart(follow_line)
    assert follow_line.take_delivery()["q_id"] == "ok"


def test_the_switch_is_registered_and_the_live_path_is_under_data():
    from core import flow_switch, follow_line
    assert "give_back" in flow_switch.all_switches()
    src = Path(follow_line.__file__).read_text(encoding="utf-8")
    assert 'PENDING_F = _ROOT / "data" / "follow_line_pending.json"' in src
