"""D-1464 / J-5941: the commitment 'achieved' judge runs in sleep. Temp paths only; stubbed model call."""
import asyncio
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import achieved_night as an          # noqa: E402
from core import commitment_ledger as cl       # noqa: E402
from core import model_client as mc            # noqa: E402

DEED = "wrote the letter about garden river stones " + "and more " * 80


@pytest.fixture
def env(tmp_path, monkeypatch):
    state = {"asleep": False, "verdict": "fulfilled", "calls": [], "ens": [{"origin": "x", "content": DEED, "ts": 1}]}
    for name, value in (("_DIR", tmp_path), ("_LEDGER", tmp_path / "l.jsonl"), ("_ACHIEVED_SHADOW_LOG", tmp_path / "s.jsonl"), ("_ACTIVE", tmp_path / "active.json"),
                        ("STAND_KIND_GATES_ACHIEVEMENT", False), ("_log_event", lambda *a, **k: None),
                        ("_stakes", lambda *a, **k: None), ("_dw_text", lambda cid: ""), ("_achieved_sem", None),
                        ("_recent_enactments", lambda since: state["ens"]), ("_flow_on", lambda n: n == "whole_text")):
        monkeypatch.setattr(cl, name, value)
    from core import closure
    monkeypatch.setattr(closure, "run_in_thread", lambda *a: None)
    monkeypatch.setattr(an, "NIGHT_DIR", tmp_path / "night")
    monkeypatch.setattr(an, "JUDGE_AT_NIGHT", True)
    monkeypatch.setattr(an, "_asleep_for_judging", lambda: state["asleep"])
    monkeypatch.setattr(an, "_retry_after", 0.0)

    async def call(lane, system, user, **kw):
        state["calls"].append(user)
        if state["verdict"] is None:
            raise ValueError("all servers exhausted: ")
        return {"verdict": state["verdict"], "why": "w"}
    monkeypatch.setattr(mc, "call_node_json", call)
    cl._judge_verdicts.clear(); cl._judge_pending.clear()
    return state


def stand():
    return [{"id": "S1", "statement": "write the letter about garden river stones", "scope": "", "load_bearing": True,
             "held_since": 0, "scans": 3}]


def waiting():
    return list(an.folder().glob("*.wait.json"))


def test_day_queues_once_and_holds_night_judges_day_retires(env):
    for t in (100.0, 101.0, 5000.0):
        assert len(cl._check_achievements(stand(), "c", t)) == 1
    assert len(waiting()) == 1 and not env["calls"] and asyncio.run(an.drain()) == 0
    assert json.loads(waiting()[0].read_text(encoding="utf-8"))["full"]["deed"] == DEED
    env["asleep"] = True
    assert asyncio.run(an.drain()) == 1
    assert env["calls"][0].endswith(DEED)                       # whole text to the judge
    env["ens"] = []                                             # the deed has left the recent window
    assert cl._check_achievements(stand(), "c", 9000.0) == []
    assert len(cl._check_achievements(stand(), "c", 9001.0)) == 0   # unsaved active set: applied again
    assert cl._check_achievements([], "c", 9002.0) == []


def test_no_is_settled_across_restarts(env):
    env["verdict"] = "not_fulfilled"
    cl._check_achievements(stand(), "c", 1.0)
    env["asleep"] = True
    assert asyncio.run(an.drain()) == 1
    cl._judge_verdicts.clear()                                  # restart
    assert len(cl._check_achievements(stand(), "c", 2.0)) == 1 and not waiting() and len(env["calls"]) == 1


def test_judge_failure_stays_queued(env, monkeypatch):
    monkeypatch.setattr(an, "NIGHT_MAX_TRIES", 2)
    env["verdict"], env["asleep"] = None, True
    cl._check_achievements(stand(), "c", 1.0)
    for _ in range(3):
        assert asyncio.run(an.drain()) == 0
        assert len(cl._check_achievements(stand(), "c", 9999.0)) == 1 and len(waiting()) == 1


def test_gone_stand_is_set_aside_without_a_call_and_asked_again(env, tmp_path, monkeypatch):
    from core import achieved_ask_cap as cap
    monkeypatch.setenv("NASCENCE_ACHIEVED_ASK_CAP", "1")
    monkeypatch.setattr(cap, "STATE_PATH", tmp_path / "cap.json")
    monkeypatch.setattr(cap, "CAP_DEEDS", 1)
    env["asleep"] = True
    cl._check_achievements(stand(), "c", 1.0)
    for unreadable in (None, "{", "[]"):                        # no set, a torn file, nothing held: skip nothing
        if unreadable is not None:
            (tmp_path / "active.json").write_text(unreadable, encoding="utf-8")
        monkeypatch.setattr(an, "_retry_after", 0.0)
        env["verdict"] = None
        assert asyncio.run(an.drain()) == 0 and len(waiting()) == 1
    env["calls"].clear()
    (tmp_path / "active.json").write_text(json.dumps([{"id": "other"}]), encoding="utf-8")
    assert asyncio.run(an.drain()) == 0 and not env["calls"] and not waiting()
    assert len(list(an.folder().glob("*.gone.json"))) == 1 and an.known("S1", DEED[:160]) is None
    cl._judge_verdicts.clear()                                  # restart
    cl._check_achievements(stand(), "c", 2.0)                   # the stand returns: the cap does not block it
    assert len(waiting()) == 1
