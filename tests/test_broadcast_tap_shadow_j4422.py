import core  # import core BEFORE lab_env
from core import broadcast, broadcast_tap_shadow as s


def test_pure_row_and_summary():
    items = [{"content": "the garden wall was warm today", "kind": "corrected-turn", "ts": 90.0}]
    r = s.build_row("critic_prompt", items, "tell me about the garden wall", "c1", now=100.0)
    assert r["n_would"] == 1 and r["would"][0]["age_s"] == 10.0 and r["would"][0]["overlap"] == 0.5
    assert s.summary([r])["critic_prompt"]["items"] == 1
    assert s.summary([])["reply_context"]["taps"] == 0


def test_tap_does_not_consume_or_inject(tmp_path, monkeypatch):
    import time
    monkeypatch.setattr(broadcast, "_F", tmp_path / "b.json")
    monkeypatch.setattr(s, "_LOG", tmp_path / "t.jsonl")
    monkeypatch.setattr("core.profile.guard_path", lambda p: p)
    broadcast.post("something that won the stage", "corrected-turn")
    before = (tmp_path / "b.json").read_text(encoding="utf-8")

    class St:
        raw_input = "stage"; cycle_id = "x"
    s.tap("reply_context", St())
    assert (tmp_path / "b.json").read_text(encoding="utf-8") == before
    assert broadcast.consume() is not None  # live consumer still gets it
    assert len((tmp_path / "t.jsonl").read_text(encoding="utf-8").splitlines()) == 1


def test_failopen():
    s.tap("reply_context", None)
