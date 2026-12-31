"""D-1716 / J-6676: a live-first sweep keeps a share for the oldest dormant candidates. Pure function, no model calls."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import pursuits as pu               # noqa: E402

LIVE, DORM, SAT = {"status": "active"}, {"status": "dormant"}, {"status": "saturated"}


def pairs(p, tag, start, n):
    return [(p, {"id": f"{tag}{i}", "ts": start + i}) for i in range(n)]


def picked(all_pending, n=48):
    return [i["id"] for _, i in pu._sweep_batch(all_pending, n)]


def test_reserve_takes_oldest_dormant(monkeypatch):
    monkeypatch.setattr(pu, "_flow_on", lambda name: True)
    pending = pairs(DORM, "d", 0, 30) + pairs(SAT, "s", 100, 5) + pairs(LIVE, "a", 1000, 60)
    got = picked(pending)
    assert len(got) == 48 and len(set(got)) == 48
    assert got[:8] == [f"d{i}" for i in range(8)]                    # oldest dormant, judged first
    assert got[8:] == [f"a{i}" for i in range(20, 60)]               # the rest still active, newest


def test_no_dormant_or_no_overflow(monkeypatch):
    monkeypatch.setattr(pu, "_flow_on", lambda name: True)
    assert picked(pairs(LIVE, "a", 1000, 60)) == [f"a{i}" for i in range(12, 60)]
    few = pairs(DORM, "d", 0, 3) + pairs(LIVE, "a", 1000, 4)
    assert picked(few) == ["d0", "d1", "d2", "a0", "a1", "a2", "a3"]


def test_switch_off_is_register_order(monkeypatch):
    monkeypatch.setattr(pu, "_flow_on", lambda name: False)
    pending = pairs(LIVE, "a", 1000, 3) + pairs(DORM, "d", 0, 3)
    assert picked(pending, 4) == ["a0", "a1", "a2", "d0"]
