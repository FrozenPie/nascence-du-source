"""J-6077 (F-7009): seed_capture rows carry the moment id and the system-prompt hash; more parts are typed; the
hold_filter keep rule is unchanged. Temp files only, no model call."""
import json

import pytest

from core import flow_switch, percept_ledger
from nodes.idle_thought import seed_part_gate as G


@pytest.fixture
def env(tmp_path, monkeypatch):
    on = {"seed_capture"}
    monkeypatch.setattr(flow_switch, "on", lambda name: name in on)
    monkeypatch.setattr(G, "_CAPTURE_F", tmp_path / "seed_capture.jsonl")
    monkeypatch.setattr(percept_ledger, "peek", lambda: [])
    G._waiting.clear()

    def rows():
        f = tmp_path / "seed_capture.jsonl"
        return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines()] if f.exists() else []
    yield on, rows
    G._waiting.clear()


def _ctx(**kw):
    return dict({"cycle_id": "c1", "_sysp": None, "_moment_source": "percept", "defer_row": True}, **kw)


def test_row_is_completed_with_mid_and_system_hash(env):
    on, rows = env
    mid = G.seed_part_reserve_mid()
    parts = ["Your current mood: low in tone, steady."]
    assert G.seed_part_gate(parts, _ctx(mid=mid)) is parts
    assert rows() == []                                   # waits for the system prompt
    assert G.seed_part_system_text("I am me.") == "I am me."
    (row,) = rows()
    assert row["mid"] == mid and len(mid) == 16
    assert row["sysp_sha"] and row["sysp_len"] == 8
    assert row["cycle_id"] == "c1" and row["moment_source"] == "percept"
    assert row["parts"][0]["source_class"] == "system_generated"


def test_a_row_whose_prompt_was_never_built_is_written_next_tick(env):
    on, rows = env
    G.seed_part_gate(["a"], _ctx(mid="m1"))
    G.seed_part_gate(["b"], _ctx(mid="m2"))
    G.seed_part_system_text("sys")
    assert [(r["mid"], r["sysp_sha"] is None) for r in rows()] == [("m1", True), ("m2", False)]


def test_capture_off_reserves_nothing_and_writes_nothing(env):
    on, rows = env
    on.clear()
    assert G.seed_part_reserve_mid() is None
    G.seed_part_gate(["a"], _ctx())
    G.seed_part_system_text("sys")
    assert rows() == []


def test_new_wordings_are_role_other_so_hold_keeps_what_it_kept(env):
    for prefix, _name, _cls in G._PREFIX_OTHER:
        assert G.classify(prefix + "x")["role"] == "other", prefix
    assert G.classify("Something you wondered earlier: x")["role"] == "support"   # the first table still wins
    assert G.classify("\n\n  A restlessness is creeping in -- x")["name"] == "boredom_note"
    assert G.classify("a line nobody knows")["source_class"] == G.UNCLASSIFIED
    on, _rows = env
    on.add("hold_filter")
    parts = ["What I was just thinking: ", "What you were just thinking: t", "Your current mood: good.",
             "A recent dream: sea", "Something you held after reading 'x': y", "A lingering line"]
    assert G.seed_part_gate(parts, _ctx(held=True)) == ["What you were just thinking: t"]


