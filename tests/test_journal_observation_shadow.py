import asyncio
import json
import tempfile
from pathlib import Path

import core
from core import journal_observation_shadow as s, left_lane
from core.memory import store

ROOT = Path(__file__).resolve().parent.parent


def test_grade_pending_stubbed(monkeypatch):
    assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
    d = Path(tempfile.mkdtemp())
    # J-5576: the invention backstop reads the memory store; give it an empty temp one, never the tree's nascence.db
    monkeypatch.setattr(store, "DB_PATH", d / "nascence.db")
    store.init_db()
    src, log = d / "src.jsonl", d / "log.jsonl"
    rows = [{"ts": 1.0, "target": "shore", "scene": "green sea glass on sand", "entry": "A grey stone.", "impulse_in_prompt": False},
            {"ts": 2.0, "target": "cat", "scene": "", "entry": "x"}]
    src.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    calls = []

    async def fake(gist, sources):
        calls.append(sources)
        return {"faithful": 0.4, "feedback": "f", "invented": ["grey"]}
    orig = left_lane.grade_gist_faithfulness
    left_lane.grade_gist_faithfulness = fake
    try:
        r = asyncio.run(s.grade_pending(10, src, log))
        r2 = asyncio.run(s.grade_pending(10, src, log))
    finally:
        left_lane.grade_gist_faithfulness = orig
    assert r["graded_now"] == 1 and calls == [["green sea glass on sand"]]
    assert r2["graded_now"] == 0 or r2["pending_before"] == 1   # empty-scene row stays ungradable
    st = s.status(log)
    assert st["graded"] == 1 and st["mean_faithful"] == 0.4 and st["low_faithful_n"] == 1


def test_fail_open():
    async def boom(g, x):
        raise RuntimeError("x")
    orig = left_lane.grade_gist_faithfulness
    left_lane.grade_gist_faithfulness = boom
    try:
        assert asyncio.run(s.grade_row({"entry": "a", "scene": "b"}, Path(tempfile.mkdtemp()) / "l.jsonl")) is None
    finally:
        left_lane.grade_gist_faithfulness = orig
    assert s.status(Path("nonexistent.jsonl")) == {"graded": 0}
