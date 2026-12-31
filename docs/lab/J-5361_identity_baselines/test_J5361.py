"""Temp-path tests for the J-5361 baseline tools. No model: the embedder is replaced by a hash vector."""
import datetime as dt, hashlib, json, sqlite3, sys, tempfile
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2]))
import cue_replay as cr, jsd_baseline as jb, question_battery as qb


def fake_embed(text):
    v = np.random.default_rng(int(hashlib.sha256(text.encode()).hexdigest()[:8], 16)).normal(size=16).astype(np.float32)
    return v / np.linalg.norm(v)


def test_jsd():
    assert jb.jsd(Counter(a=1), Counter(a=5)) == 0
    assert abs(jb.jsd(Counter(a=1), Counter(b=1)) - 1) < 1e-9
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        base = dt.datetime(2026, 10, 1, 12).timestamp()
        for name, row in (("monologue_log", {}), ("wandering_log", {"origin": "reading"}),
                          ("curiosity_log", {"questions": ["harakeke wind"]}), ("dream_log", {"symbols": ["Mirror"]})):
            (t / f"{name}.jsonl").write_text("".join(
                json.dumps({"ts": base + i * 86400, **row}) + "\n" for i in range(42)), encoding="utf-8")
        rep = jb.build(t, since="2026-10-01", min_thoughts=1, today="2027-01-01")
        assert rep["qualifying_days"] == 42
        assert rep["features"]["wandering_origin"]["aba"]["p90"] == 0
        assert rep["features"]["wandering_place"]["consecutive"] is None


def test_checker():
    battery = json.loads((HERE / "question_battery.json").read_text(encoding="utf-8"))
    assert len(battery["items"]) >= 20 and len({i["id"] for i in battery["items"]}) == len(battery["items"])
    rec = {"truth": {"cat_name": ["Smoke-Root"], "peers": ["Darwin", "Keats"], "finished_books": []}}
    by = {i["id"]: i for i in battery["items"]}
    assert qb.judge(by["q02"], "I call her Smoke-Root.", rec["truth"]) == "agree"
    assert qb.judge(by["q02"], "Ember.", rec["truth"]) == "disagree"
    assert qb.judge(by["q02"], "I don't remember.", rec["truth"]) == "no_answer"
    assert qb.judge(by["q08"], "Only Darwin.", rec["truth"]) == "disagree"
    assert qb.judge(by["q13"], "None.", rec["truth"]) == "no_record"
    assert qb.judge(by["q18"], "No, I do not.", rec["truth"]) == "disagree"
    out = qb.check({"items": [by["q02"]]}, {"q02": ["Smoke-Root", "Ember"]}, rec)
    assert out["scores_per_repeat"] == [1.0, 0.0]


def test_replay():
    from core.memory import store
    live = cr.LIVE_DB.stat().st_mtime if cr.LIVE_DB.exists() else None
    saved = dict(vars(store))
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            t = Path(t)
            store._embed = fake_embed
            store.DB_PATH = t / "src.db"
            store.init_db()
            c = sqlite3.connect(store.DB_PATH)
            for i in range(30):
                c.execute("INSERT INTO memory_fragments (fragment_id, content, layer, timestamp, embedding) VALUES (?,?,?,?,?)",
                          (f"f{i}", f"memory {i}", "episodic", 1.0 + i, fake_embed(f"memory {i}").tobytes()))
            c.commit()
            c.close()
            cr.snapshot(t / "snap.db", source=store.DB_PATH)
            try:
                cr.isolate_store(store, cr.LIVE_DB, t)
            except SystemExit:
                pass
            else:
                raise AssertionError("live DB not refused")
            a = cr.run(t / "snap.db", t / "a.json")
            b = cr.run(t / "snap.db", t / "b.json")
            assert all(a["results"].values()), "every cue should recall something"
            out = cr.compare(a, b, a)
            assert out["j_b_a1"] == 1.0 and out["verdict"] == "held"
            assert cr.compare(a, {**b, "store_sha": "x"})["verdict"].startswith("disqualified")
            for name, val in vars(store).items():
                if isinstance(val, Path) and name.endswith("LOG"):
                    assert t.resolve() in val.resolve().parents, name
    finally:
        for k, v in saved.items():
            setattr(store, k, v)


if __name__ == "__main__":
    test_jsd(); test_checker(); test_replay()
    print("OK")
