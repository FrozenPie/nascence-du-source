"""J-5424: the own-act link record. Fake embedder, temp paths, no live store."""
import asyncio
import json

import numpy as np
import pytest

from core import flow_switch
from nodes.idle_thought import after_thought_own_act_link as m

_WORDS = ["clock", "rain", "cat", "wrist"]


def _fake(texts):
    v = np.array([[1.0 if w in t.lower() else 0.0 for w in _WORDS] + [0.01] for t in texts])
    return v / np.linalg.norm(v, axis=1, keepdims=True)


@pytest.fixture
def link(tmp_path, monkeypatch):
    q = {"id": "q1", "q": "Has the clock stopped?", "source": "asked", "status": "open", "born": 1.0,
         "asked_by": {"train_id": "t"}}
    dreamt = dict(q, id="q2", source="dream")
    (tmp_path / "f.json").write_text(json.dumps({"questions": [q, dreamt]}), encoding="utf-8")
    monkeypatch.setattr(m, "_FRONTIER_F", tmp_path / "f.json")
    monkeypatch.setattr(m, "_LINK_F", tmp_path / "links.jsonl")
    monkeypatch.setattr(m, "_encode", _fake)
    monkeypatch.setattr(flow_switch, "on", lambda n: True)
    m._state.update(pending=[], seen=set(), linked=None)
    m._state["window"].clear()
    return lambda: [json.loads(x) for x in (tmp_path / "links.jsonl").read_text(encoding="utf-8").splitlines()]


def _deed(answer, hand="look.answer"):
    return {"ts": 5.0, "answer": answer, "hand": hand, "deed": "the clock", "place": "study", "engine": "sensorium"}


def test_question_deed_then_next_thought(link):
    long = "The clock on the mantel has stopped. " * 40
    assert m.after_thought_own_act_link("I look at it now.", "f1", "m1", [_deed(long)], []) == 1
    assert m.after_thought_own_act_link("So it stopped, then.", "f2", "m2", [_deed(long)], []) == 0
    first, after = link()
    assert (first["how"], first["claim_id"], first["answer"], first["standing"]) == (
        "I asked", "q1", long, "checked by me once")
    assert (after["id"], after["thought"]) == (first["id"], "So it stopped, then.")


def test_lookup_is_told_to_me(link):
    m.after_thought_own_act_link("x y z.", "f1", "m1", [_deed("The library says the clock stopped.", "ask")], [])
    assert link()[0]["standing"] == "told to me" and link()[0]["source"] == "ask"


def test_later_meeting_not_the_same_thought(link):
    row = {"ts": 7.0, "family": "scene.wood", "text": "The rain drips off the leaves.", "earned": True, "asked": False}
    assert m.after_thought_own_act_link("The rain will never end.", "f1", "m1", [], [row]) == 0
    again = dict(row, text="Heavy rain over the garden.")
    assert m.after_thought_own_act_link("A new thought here.", "f2", "m2", [], [again]) == 1
    r = link()[0]
    assert (r["how"], r["claim"], r["standing"], r["act"]) == (
        "I met it later", "The rain will never end.", "unchecked, mine", None)


def test_switch_off_and_bind_call(link, monkeypatch):
    from nodes.idle_thought import after_thought_bind as bind
    monkeypatch.setattr(flow_switch, "on", lambda n: False)
    assert m.after_thought_own_act_link("The rain falls here.", "f1") == 0
    seen = []
    monkeypatch.setattr(flow_switch, "on", lambda n: n == "own_act_link")
    monkeypatch.setattr(m, "after_thought_own_act_link", lambda *a: seen.append(a[0]))

    async def go():
        await bind.after_thought_bind("t", "f")
        await asyncio.gather(*list(bind._bg_tasks))
    asyncio.run(go())
    assert seen == ["t"]
