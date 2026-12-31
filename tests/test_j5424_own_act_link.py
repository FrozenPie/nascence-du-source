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
    monkeypatch.setattr(m, "_PERCEPT_F", tmp_path / "percepts.jsonl")
    monkeypatch.setattr(flow_switch, "on", lambda n: n != "own_act_link_old_rule")
    m._state.update(pending=[], seen=set(), linked=None, mem={}, mem_warm=False, refused={})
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


def _asked(text, ts=7.0, family="hand:look"):
    return {"ts": ts, "family": family, "text": text, "earned": True, "asked": True}


def test_later_meeting_needs_a_deed_and_is_not_the_same_thought(link):
    scene = {"ts": 7.0, "family": "scene.wood", "text": "The rain drips off the garden leaves.", "earned": True,
             "asked": False}
    assert m.after_thought_own_act_link("The rain over the garden will never end.", "f1", "m1", [], [scene]) == 0
    arrived = dict(scene, text="Heavy rain over the garden.")                 # rule 1: it simply arrived
    assert m.after_thought_own_act_link("A new thought here.", "f2", "m2", [], [arrived]) == 0
    looked = _asked("You look out: steady rain over the garden wall.", ts=9.0)
    assert m.after_thought_own_act_link("Another thought here.", "f3", "m3", [], [looked]) == 1
    r = link()[0]
    assert (r["how"], r["claim"], r["standing"], r["rule"], r["rank"]) == (
        "I met it later", "The rain over the garden will never end.", "checked by me once", "J-6540", 0)
    assert m._state["refused"]["1 no deed"] == 2


def test_refused_best_goes_to_next_thought_and_old_line_is_not_new(link):
    import time
    now = time.time()
    m._state["mem_warm"] = True                      # the scene line below was perceived an hour before the claims
    m._remember([{"ts": now - 3600, "family": "scene.garden", "text": "Rain soaks the garden bed."}], m._state["mem"])
    assert m.after_thought_own_act_link("The rain soaks the garden bed tonight.", "f1", "m1", [], []) == 0
    assert m.after_thought_own_act_link("A cat is here.", "f2", "m2", [], []) == 0
    stale = _asked("Rain soaks the garden bed.", ts=now + 5)                    # rule 4: perceived before the claim
    assert m.after_thought_own_act_link("A thought of mine.", "f3", "m3", [], [stale]) == 0
    assert m._state["refused"] == {"4 world line not new": 1}
    one = _asked("The cat hides away; rain and cat over the garden wall path.", ts=now + 6)   # best pair shares one word
    assert m.after_thought_own_act_link("A thought of mine.", "f4", "m4", [], [one]) == 1
    r = link()[0]
    assert (r["claim_id"], r["rank"], r["matched_world"]) == ("f1", 1, "rain and cat over the garden wall path.")
    assert m._state["refused"]["5 under two shared words"] == 1


def test_failed_deed_and_asked_drops(link):
    assert m.after_thought_own_act_link("The rain over the garden will not end.", "f1", "m1", [], []) == 0
    told = {"ts": 7.0, "family": "told", "text": "I could not walk in the rain over the garden here.", "earned": True}
    assert m.after_thought_own_act_link("A thought of mine.", "f2", "m2", [], [told]) == 0
    assert m._state["refused"] == {"2 failed-deed line": 1}
    for ans in ("Nothing shows itself; whatever is there keeps still.",
                "You look around: your study, the clock on the mantel stopped.",
                "You put your question to the library and the librarian comes back with a short pile: 'The Clock' by "
                "Poe, Edgar."):
        assert m.after_thought_own_act_link("x y z.", "f3", "m3", [_deed(ans)], []) == 0
    title = _deed("You look at the book 'The Clock That Stopped', kept here on the shelf.")
    title["deed"] = "the shelf"
    assert m.after_thought_own_act_link("x y z.", "f4", "m4", [title], []) == 0


def test_old_rule_switch(link, monkeypatch):
    monkeypatch.setattr(flow_switch, "on", lambda n: True)                     # own_act_link_old_rule on
    row = {"ts": 7.0, "family": "scene.wood", "text": "The rain drips off the leaves.", "earned": True, "asked": False}
    assert m.after_thought_own_act_link("The rain will never end.", "f1", "m1", [], [row]) == 0
    again = dict(row, text="Heavy rain over the garden.")
    assert m.after_thought_own_act_link("A new thought here.", "f2", "m2", [], [again]) == 1
    r = link()[0]
    assert (r["how"], r["claim"], r["standing"], r["act"]) == (
        "I met it later", "The rain will never end.", "unchecked, mine", None)
    assert "rule" not in r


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
