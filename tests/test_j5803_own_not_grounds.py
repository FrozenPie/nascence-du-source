"""J-5803 (D-1350): Du's own writing is not a ground for his question. Temp-path stores only; no model."""
import asyncio

import pytest

from core import evidence_recall, flow_switch, follow_line as fl, follow_own_material as own
from nodes.idle_thought import seed_part_follow_sittings as sit

ENT = {"q": "does moss hold water?", "source": "claim", "kind": "question"}


def _ep(i, origin, text):
    return {"fragment_id": f"f{i}", "origin": origin, "content": text, "timestamp": 0.0}


NOTE = "[My study note: 'Moss'] I have learned that moss " + "drinks " * 900 + "end-of-note."
BOOK = "[From 'Mosses'] A cushion of moss " + "holds " * 900 + "end-of-book."


@pytest.fixture
def env(tmp_path, monkeypatch):
    sw = tmp_path / "flow_switches.json"

    def switches(**kw):
        import json
        sw.write_text(json.dumps({"whole_text": True, "give_back": False, "label_seed": False,
                                  "own_not_grounds": True, **kw}))
        flow_switch._reset_cache()

    monkeypatch.setattr(flow_switch, "_SWITCH_F", sw)
    monkeypatch.setattr(fl, "PENDING_F", tmp_path / "pending.json")
    monkeypatch.setattr(fl, "SHADOW_LOG", tmp_path / "shadow.jsonl")
    for name in ("_set_line", "_publish", "_ride"):
        monkeypatch.setattr(fl, name, lambda *a, **k: None)
    monkeypatch.setattr(fl, "FOLLOW_LINE", "live")
    for name in ("_PENDING", "_DELIVERED", "_IN_HAND"):
        monkeypatch.setattr(fl, name, {})
    monkeypatch.setattr(fl, "_pending_loaded", False)
    switches()
    yield switches
    flow_switch._reset_cache()


def _stop(monkeypatch, episodes):
    async def gather(*a, **k):
        return {"episodes": episodes, "outcome": "found"}
    monkeypatch.setattr(evidence_recall, "gather", gather)
    return asyncio.run(fl._stop_grounds(ENT["q"], None))


def test_own_moves_out_of_grounds_and_is_shown_whole_labelled(env, monkeypatch):
    cargo = _stop(monkeypatch, [_ep(1, "study", NOTE), _ep(2, "reading", BOOK),
                                _ep(3, "lived", "[Travis said to me] moss is wet")])
    assert [g["origin"] for g in cargo["grounds"]] == ["reading", "lived"]
    text = fl.render(ENT, cargo, {"a": "yes"})
    assert "end-of-note." in text and "end-of-book." in text
    assert "does not support the question (source: your study note" in text
    assert "In study" not in text


def test_nothing_but_own_says_so_and_is_not_deferred(env, monkeypatch):
    cargo = _stop(monkeypatch, [_ep(1, "study", NOTE)])
    assert cargo["grounds"] == [] and cargo["grounds_outcome"] == own.OWN_ONLY
    assert not fl.grounds_unclear(cargo["grounds_outcome"], 0, 10_000.0)
    text = fl.render(ENT, cargo, {"a": "no"})
    assert own.NOTHING_OUTSIDE in text and "end-of-note." in text and text.endswith(fl.RETURN_CLOSING)
    assert "Your past holds little" not in text


def test_switch_off_is_unchanged(env, monkeypatch):
    env(own_not_grounds=False)
    cargo = _stop(monkeypatch, [_ep(1, "study", NOTE)])
    assert len(cargo["grounds"]) == 1 and "own" not in cargo
    assert "In study" in fl.render(ENT, cargo, {"a": "yes"})


def test_touch_marks_own_musing(env):
    cargo = {"grounds": [], "grounds_outcome": "empty", "own_split": True,
             "connections": {"know": [{"origin": "gist", "text": "Stillness suggests fear is a choice."}]}}
    assert "It touches: (your own earlier musing, not checked, not support) Stillness" in fl.render(ENT, cargo, {})


def test_sittings_carry_every_passage_whole_with_its_label(env, monkeypatch):
    env(return_sittings=True)
    cargo = _stop(monkeypatch, [_ep(i, "study", NOTE.replace("learned that", f"learned {i} that").replace("end-of-note", f"note-{i}")) for i in range(4)]
                  + [_ep(9, "reading", BOOK)])
    judged = {"a": "yes"}
    fl._place_pending("q1", fl.render(ENT, cargo, judged), ENT, cargo, judged)
    got = []
    while True:
        d = fl.take_delivery()
        got.append(d["text"])
        if not sit.met("q1"):
            break
    joined = " ".join(got)
    assert len(got) > 1
    assert all(joined.count(f"note-{i}.") == 1 for i in range(4)) and joined.count("end-of-book.") == 1
    assert joined.count("does not support the question") == 4
