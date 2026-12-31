"""J-5597 (D-1290): a follow-line return over several sittings. Temp-path stores only; no model."""
import pytest

from core import flow_switch, follow_line as fl
from nodes.idle_thought import seed_part_follow_sittings as sit

CARGO = {"grounds": [{"origin": "lived", "age": "a day ago", "text": f"ground {i} " + "moss " * 400 + f"end {i}."}
                     for i in range(12)],
         "grounds_outcome": "found", "why": {"text": "I found moss.", "supports": "partly"}, "status": "supported"}
JUDGED = {"a": "yes"}
ENT = {"q": "does moss hold water?", "source": "claim", "kind": "question"}


@pytest.fixture
def env(tmp_path, monkeypatch):
    sw = tmp_path / "flow_switches.json"

    def switches(**kw):
        import json
        sw.write_text(json.dumps({"whole_text": True, "give_back": False, "label_seed": False, **kw}))
        flow_switch._reset_cache()

    monkeypatch.setattr(flow_switch, "_SWITCH_F", sw)
    monkeypatch.setattr(fl, "PENDING_F", tmp_path / "pending.json")
    monkeypatch.setattr(fl, "SHADOW_LOG", tmp_path / "shadow.jsonl")
    for name in ("_set_line", "_publish", "_ride"):
        monkeypatch.setattr(fl, name, lambda *a, **k: None)
    monkeypatch.setattr(fl, "FOLLOW_LINE", "live")
    _restart(monkeypatch)
    switches(return_sittings=True)
    yield switches
    flow_switch._reset_cache()


def _restart(monkeypatch):
    for name in ("_PENDING", "_DELIVERED", "_IN_HAND"):
        monkeypatch.setattr(fl, name, {})
    monkeypatch.setattr(fl, "_pending_loaded", False)


def _place(q_id="q1", cargo=CARGO):
    text = fl.render(ENT, cargo, JUDGED)
    fl._place_pending(q_id, text, ENT, cargo, JUDGED)
    return text


def test_every_ground_whole_once_across_sittings(env):
    whole = _place()
    got = []
    while True:
        d = fl.take_delivery()
        got.append(d)
        fl.settle_later("q1", "", "a thought")
        if not d["more"]:
            break
    assert len(got) > 1 and "q1" not in fl._PENDING and "q1" in fl._DELIVERED
    for _, section in fl.render_items(ENT, CARGO, JUDGED):
        n = sum(d["text"].count(section) for d in got)
        assert n == (len(got) if section.startswith("Something you") else 1)
        assert section in whole
    assert [d["text"].endswith(fl.RETURN_CLOSING) for d in got] == [False] * (len(got) - 1) + [True]


def test_no_thought_offers_the_same_sitting_again(env):
    _place()
    first = fl.take_delivery()
    assert fl.take_delivery()["text"] == first["text"]          # empty thought / cancel: nothing counted
    assert fl.return_delivery("q1", "empty_thought") is False and "q1" in fl._PENDING


def test_restart_goes_on_from_the_next_sitting(env, monkeypatch):
    _place()
    first = fl.take_delivery()
    fl.settle_later("q1", "", "t")
    second = fl.take_delivery()
    _restart(monkeypatch)
    again = fl.take_delivery()
    assert again["text"] == second["text"] != first["text"]


def test_started_return_goes_first_and_survives_cap_and_ttl(env, monkeypatch):
    _place("q1")
    fl.take_delivery()
    fl.settle_later("q1", "", "t")
    fl._PENDING["q0"] = dict(fl._PENDING["q1"], ts=0.0, sittings=None)
    monkeypatch.setattr(fl, "_expire_stale", lambda now=None: None)
    assert fl.take_delivery()["q_id"] == "q1"
    assert min(fl._PENDING, key=lambda k: sit.push_out_order(fl._PENDING[k])) == "q0"
    rec = fl._PENDING["q1"]
    assert sit.age_from(rec) == rec["sittings"]["last_met"]


def test_switch_off_midway_gives_the_whole_return(env):
    whole = _place()
    fl.take_delivery()
    fl.settle_later("q1", "", "t")
    env(return_sittings=False)
    d = fl.take_delivery()
    assert d["text"] == whole and "more" not in d and fl._PENDING == {}


def test_short_return_and_switch_off_are_as_before(env):
    short = dict(CARGO, grounds=CARGO["grounds"][:1])
    text = _place(cargo=short)
    d = fl.take_delivery()
    assert d == {"q_id": "q1", "text": text, "source": "claim", "q": ENT["q"]} and fl._PENDING == {}


def test_oversize_section_sits_alone_whole():
    assert sit.pack(["a" * 20, "b", "c"], 10) == [["a" * 20], ["b", "c"]]
