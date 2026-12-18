"""D-1449 / J-5919: the Follow Line's judging waits for sleep. Temp paths only; stops and judge are fakes."""
import asyncio
import json

import pytest

from core import follow_line as fl
from core import coupling_rides as cr

LONG = "a ground kept whole. " * 600
SKIP = {"a": "yes", "b": "yes", "c": "no", "a_how": "agreed", "b_how": "agreed", "c_how": "agreed"}
DOWN = {"a": "unclear", "b": "unclear", "c": "unclear", "a_how": "unavailable", "b_how": "unavailable", "c_how": "unavailable"}


@pytest.fixture
def line(tmp_path, monkeypatch):
    state = {"asleep": False, "judged": [], "verdict": SKIP, "grounds": True, "n": 0}
    monkeypatch.setattr(fl, "NIGHT_DIR", tmp_path / "night")
    monkeypatch.setattr(fl, "SHADOW_LOG", tmp_path / "shadow.jsonl")
    monkeypatch.setattr(fl, "PENDING_F", tmp_path / "pending.json")
    monkeypatch.setattr(fl, "JUDGE_AT_NIGHT", True)
    monkeypatch.setattr(fl, "FOLLOW_LINE", "live")
    monkeypatch.setattr(fl, "_PENDING", {})
    monkeypatch.setattr(fl, "_pending_loaded", True)
    monkeypatch.setattr(fl, "_night_retry_after", 0.0)
    monkeypatch.setattr(fl, "_night_task", None)
    monkeypatch.setattr(fl, "_asleep_for_judging", lambda: state["asleep"])
    monkeypatch.setattr(fl, "_set_line", lambda *a, **k: None)
    monkeypatch.setattr(fl, "_record_return_sources", lambda *a, **k: None)
    monkeypatch.setattr(fl, "_fr_call", lambda *a, **k: None)
    monkeypatch.setattr(fl, "board", lambda *a, **k: None)
    monkeypatch.setattr(cr, "publish", lambda *a, **k: None)
    monkeypatch.setattr(fl, "_entry", lambda q_id: {"id": q_id, "q": f"why does {q_id} happen at night?",
                                                    "source": "asked", "kind": "question"})

    async def grounds(q, train_id):
        g = [{"origin": "lived", "text": LONG}] if state["grounds"] else []
        return {"grounds": g, "grounds_outcome": "found" if g else "empty"}

    async def why(q, g):
        return {"text": "I saw it." if g else "", "cites": [], "supports": "yes", "skipped": "" if g else "no-grounds"}

    async def cons(q, g, w):
        return []

    async def own(q):
        return {}

    async def conn(q):
        return {}

    async def against(q, g):
        return {"text": "", "cites": [], "scope": ""}

    async def judge(q, cargo, q_id=""):
        state["judged"].append(q_id)
        state.setdefault("seen_ground", cargo["grounds"][0]["text"])
        if state.get("wake_after") == len(state["judged"]):
            state["asleep"] = False
        return dict(state["verdict"])

    for name, fn in [("_stop_grounds", grounds), ("_stop_why", why), ("_stop_consequences", cons),
                     ("_stop_own_test", own), ("_stop_connections", conn), ("_stop_against", against),
                     ("_judge", judge)]:
        monkeypatch.setattr(fl, name, fn)
    return state


def _queue(n):
    for i in range(n):
        asyncio.run(fl.run(f"q{i:02d}"))
        # name order is the queue order; keep the millisecond stamps apart
        import time
        time.sleep(0.002)


def test_awake_runs_are_queued_not_judged(line):
    _queue(3)
    assert line["judged"] == [] and fl._PENDING == {}
    assert len(fl._night_files("wait")) == 3
    assert asyncio.run(fl.night_drain()) == 0          # awake: nothing is judged
    rec = json.loads(fl._night_files("wait")[0].read_text(encoding="utf-8"))
    assert rec["cargo"]["grounds"][0]["text"] == LONG


def test_sleep_judges_in_order_and_release_fills_only_free_room(line):
    n = fl.PENDING_CAP + 3
    _queue(n)
    line["asleep"] = True
    assert asyncio.run(fl.night_drain()) == n
    assert line["judged"] == [f"q{i:02d}" for i in range(n)]
    assert line["seen_ground"] == LONG
    assert fl._PENDING == {} and len(fl._night_files("ready")) == n
    line["asleep"] = False
    assert fl._night_release() == fl.PENDING_CAP
    assert sorted(fl._PENDING) == [f"q{i:02d}" for i in range(fl.PENDING_CAP)]
    assert len(fl._night_files("ready")) == 3
    assert fl._night_release() == 0 and len(fl._PENDING) == fl.PENDING_CAP    # nothing pushed out


def test_a_wake_stops_the_next_run(line):
    _queue(4)
    line["asleep"], line["wake_after"] = True, 2
    assert asyncio.run(fl.night_drain()) == 2
    assert len(fl._night_files("wait")) == 2


def test_judges_down_keeps_the_head_then_gives_up_as_unclear(line):
    _queue(2)
    line["asleep"], line["verdict"] = True, DOWN
    for _ in range(fl.NIGHT_MAX_TRIES - 1):
        assert asyncio.run(fl.night_drain()) == 0
    assert len(fl._night_files("wait")) == 2 and set(line["judged"]) == {"q00"}
    assert asyncio.run(fl.night_drain()) == 1          # q00 comes back unclear; q01 starts its own tries
    assert len(fl._night_files("ready")) == 1 and len(fl._night_files("wait")) == 1


def test_nothing_to_judge_is_finished_at_once(line):
    line["grounds"] = False
    asyncio.run(fl.run("q00"))
    assert fl._night_files("wait") == [] and "q00" in fl._PENDING


def test_unwritable_queue_judges_now(line, monkeypatch):
    def boom(*a, **k):
        raise OSError("disk")
    monkeypatch.setattr(fl, "_night_write", boom)
    asyncio.run(fl.run("q00"))
    assert line["judged"] == ["q00"] and "q00" in fl._PENDING


def test_tick_starts_one_drain_while_asleep(line):
    _queue(2)
    line["asleep"] = True

    async def go():
        fl.night_tick()
        first = fl._night_task
        fl.night_tick()
        assert fl._night_task is first
        await first

    asyncio.run(go())
    assert line["judged"] == ["q00", "q01"]
