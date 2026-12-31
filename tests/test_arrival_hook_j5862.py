"""J-5862: arrival hook unit tests. A fake embedder and temp files only: no model, no live data/."""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import arrival_hook as ah  # noqa: E402

WORDS = ["river", "stone", "mind", "star", "salt", "cat", "bread", "law"]


def fake_embed(texts):
    out = []
    for t in texts:
        v = np.zeros(len(WORDS), dtype=np.float32)
        for i, w in enumerate(WORDS):
            v[i] = (t or "").lower().count(w)
        n = np.linalg.norm(v)
        out.append(v / n if n else None)
    return out


def _frontier(tmp, entries, name="f.json"):
    p = tmp / name
    p.write_text(json.dumps({"questions": entries}), encoding="utf-8")
    return p


def _reset():
    ah._index.update(sig=None, vec={}, hyps=[])


def test_floor_all_above_no_topn_and_states(tmp_path):
    _reset()
    now = time.time()
    ents = [{"id": f"q{i}", "q": "river stone", "status": s, "source": "asked", "born": now - 86400 * 40}
            for i, s in enumerate(["open", "faded", "parked", "resolved", "merged", "set_down"])]
    ents.append({"id": "far", "q": "bread law", "status": "open", "source": "claim", "born": now})
    f = _frontier(tmp_path, ents)
    row = ah.match_arrival("a1", {"type": "book"}, "the river and the stone", now=now, frontier=f,
                           archive=tmp_path / "none.json", embed=fake_embed)
    ids = {m["id"] for m in row["matches"]}
    assert ids == {"q0", "q1", "q2", "q5"}          # resolved and merged excluded, faded/parked/set_down counted, far one below floor
    assert row["floor"] == ah.FLOOR and row["hyps_total"] == 5
    assert all(m["sim"] >= ah.FLOOR for m in row["matches"])
    assert {m["status"] for m in row["matches"]} == {"open", "faded", "parked", "set_down"}
    assert row["matches"][0]["age_days"] == 40.0


def test_incremental_refresh_embeds_only_new(tmp_path):
    _reset()
    calls = []

    def counting(texts):
        calls.append(len(texts))
        return fake_embed(texts)
    f = _frontier(tmp_path, [{"id": "a", "q": "river", "status": "open"}])
    ah.match_arrival("x", {}, "river", frontier=f, archive=tmp_path / "n.json", embed=counting)
    assert calls == [1, 1]                          # one hypothesis, one arrival
    ah.match_arrival("y", {}, "river", frontier=f, archive=tmp_path / "n.json", embed=counting)
    assert calls == [1, 1, 1]                       # unchanged file: no re-embed of hypotheses
    time.sleep(0.01)
    f = _frontier(tmp_path, [{"id": "a", "q": "river", "status": "open"}, {"id": "b", "q": "stone", "status": "open"}])
    r = ah.match_arrival("z", {}, "river", frontier=f, archive=tmp_path / "n.json", embed=counting)
    assert r["embedded_new"] == 1 and calls[-2] == 1  # only b embedded


def test_archive_counts_and_main_wins(tmp_path):
    _reset()
    f = _frontier(tmp_path, [{"id": "a", "q": "river", "status": "open"}])
    a = _frontier(tmp_path, [{"id": "a", "q": "star", "status": "faded"}, {"id": "c", "q": "river", "status": "faded"}], "arc.json")
    row = ah.match_arrival("x", {}, "river", frontier=f, archive=a, embed=fake_embed)
    assert {m["id"] for m in row["matches"]} == {"a", "c"} and row["hyps_total"] == 2


def test_never_raises_and_records_error(tmp_path):
    _reset()

    def boom(texts):
        raise RuntimeError("x")
    row = ah.match_arrival("x", {}, "river", frontier=_frontier(tmp_path, [{"id": "a", "q": "r", "status": "open"}]),
                           archive=tmp_path / "n.json", embed=boom)
    assert "error" in row and row["matches"] == []


def test_waking_hook_only_records_and_is_gated(tmp_path, monkeypatch):
    from core import night_arrivals as na
    monkeypatch.setattr(na, "_DATA", tmp_path)
    monkeypatch.delenv(na.ENV_SWITCH, raising=False)
    ah.on_reading_sitting("a", "b", "t", 0, "text")
    assert not (tmp_path / "arrivals_pending.jsonl").exists()      # off: nothing written
    monkeypatch.setenv(na.ENV_SWITCH, "1")
    ah.on_reading_sitting("a", "b", "t", 7, "some whole text")
    rows = [json.loads(x) for x in (tmp_path / "arrivals_pending.jsonl").read_text().splitlines()]
    assert len(rows) == 1 and rows[0]["arrival_id"] == "a" and rows[0]["chars"] == 15 and rows[0]["source"]["offset"] == 7
    assert "text" not in rows[0] and rows[0]["text_ref"]["id"] == "a"   # a pointer, not a copy or a cut


def test_append_row(tmp_path):
    out = tmp_path / "o.jsonl"
    ah._append({"a": 1}, out)
    ah._append({"a": 2}, out)
    assert [json.loads(x)["a"] for x in out.read_text().splitlines()] == [1, 2]


def test_parts_cover_whole_text():
    tok = lambda s: {"input_ids": s.split()}       # one token per word
    text = " ".join(f"w{i}" for i in range(400))
    parts = ah._parts_of(tok, text)
    assert len(parts) > 1 and " ".join(parts) == text


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-q"]))
