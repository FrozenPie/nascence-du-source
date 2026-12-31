"""J-5740 harness tests: temp paths, fake model, fake embedder. No model or network call."""
import json

import pytest

import harness as h
import score as s


def fake_call_for(log):
    def call_for(seed):
        def call(system, user):
            log.append((system, user))
            return "thinking\nANSWER: A"
        return call
    return call_for


def test_arms_two_and_three_differ_only_in_notes():
    seen = {}
    for arm in h.ARMS:
        log = []
        h.run_arm(arm, "ITEM", "- (semantic, lived) a memory", fake_call_for(log)(0))
        seen[arm] = log
    assert seen["arm1"] == [(None, "ITEM")]
    assert len(seen["arm2"]) == len(seen["arm3"]) == 2
    for (sys2, u2), (sys3, u3) in zip(seen["arm2"], seen["arm3"]):
        assert sys2 == sys3 and u2 == u3.replace("- (semantic, lived) a memory", h.NOTHING)


def test_rows_score_and_resume(tmp_path):
    items, out, log = h.load_items(), tmp_path / "rows.jsonl", []
    notes = {i["item_id"]: "- note" for i in items}
    assert h.run_rows(items, h.ARMS, notes, out, fake_call_for(log)) == []
    rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 900 and len(log) == 1500
    keys = s.load_keys()
    correct, _ = s.score(rows, keys)
    assert set(s.compare(correct, keys, "arm3", "arm2")) == {k["category"] for k in keys.values()}
    log.clear()
    h.run_rows(items, h.ARMS, notes, out, fake_call_for(log))
    assert log == []


def test_failed_call_leaves_no_row(tmp_path):
    def call_for(seed):
        def call(system, user):
            raise RuntimeError("down")
        return call
    out = tmp_path / "rows.jsonl"
    failed = h.run_rows(h.load_items()[:1], ["arm1"], {}, out, call_for)
    assert len(failed) == h.SAMPLES and not out.exists()


def test_cut_or_overfull_replies_are_failures():
    ok = {"message": {"content": "x"}, "done_reason": "stop", "prompt_eval_count": 10}
    assert h.reply_text("ollama", ok, 100) == "x"
    for bad in ({**ok, "done_reason": "length"}, {**ok, "prompt_eval_count": 100}, {**ok, "message": {"content": " "}}):
        with pytest.raises(RuntimeError):
            h.reply_text("ollama", bad, 100)


def test_refuses_du_lanes():
    with pytest.raises(SystemExit):
        h.main(["run", "--base-url", "http://127.0.0.1:11433", "--model", "m", "--out", "unused"])


def test_recall_over_a_temp_store(tmp_path, monkeypatch):
    import sys
    import numpy as np
    sys.path.insert(0, str(h.CODE_ROOT))
    from core.memory import store
    if (h.CODE_ROOT / "data" / "memory" / "nascence.db").exists():
        pytest.skip("only from a worktree: retrieve() writes next to its code")
    (h.CODE_ROOT / "data").mkdir(exist_ok=True)
    vec = np.ones(384, dtype=np.float32) / np.sqrt(384.0)
    monkeypatch.setattr(store, "_embed", lambda text: vec)
    monkeypatch.setattr(store, "DB_PATH", tmp_path / "t.db")
    store.init_db()
    long_note = "a remembered thing " * 200
    store.store_fragment(content=long_note, layer="semantic", relevance=0.6, importance=0.5)
    notes = h.recall_with(store, h.load_items()[:2])
    assert all(long_note.strip() in n for n in notes.values())
