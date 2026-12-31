import core  # import core BEFORE lab_env
from core import skill_recipes_shadow as s


def test_pure():
    ok = [{"hand": "gather", "answer": "You gather kindling."}, {"hand": "fire", "answer": "The fire catches."}]
    r = s.build_recipe(ok, "garden", "act")
    assert r["key"] == "gather>fire" and r["outcome"] == "ok"
    assert s.build_recipe(ok[:1]) is None
    assert s.build_recipe(ok + [{"hand": "x", "answer": "It will not draw."}]) is None
    out = s.recurrence([r, r, s.build_recipe(ok[::-1])])
    assert out["distinct"] == 2 and out["rows_in_repeated_seq"] == 2


def test_record_failopen(tmp_path, monkeypatch):
    monkeypatch.setattr(s, "_LOG", tmp_path / "x.jsonl")
    s.record(None)  # never raises
