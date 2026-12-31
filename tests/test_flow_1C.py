"""Factory flow lane 1C (Wave 1, ledger): M2 ledger + moment key, M3 deed record, M4 seed gate, M16 trail part.

Every store is a temp path (tmp_path is outside data/, so core.profile.guard_path returns it unchanged in a non-live
process). No model call, no live file opened for writing.
"""
import asyncio
import json
import os
import sys
from collections import deque
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import flow_switch, moment, percept_ledger, wandering          # noqa: E402
from core import reply_commitment_scan                                    # noqa: E402
from nodes.idle_thought import after_thought_bind as bind_mod             # noqa: E402
from nodes.idle_thought import seed_part_gate as gate_mod                 # noqa: E402
from nodes.idle_thought.after_thought_bind import after_thought_bind      # noqa: E402
from nodes.idle_thought.seed_part_gate import seed_part_gate, classify    # noqa: E402


def _rows(p: Path) -> list:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


@pytest.fixture
def env(tmp_path, monkeypatch):
    for k in list(os.environ):
        if k.startswith("NASCENCE_FLOW_"):
            monkeypatch.delenv(k)
    sw = tmp_path / "flow_switches.json"
    monkeypatch.setattr(flow_switch, "_SWITCH_F", sw)
    monkeypatch.setattr(percept_ledger, "_LEDGER_F", tmp_path / "percepts_by_moment.jsonl")
    monkeypatch.setattr(percept_ledger, "_buf", deque(maxlen=percept_ledger.MAX_BUFFER))
    monkeypatch.setattr(wandering, "_LOG", tmp_path / "wandering_log.jsonl")
    monkeypatch.setattr(wandering, "_trail", deque(maxlen=wandering.TRAIL_LEN))
    monkeypatch.setattr(moment, "_DATA", tmp_path)
    monkeypatch.setattr(moment, "_LOG", tmp_path / "moments.jsonl")
    monkeypatch.setattr(moment, "_STATE", tmp_path / "moment_state.json")
    monkeypatch.setattr(moment, "_CURRENT", None)
    monkeypatch.setattr(moment, "_CURRENT_LOADED", True)
    monkeypatch.setattr(gate_mod, "_CAPTURE_F", tmp_path / "seed_capture.jsonl")
    monkeypatch.setattr(bind_mod, "_DEED_F", tmp_path / "deed_records.jsonl")
    monkeypatch.setattr(reply_commitment_scan, "_queue", deque(maxlen=reply_commitment_scan.MAX_QUEUE))
    stored = []
    monkeypatch.setattr(bind_mod, "_store_fragment",
                        lambda: (lambda content, **kw: stored.append((content, kw)) or "frag-new"))
    stamped = []
    monkeypatch.setattr(bind_mod, "_stamp_fn",
                        lambda: (lambda f, ts, m=None: stamped.append((f, ts, m)) or f != "s-miss"))
    monkeypatch.setattr(bind_mod, "_SENSE_MODULES", ())             # the real sense modules are not imported in tests
    flow_switch._reset_cache()

    class E:
        stamps = stamped
        tmp = tmp_path
        fragments = stored

        @staticmethod
        def on(*names):
            sw.write_text(json.dumps({n: True for n in names}), encoding="utf-8")
            flow_switch._reset_cache()

    yield E
    flow_switch._reset_cache()


LONG = "The kettle answers with a low steady note. " * 8          # 344 chars, longer than the 140 copy


# ── core/moment.py ────────────────────────────────────────────────────────────────────────────────────────────────
def test_reserve_mid_and_record_accepts_it(env, monkeypatch):
    monkeypatch.setattr("core.memory.store._embed", lambda t: None, raising=False)
    mid = moment.reserve_mid()
    assert isinstance(mid, str) and len(mid) == 16 and mid != moment.reserve_mid()
    assert not (env.tmp / "moments.jsonl").exists()                 # reserving writes nothing
    ts = moment.record("a thought about the tide over the stones", fid="frag-A", mid=mid)
    assert isinstance(ts, float)
    row = _rows(env.tmp / "moments.jsonl")[-1]
    assert row["mid"] == mid and row["fid"] == "frag-A"
    assert moment.current()["mid"] == mid


def test_record_default_mid_unchanged(env, monkeypatch):
    monkeypatch.setattr("core.memory.store._embed", lambda t: None, raising=False)
    monkeypatch.setattr(moment, "_new_mid", lambda: "feedfacefeedface")
    moment.record("another thought about wind in the dark wood")
    row = _rows(env.tmp / "moments.jsonl")[-1]
    assert row["mid"] == "feedfacefeedface"
    assert list(row)[:4] == ["ts", "mid", "key", "source"]          # row shape as before


def test_source_map_new_keys_only_when_on(env):
    plain = "nothing in here matches a keyword"
    for k in ("percept", "letter", "reading", "frontier"):
        assert moment._infer_source(plain, k) == "THOUGHT"          # off: the keyword guess, as today
        assert k not in moment._SOURCE                               # the legacy map itself is untouched
    assert moment._infer_source(plain, "world") == "PERCEIVED"
    env.on("percept_ledger")
    assert moment._infer_source(plain, "percept") == "PERCEIVED"
    assert moment._infer_source(plain, "letter") == "PERCEIVED"
    assert moment._infer_source(plain, "reading") == "PERCEIVED"
    assert moment._infer_source(plain, "frontier") == "THOUGHT"
    assert moment._infer_source(plain, "broadcast") == "REMEMBERED"  # old keys unchanged when on


# ── core/wandering.py ─────────────────────────────────────────────────────────────────────────────────────────────
def test_perceive_off_path_identical(env):
    wandering.perceive(LONG)
    wandering.perceive(LONG, asked=True, family="hands", target="put the kettle on")   # kwargs ignored when off
    assert wandering.trail() == [{"text": LONG, "origin": "sense", "via": "sense"}] * 2
    rows = _rows(env.tmp / "wandering_log.jsonl")
    assert len(rows) == 2
    for r in rows:
        assert list(r) == ["ts", "via", "origin", "text"]
        assert r["text"] == LONG[:140] and r["via"] == "sense" and r["origin"] == "sense"
    assert percept_ledger.peek() == [] and percept_ledger.drain() == []


def test_trail_off_path_drops_oldest_and_renders_last_four(env):
    for i in range(8):
        wandering.perceive(f"line {i}")
    assert [t["text"] for t in wandering.trail()] == [f"line {i}" for i in range(2, 8)]
    out = wandering.render()
    assert "line 3" not in out and all(f"(you notice) line {i}" in out for i in range(4, 8))


def test_perceive_on_notes_ledger_and_keeps_whole_copy(env):
    env.on("percept_ledger", "deed_record")
    wandering.perceive(LONG, asked=True, family="fire", target="I put the kettle on", place="study",
                       source={"cycle_id": "c-9"})
    wandering.perceive("a gull calls", asked=False)
    assert [t["text"] for t in wandering.trail()] == [LONG, "a gull calls"]      # the text is never changed
    rows = _rows(env.tmp / "wandering_log.jsonl")
    assert rows[0]["text"] == LONG                                               # asked-for answer: whole durable copy
    assert rows[0]["src"]["asked"] is True and rows[0]["src"]["family"] == "fire"
    assert rows[0]["src"]["cycle_id"] == "c-9" and rows[0]["src"]["asked_basis"] == "explicit"
    assert rows[1]["text"] == "a gull calls" and rows[1]["src"]["asked"] is False
    buf = percept_ledger.peek()
    assert [(r["family"], r["asked"], r["text"]) for r in buf] == [("fire", True, LONG), ("trail", False, "a gull calls")]
    assert buf[0]["place"] == "study" and buf[0]["extra"]["target"] == "I put the kettle on"


def test_asked_is_never_inferred_from_caller_module(env):
    # R1 fix 2: a perceive() is a deed answer only when the caller passes asked=True, whoever the caller is.
    env.on("deed_record")
    wandering.perceive("ambient from a test module")
    assert percept_ledger.peek()[0]["asked"] is False
    g = {"__name__": "nodes.inner_monologue_node", "w": wandering}
    exec("def narr():\n    w.perceive('I sat and wrote it out')\n"
         "def deed():\n    w.perceive('the door opens onto the garden', asked=True)\n", g)
    g["narr"]()
    r = percept_ledger.peek()[1]
    assert r["asked"] is False and r["extra"]["asked_basis"] == "default"
    assert r["engine"].startswith("nodes.inner_monologue_node.narr:")
    g["deed"]()
    r = percept_ledger.peek()[2]
    assert r["asked"] is True and r["extra"]["asked_basis"] == "explicit"


def test_asked_answer_survives_trail_limit_until_shown(env):
    env.on("earned_only")
    wandering.perceive("ANSWER: the tide is out", asked=True)
    for i in range(7):
        wandering.perceive(f"drift {i}", asked=False)
    texts = [t["text"] for t in wandering.trail()]
    assert len(texts) == wandering.TRAIL_LEN and "ANSWER: the tide is out" in texts
    out = wandering.render()
    assert "(you notice) ANSWER: the tide is out" in out             # older than the last four, still shown once
    assert out.count("(you notice)") == 5
    out2 = wandering.render()
    assert "ANSWER" not in out2 and out2.count("(you notice)") == 4   # shown once; then the usual last four
    for i in range(7, 13):
        wandering.perceive(f"drift {i}", asked=False)
    assert "ANSWER: the tide is out" not in [t["text"] for t in wandering.trail()]   # no longer protected


def test_ledger_buffers_for_deed_record_but_file_needs_percept_ledger(env):
    env.on("deed_record")
    percept_ledger.note("fire", "the grate glows", asked=True)
    assert len(percept_ledger.peek()) == 1
    assert percept_ledger.flush("m1", "f1") == 0                      # file only while `percept_ledger` is on
    assert not (env.tmp / "percepts_by_moment.jsonl").exists()


# ── nodes/idle_thought/seed_part_gate.py ──────────────────────────────────────────────────────────────────────────
PARTS = ["You are in the study; the fire is low.",
         "What you were just thinking: the tide keeps its own time",
         "A different memory, surfacing: the first frost",
         "A question lingering in you: why does the cat wait",
         "Some line nobody has typed yet",
         "TRAIL BLOCK"]
CTX = {"_sysp": "SYSTEM " * 50, "_scene": PARTS[0], "_trail": PARTS[5], "cycle_id": "c-1", "_moment_source": "percept"}


def test_gate_off_returns_same_object_and_writes_nothing(env):
    parts = list(PARTS)
    assert seed_part_gate(parts, dict(CTX, _holding=True)) is parts and parts == PARTS
    assert seed_part_gate(parts) is parts and seed_part_gate(parts, None) is parts
    assert not (env.tmp / "seed_capture.jsonl").exists()


def test_gate_capture_writes_whole_parts_and_leaves_list(env):
    env.on("seed_capture")
    parts = list(PARTS)
    assert seed_part_gate(parts, CTX) is parts and parts == PARTS
    (row,) = _rows(env.tmp / "seed_capture.jsonl")
    assert row["cycle_id"] == "c-1" and row["moment_source"] == "percept" and row["n_parts"] == 6
    assert [p["text"] for p in row["parts"]] == PARTS                 # every part whole
    assert [p["source_class"] for p in row["parts"]] == [
        "earned_world_percept", "du_own", "du_own", "du_own", "unclassified", "unclassified"]
    assert [p["role"] for p in row["parts"]] == ["percept", "carry", "support", "support", "other", "percept"]
    assert row["sysp_len"] == len(CTX["_sysp"]) and "SYSTEM" not in json.dumps(row)   # the prompt itself is not stored
    assert row["hold_filter"] is False and row["held_back"] == []
    assert seed_part_gate(parts, {}) is parts                         # missing ctx keys are fine
    assert len(_rows(env.tmp / "seed_capture.jsonl")) == 2


def test_gate_hold_filter_needs_a_held_train(env):
    env.on("hold_filter")
    parts = list(PARTS)
    assert seed_part_gate(parts, CTX) is parts                        # not held: untouched
    out = seed_part_gate(parts, dict(CTX, _holding=True))
    assert out == [PARTS[0], PARTS[1], PARTS[2], PARTS[5]]            # percept, carry, ONE support, trail; in order
    assert parts == PARTS                                             # the caller's list is not mutated
    assert not (env.tmp / "seed_capture.jsonl").exists()              # capture is its own switch


def test_gate_hold_filter_without_carry_is_untouched_and_logs_held_back(env):
    env.on("hold_filter", "seed_capture")
    no_carry = [PARTS[0], PARTS[4]]
    assert seed_part_gate(no_carry, dict(CTX, held=True)) is no_carry
    parts = list(PARTS)
    out = seed_part_gate(parts, dict(CTX, mid_train=True))
    assert len(out) == 4
    row = _rows(env.tmp / "seed_capture.jsonl")[-1]
    assert row["hold_filter"] is True and row["held_back"] == [3, 4] and len(row["parts"]) == 6


def test_gate_recognises_ledger_percepts_and_tags(env):
    env.on("percept_ledger")
    percept_ledger.note("sound", "Rain on the glass.", earned=True)
    lt = gate_mod._ledger_texts()
    assert classify("Rain on the glass.", {}, lt)["source_class"] == "earned_world_percept"
    t = classify("x", {"part_tags": {"x": {"source_class": "model_authored", "name": "dm", "role": "support"}}})
    assert t == {"name": "dm", "source_class": "model_authored", "role": "support", "basis": "tag"}
    assert classify("x", {"part_tags": {"x": "peer_text"}})["source_class"] == "peer_text"
    assert len(percept_ledger.peek()) == 1                            # the gate does not drain the ledger


def test_gate_fails_open(env, monkeypatch):
    env.on("seed_capture")
    monkeypatch.setattr(gate_mod, "classify", lambda *a, **k: 1 / 0)
    parts = list(PARTS)
    assert seed_part_gate(parts, CTX) is parts


# ── nodes/idle_thought/after_thought_bind.py ──────────────────────────────────────────────────────────────────────
def _bind(*a, **k):
    return asyncio.run(after_thought_bind(*a, **k))


def test_bind_off_is_a_noop(env):
    reply_commitment_scan._queue.append({"ts": 1.0, "reply": "I will", "cycle_id": "c"})
    assert _bind("a thought", "fid-1", "mid-1") is None
    assert list(env.tmp.iterdir()) == [] and env.fragments == []
    assert len(reply_commitment_scan._queue) == 1                     # nothing drained


def test_bind_flushes_ledger(env):
    env.on("percept_ledger")
    percept_ledger.note("sound", "Rain on the glass.")
    percept_ledger.note("hands", LONG, asked=True, place="study")
    _bind("a thought", "fid-1", "mid-1")
    rows = _rows(env.tmp / "percepts_by_moment.jsonl")
    assert [(r["mid"], r["fid"], r["family"]) for r in rows] == [("mid-1", "fid-1", "sound"), ("mid-1", "fid-1", "hands")]
    assert rows[1]["text"] == LONG and percept_ledger.peek() == []
    assert not (env.tmp / "deed_records.jsonl").exists() and env.fragments == []


def test_bind_mid_falls_back_to_current_moment(env):
    env.on("percept_ledger")
    moment._set_current(12.5, 3, "mid-current")
    percept_ledger.note("sound", "Rain.")
    _bind("a thought", "fid-1")
    assert _rows(env.tmp / "percepts_by_moment.jsonl")[0]["mid"] == "mid-current"


def test_bind_deed_record_sidecar_only(env):
    env.on("deed_record")
    wandering.perceive(LONG, asked=True, family="fire", target="I put the kettle on", place="study")
    wandering.perceive("a gull calls", asked=False)
    thought = "I want tea. " * 40
    _bind(thought, "fid-7", "mid-7", ctx={"cycle_id": "c-7"})
    (d,) = _rows(env.tmp / "deed_records.jsonl")                      # only the asked-for percept
    assert d["thought"] == thought and d["answer"] == LONG            # both whole
    assert (d["hand"], d["deed"], d["place"], d["mid"], d["fid"], d["cycle_id"]) == \
        ("fire", "I put the kettle on", "study", "mid-7", "fid-7", "c-7")
    assert d["ts"] and d["source_class"] == "earned_world_percept"
    assert not (env.tmp / "percepts_by_moment.jsonl").exists()        # `percept_ledger` is off
    assert env.fragments == []                                        # `deed_memory` is off


def test_bind_deed_memory_stores_action_fragment(env):
    env.on("deed_record", "deed_memory")
    wandering.perceive(LONG, asked=True, family="fire", target="I put the kettle on")
    _bind("I want tea.", "fid-7", "mid-7")
    ((content, kw),) = env.fragments
    assert kw == {"origin": "action", "derived_from": ["fid-7"]}
    assert LONG in content and "I put the kettle on" in content and "I want tea." in content
    assert content.startswith("I did this: ")
    assert len(_rows(env.tmp / "deed_records.jsonl")) == 1


def test_bind_deed_memory_needs_fid_and_survives_store_failure(env, monkeypatch):
    env.on("deed_record", "deed_memory")
    wandering.perceive("the door opens", asked=True)
    _bind("a thought", None, "mid-1")
    assert env.fragments == [] and len(_rows(env.tmp / "deed_records.jsonl")) == 1
    monkeypatch.setattr(bind_mod, "_store_fragment", lambda: (lambda *a, **k: 1 / 0))
    wandering.perceive("the door closes", asked=True)
    _bind("a thought", "fid-2", "mid-2")                              # must not raise
    assert len(_rows(env.tmp / "deed_records.jsonl")) == 2


def test_bind_reply_scan_missing_function_drains_nothing(env, monkeypatch):
    env.on("reply_stand_scan")
    monkeypatch.delattr(reply_commitment_scan, "scan_drained", raising=False)
    reply_commitment_scan.enqueue("I will look at the shelf tomorrow.", "c-1")
    _bind("a thought", "fid-1", "mid-1")
    assert len(reply_commitment_scan._queue) == 1


def test_bind_reply_scan_calls_scan_drained(env, monkeypatch):
    env.on("reply_stand_scan")
    seen = []

    async def fake_scan(items, call_node_json=None, urls=None):
        seen.append((items, call_node_json, urls))

    monkeypatch.setattr(reply_commitment_scan, "scan_drained", fake_scan, raising=False)
    reply_commitment_scan.enqueue("I will look at the shelf tomorrow.", "c-1")
    _bind("a thought", "fid-1", "mid-1", call_node_json="CALL", urls=["U"])
    assert len(seen) == 1 and seen[0][1] == "CALL" and seen[0][2] == ["U"]
    assert seen[0][0][0]["reply"] == "I will look at the shelf tomorrow."
    assert len(reply_commitment_scan._queue) == 0
    _bind("a thought", "fid-1", "mid-1", call_node_json="CALL")       # empty queue: no call
    assert len(seen) == 1


def test_bind_reply_scan_real_function_no_model_requeues(env):
    env.on("reply_stand_scan")
    if not hasattr(reply_commitment_scan, "scan_drained"):
        pytest.skip("lane 1B's scan_drained not present")
    reply_commitment_scan.enqueue("I will look at the shelf tomorrow.", "c-1")
    _bind("a thought", "fid-1", "mid-1")                              # no call_node_json: no model step, nothing lost
    assert len(reply_commitment_scan._queue) == 1
    assert [p.name for p in env.tmp.iterdir()] == ["flow_switches.json"]


def test_bind_steps_are_independent(env, monkeypatch):
    env.on("percept_ledger", "deed_record", "reply_stand_scan", "raw_thought")
    monkeypatch.setattr(percept_ledger, "flush", lambda *a, **k: 1 / 0)
    monkeypatch.setattr(reply_commitment_scan, "scan_drained", lambda items, c=None, u=None: 1 / 0, raising=False)
    monkeypatch.setattr(bind_mod, "_raw_thought_hook", lambda *a: 1 / 0)
    percept_ledger.note("hands", "the latch lifts", asked=True)
    reply_commitment_scan.enqueue("a reply", "c-1")
    assert _bind("a thought", "fid-1", "mid-1") is None               # nothing raises


def test_bind_stamps_sense_fragments(env, monkeypatch):
    import types
    fake = types.ModuleType("core._fake_sense")
    box = ["s-1", "s-miss"]
    fake.take_percept_fids = lambda: [box.pop(0) for _ in range(len(box))]
    monkeypatch.setitem(sys.modules, "core._fake_sense", fake)
    monkeypatch.setitem(sys.modules, "core._no_fn", types.ModuleType("core._no_fn"))
    monkeypatch.setattr(bind_mod, "_SENSE_MODULES", ("_fake_sense", "_no_fn", "_does_not_exist"))
    _bind("a thought", "fid-1", "mid-1", ctx={"moment_ts": 100.0})   # percept_ledger off: fids not taken
    assert box == ["s-1", "s-miss"] and env.stamps == []
    env.on("percept_ledger")
    _bind("a thought", "fid-1", "mid-1", ctx={"moment_ts": 100.0})
    assert env.stamps == [("s-1", 100.0, "mid-1"), ("s-miss", 100.0, "mid-1")] and box == []
    rows = _rows(env.tmp / "percepts_by_moment.jsonl")
    assert [(r["family"], r["mid"], r["extra"]["sense_fid"], r["extra"]["stamped"]) for r in rows] == [
        ("fragment_stamp", "mid-1", "s-1", True), ("fragment_stamp", "mid-1", "s-miss", False)]


def test_bind_sense_stamp_uses_current_moment_ts_only_for_same_mid(env, monkeypatch):
    import types
    fake = types.ModuleType("core._fake_sense")
    fake.take_percept_fids = lambda: ["s-1"]
    monkeypatch.setitem(sys.modules, "core._fake_sense", fake)
    monkeypatch.setattr(bind_mod, "_SENSE_MODULES", ("_fake_sense",))
    env.on("percept_ledger")
    moment._set_current(55.5, 3, "mid-A")
    _bind("a thought", "fid-1", "mid-A")
    assert env.stamps == [("s-1", 55.5, "mid-A")]
    _bind("a thought", "fid-1", "mid-OTHER")                         # ts of another moment is not used
    assert len(env.stamps) == 1
    assert _rows(env.tmp / "percepts_by_moment.jsonl")[-1]["extra"] == {"sense_fid": "s-1", "stamped": False}


def test_bind_deed_reads_hand_note_forms_and_merges_duplicates(env):
    env.on("deed_record")
    percept_ledger.note("hand:cat", "The cat leans into my palm.", asked=True, place="study",
                        engine="deed:I reach down and stroke the cat")       # lane 1E form
    wandering.perceive("The cat leans into my palm.")                        # the same line, via the trail (not asked here)
    g = {"__name__": "nodes.inner_monologue_node", "w": wandering}
    exec("def deed():\n    w.perceive('The cat leans into my palm.', asked=True)\n", g)
    g["deed"]()                                                              # and again from the monologue (R1 fix 2: asked is passed, never inferred)
    percept_ledger.note("hand:fire", "The log catches.", asked=True, deed="I lay a log on the fire")   # deed= form
    _bind("a thought", "fid-1", "mid-1")
    d = _rows(env.tmp / "deed_records.jsonl")
    assert [(x["hand"], x["deed"], x["answer"], x["place"]) for x in d] == [
        ("cat", "I reach down and stroke the cat", "The cat leans into my palm.", "study"),
        ("fire", "I lay a log on the fire", "The log catches.", "")]
    assert d[0]["asked_basis"] == "hand" and d[0]["engine"].startswith("nodes.inner_monologue_node.deed:")


# -- review R1 fixes ----------------------------------------------------------------------------------------------
def test_r1_flush_writes_one_row_per_percept():
    rows = [{"ts": 5.0, "family": "trail", "text": "the fire settles", "earned": True, "asked": False, "place": "",
             "engine": "core.sensorium.tick:1", "extra": {"caller": "core.sensorium.tick:1"}},
            {"ts": 5.1, "family": "tick.fire", "text": "the fire settles", "earned": True, "asked": False,
             "place": "study", "engine": "sensorium.tick"},
            {"ts": 6.0, "family": "look.answer", "text": "You look out: grey swell.", "earned": True, "asked": True,
             "place": "study", "engine": "sensorium"},
            {"ts": 6.1, "family": "hands", "text": "You look out: grey swell.", "earned": True, "asked": False,
             "place": "", "engine": "x", "extra": {"target": "the sea"}},
            {"ts": 7.0, "family": "fragment_stamp", "text": "", "earned": True, "asked": False},
            {"ts": 7.1, "family": "fragment_stamp", "text": "", "earned": True, "asked": False}]
    before = [dict(r) for r in rows]
    out = percept_ledger._one_row_per_percept(rows)
    assert rows == before                                             # the caller's rows are not changed
    assert [(r["family"], r["text"]) for r in out] == [
        ("tick.fire", "the fire settles"), ("look.answer", "You look out: grey swell."),
        ("fragment_stamp", ""), ("fragment_stamp", "")]
    assert out[0]["ts"] == 5.0 and out[0]["place"] == "study" and out[0]["extra"]["caller"] == "core.sensorium.tick:1"
    assert out[1]["asked"] is True and out[1]["extra"]["target"] == "the sea"


def test_r1_reply_scan_is_not_awaited():
    import asyncio
    from nodes.idle_thought import after_thought_bind as atb

    async def run():
        gate, done = asyncio.Event(), []

        async def slow():
            await gate.wait()
            done.append(1)

        async def boom():
            raise RuntimeError("scan failed")

        atb._hold_background(slow())
        atb._hold_background(boom())
        assert len(atb._bg_tasks) == 2 and not done                  # scheduled and held, nothing waited on
        await asyncio.sleep(0)
        await asyncio.sleep(0)
        gate.set()
        await asyncio.sleep(0)
        await asyncio.sleep(0)
        assert done == [1] and not atb._bg_tasks                      # ran in the background; the failure raised nowhere

    asyncio.run(run())
