import core  # import core BEFORE lab_env
import json
from pathlib import Path

from core import hands


def _rows(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines()]


def test_trace_logs_live_standpoint(tmp_path, monkeypatch):
    assert str(Path(core.__file__).resolve()).startswith(str(Path(__file__).resolve().parents[1]))
    monkeypatch.setattr(hands, "_DATA", tmp_path)
    monkeypatch.setattr(hands, "_TRACE", tmp_path / "hands_trace.jsonl")
    from core import locomotion
    seen = {}
    monkeypatch.setattr(locomotion, "position_standpoint",
                        lambda room=None: seen.setdefault("room", room) and "at_the_tideline")
    hands.trace("c1", "t", "i", "observe", "x", set(), location="shore")
    r = _rows(tmp_path / "hands_trace.jsonl")[0]
    assert r["standpoint"] == "at_the_tideline" and r["location"] == "shore" and seen["room"] == "shore"


def test_trace_standpoint_fail_open(tmp_path, monkeypatch):
    monkeypatch.setattr(hands, "_DATA", tmp_path)
    monkeypatch.setattr(hands, "_TRACE", tmp_path / "hands_trace.jsonl")
    from core import locomotion

    def boom(room=None):
        raise RuntimeError("x")
    monkeypatch.setattr(locomotion, "position_standpoint", boom)
    hands.trace("c2", "t", "i", "observe", "x", set(), location="shore")
    r = _rows(tmp_path / "hands_trace.jsonl")[0]
    assert r["standpoint"] == "" and r["act_kind"] == "observe"


def test_trace_none_standpoint_is_empty(tmp_path, monkeypatch):
    monkeypatch.setattr(hands, "_DATA", tmp_path)
    monkeypatch.setattr(hands, "_TRACE", tmp_path / "hands_trace.jsonl")
    from core import locomotion
    monkeypatch.setattr(locomotion, "position_standpoint", lambda room=None: None)
    hands.trace("c3", "t", "i", "observe", "x", set(), location="")
    assert _rows(tmp_path / "hands_trace.jsonl")[0]["standpoint"] == ""
