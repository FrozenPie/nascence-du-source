"""J-5865: night arrivals stage unit tests. Fake embedder, temp dirs only: no model, no live data/."""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import night_arrivals as na  # noqa: E402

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


def _setup(tmp, hyps, arrivals):
    (tmp / "frontier.json").write_text(json.dumps({"questions": hyps}), encoding="utf-8")
    texts = {}
    for aid, text in arrivals:
        na.record_pending(aid, {"type": "book", "source_id": "s", "title": "T", "offset": 0}, len(text), data=tmp)
        texts[aid] = text
    return lambda r: texts.get(r["arrival_id"], "")


def _run(tmp, ft, **kw):
    return na.run("night", data=tmp, embed=fake_embed, fetch_text=ft, force=True, report_stage=False, **kw)


def test_off_by_default_and_nap_skips(tmp_path, monkeypatch):
    monkeypatch.delenv(na.ENV_SWITCH, raising=False)
    assert not na.enabled() and na.run("night", data=tmp_path) == {}
    assert na.run("nap", data=tmp_path, force=True)["skipped"] == "nap"
    assert not list(tmp_path.iterdir())


def test_match_queue_select_and_pointer_only_row(tmp_path):
    now = time.time()
    hyps = [{"id": "a", "q": "river stone", "status": "open", "source": "asked", "born": now - 86400 * 3},
            {"id": "b", "q": "river stone", "status": "faded", "source": "claim", "born": now - 86400 * 40},
            {"id": "c", "q": "bread law", "status": "open", "source": "asked", "born": now},
            {"id": "d", "q": "river", "status": "resolved", "source": "asked", "born": now}]
    ft = _setup(tmp_path, hyps, [("e1", "the river and the stone"), ("e2", "salt")])
    row = _run(tmp_path, ft, now=now)
    assert row["arrivals_processed"] == 2 and row["hyps_total"] == 3 and row["hyps_compared"] == 3
    assert row["pairs_above_floor"] == 2
    assert {s["hyp_id"] for s in row["selected"]} == {"a", "b"} and row["would_reset_to_waiting"] == ["b"]
    assert row["links_recorded"] == 2 and row["candidates"] == 2
    links = (tmp_path / "arrival_links.jsonl").read_text()
    assert "river stone" not in links and not (tmp_path / "arrival_queue.jsonl").exists()
    shadow = (tmp_path / "night_arrivals_shadow.jsonl").read_text()
    assert "river stone" not in shadow and len(shadow) < 3000          # ids and numbers only
    assert (tmp_path / "hypothesis_vectors.npy").exists()


def test_cache_incremental_and_faded_slice(tmp_path, monkeypatch):
    monkeypatch.setattr(na, "FADED_EMBED_SLICE", 2)
    hyps = [{"id": f"f{i}", "q": "river", "status": "faded"} for i in range(5)] + [{"id": "o", "q": "star", "status": "open"}]
    ft = _setup(tmp_path, hyps, [])
    r1 = _run(tmp_path, ft)
    assert r1["hyps_embedded_tonight"] == 3 and r1["hyps_compared"] == 3 and r1["hyps_faded_waiting_for_vector"] == 3
    r2 = _run(tmp_path, ft)
    assert r2["hyps_embedded_tonight"] == 2
    r3 = _run(tmp_path, ft)
    assert r3["hyps_embedded_tonight"] == 1 and r3["hyps_compared"] == 6
    r4 = _run(tmp_path, ft)
    assert r4["hyps_embedded_tonight"] == 0                            # everything done eventually; nothing re-embedded


def test_text_change_reembeds_only_that_entry(tmp_path):
    hyps = [{"id": "a", "q": "river", "status": "open"}, {"id": "b", "q": "star", "status": "open"}]
    ft = _setup(tmp_path, hyps, [])
    _run(tmp_path, ft)
    hyps[1]["q"] = "stone"
    (tmp_path / "frontier.json").write_text(json.dumps({"questions": hyps}), encoding="utf-8")
    assert _run(tmp_path, ft)["hyps_embedded_tonight"] == 1


def test_arrival_cap_offset_and_no_double_processing(tmp_path, monkeypatch):
    monkeypatch.setattr(na, "ARRIVALS_PER_NIGHT", 2)
    ft = _setup(tmp_path, [{"id": "a", "q": "river", "status": "open"}], [(f"e{i}", "river") for i in range(5)])
    r1 = _run(tmp_path, ft)
    assert r1["arrivals_processed"] == 2 and r1["arrivals_left_pending"] == 3
    r2 = _run(tmp_path, ft)
    r3 = _run(tmp_path, ft)
    assert (r2["arrivals_processed"], r3["arrivals_processed"]) == (2, 1)
    assert _run(tmp_path, ft)["arrivals_processed"] == 0


def test_links_recorded_all_but_surfaced_n_with_rest_and_once_per_night(tmp_path, monkeypatch):
    monkeypatch.setattr(na, "N_MORNING", 1)
    monkeypatch.setattr(na, "REST_NIGHTS", 2)
    hyps = [{"id": "hi", "q": "river stone", "status": "open"}, {"id": "lo", "q": "river stone salt", "status": "open"}]
    ft = _setup(tmp_path, hyps, [("e1", "river stone"), ("e2", "river stone")])
    r1 = _run(tmp_path, ft)
    assert r1["links_recorded"] == 4 and [s["hyp_id"] for s in r1["selected"]] == ["hi"]    # one hypothesis once, two arrivals
    r2 = _run(tmp_path, ft)                                            # hi rests; lo's older link still competes and is reached
    assert [s["hyp_id"] for s in r2["selected"]] == ["lo"] and r2["selected"][0]["waited_nights"] == 1
    r3 = _run(tmp_path, ft)                                            # both rest
    assert r3["selected"] == []
    r4 = _run(tmp_path, ft)                                            # hi rested out (night 1 + 2) and its link is still in window
    assert [s["hyp_id"] for s in r4["selected"]] == ["hi"]


def test_late_embedded_hypothesis_meets_earlier_arrivals(tmp_path, monkeypatch):
    monkeypatch.setattr(na, "FADED_EMBED_SLICE", 1)
    hyps = [{"id": "o", "q": "star", "status": "open"}, {"id": "f1", "q": "river", "status": "faded"},
            {"id": "f2", "q": "river stone", "status": "faded"}]
    ft = _setup(tmp_path, hyps, [("e1", "river")])
    r1 = _run(tmp_path, ft)
    assert r1["hyps_compared"] == 2 and r1["links_recorded"] == 1          # f1 (embedded first) met e1; f2 has no vector yet
    r2 = _run(tmp_path, ft)                                                # no new arrival: f2 embeds and meets night 1's e1
    assert r2["arrivals_processed"] == 0 and r2["late_pairs_above_floor"] == 1
    assert "f2" in (tmp_path / "arrival_links.jsonl").read_text()
    monkeypatch.setattr(na, "PENDING_KEEP_NIGHTS", 0)
    assert na._load_recent({"aidx": tmp_path / "arrivals_recent_index.json", "arec": tmp_path / "arrivals_recent.npy"}, 5)[0] == []


def test_missing_text_and_never_raises(tmp_path):
    ft = _setup(tmp_path, [{"id": "a", "q": "river", "status": "open"}], [("e1", "river")])
    row = na.run("night", data=tmp_path, embed=fake_embed, fetch_text=lambda r: "", force=True, report_stage=False)
    assert row["arrivals_text_missing"] == 1 and row["arrivals_processed"] == 0
    na.record_pending("e2", {}, 5, data=tmp_path)
    ft = lambda r: "river"
    boom = lambda t: (_ for _ in ()).throw(RuntimeError("x"))
    row = na.run("night", data=tmp_path, embed=boom, fetch_text=ft, force=True, report_stage=False)
    assert "error" in row


def test_half_written_pending_line_waits(tmp_path):
    p = tmp_path / "arrivals_pending.jsonl"
    p.write_bytes(json.dumps({"arrival_id": "x"}).encode() + bytes([10]) + b'{"arrival_id": "y"')
    rows, off, left = na._read_pending(p, 0, 10)
    assert [r["arrival_id"] for r in rows] == ["x"] and off == len(json.dumps({"arrival_id": "x"})) + 1


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-q"]))
