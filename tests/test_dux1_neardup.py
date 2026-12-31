"""Near-duplicate thoughts by cosine of the stored embedding (scripts/dux1/neardup_cosine.py, neardup_labels.py).

A small made-up fixture: a temp SQLite file shaped like memory_fragments, opened read-only by the code under test,
and volumes written to pytest's temp folder. Lab only: no model call, no embedder, nothing under data/ is read or
written, nothing in Du imports the code under test.
"""
import os
import sqlite3
import sys

import numpy as np
import pytest

DUX1 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "dux1")
sys.path.insert(0, DUX1)

import neardup_cosine as N    # noqa: E402
import neardup_labels as L    # noqa: E402
import validate as V          # noqa: E402

TEXTS = ["The sea sorts the stones.", "the  sea sorts the stones.", "The sea sorts the stones, patiently.",
         "The shadow is a part of me.", "A bee hums at the fence.", "Rain on the glass."]


def _vecs():
    rng = np.random.default_rng(1)
    base = rng.normal(size=(6, N.DIM)).astype(np.float32)
    base[1] = base[0]                                     # same text after normalising: cosine 1
    base[2] = base[0] + 0.15 * base[2]                    # a near copy, text differs
    base[3] = base[0] + 0.55 * base[3]                    # closer than chance, well under the top band
    return N.unit(base)


@pytest.fixture()
def db(tmp_path):
    path = str(tmp_path / "fixture.db")
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE memory_fragments (fragment_id TEXT PRIMARY KEY, content TEXT, timestamp REAL, "
                "embedding BLOB, origin TEXT)")
    con.execute("CREATE INDEX idx_origin ON memory_fragments(origin)")
    for k, (text, v) in enumerate(zip(TEXTS, _vecs())):
        con.execute("INSERT INTO memory_fragments VALUES (?,?,?,?,?)",
                    ("f%d" % k, text, 1000.0 + 600 * k, N.vec_to_blob(v), N.ORIGIN))
    con.execute("INSERT INTO memory_fragments VALUES ('r1','a reading',5.0,?,'reading')", (N.vec_to_blob(_vecs()[4]),))
    con.execute("INSERT INTO memory_fragments VALUES ('bad','short blob',6.0,?,?)", (b"\x00" * 8, N.ORIGIN))
    con.commit()
    con.close()
    return path


def test_blob_round_trip_and_wrong_size():
    v = _vecs()[0]
    assert np.allclose(N.blob_to_vec(N.vec_to_blob(v)), v)
    assert N.blob_to_vec(b"\x00" * 8) is None and N.blob_to_vec(None) is None


def test_sample_reads_only_inner_thoughts_and_cannot_write(db):
    rows, mat, info = N.sample(db, n=50)
    assert [r["fragment_id"] for r in rows] == ["f%d" % k for k in range(6)]      # the reading and the bad blob are out
    assert mat.shape == (6, N.DIM) and info["skipped"] == 1 and info["origin_rows"] == 7
    assert rows[2]["content"] == TEXTS[2]                                         # text carried whole
    con = N.open_ro(db)
    with pytest.raises(sqlite3.OperationalError):
        con.execute("DELETE FROM memory_fragments")
    con.close()
    few, _m, _i = N.sample(db, n=3)
    assert len(few) <= 3


def test_pairs_bands_and_null(db):
    rows, mat, _ = N.sample(db, n=50)
    pairs = {(i, j): s for i, j, s in N.all_pairs(mat, 0.5, block=2)}
    assert pairs[(0, 1)] == pytest.approx(1.0, abs=1e-5) and N.band_of(pairs[(0, 2)]) == "0.95-1.00"
    assert all(i < j for i, j in pairs) and (4, 5) not in pairs
    assert N.band_of(0.87) == "0.85-0.90" and N.band_of(0.79) is None and N.band_of(1.0) == "0.95-1.00"
    null = N.null_ceiling(mat, pairs=2000)
    assert null["q50"] <= null["q99"] <= null["max"] <= 1.0001
    assert N.exact_same(TEXTS[0], TEXTS[1]) and not N.exact_same(TEXTS[0], TEXTS[2])


def test_the_bar_is_not_moved():
    same, topic = N.LABELS[0], N.LABELS[1]
    prec = N.precision([("0.95-1.00", same)] * 8 + [("0.95-1.00", topic)] * 2 + [("0.90-0.95", same)] * 7
                       + [("0.90-0.95", topic)] * 3)
    assert prec["0.95-1.00"]["share"] == 0.8 and prec["0.90-0.95"]["share"] == 0.7
    assert N.passing_bands(prec, {"0.95-1.00": 3, "0.90-0.95": 9}) == ["0.95-1.00"]      # 70% does not pass
    assert N.passing_bands(prec, {"0.95-1.00": 0, "0.90-0.95": 9}) == []      # nothing the exact rule misses: no pass
    assert N.BAR == 0.80


def test_claims_are_proposals(db):
    rows, mat, _ = N.sample(db, n=50)
    pairs = N.all_pairs(mat, 0.5)
    recs = N.claims(pairs, rows, ["0.95-1.00"])
    claims = [r for r in recs if r["k"] == "assess"]
    assert [c["body"]["target"] for c in claims] == ["frag:f1", "frag:f2"]        # the later thought is the spelling
    assert all(c["body"]["same_as"] == "frag:f0" for c in claims)                 # f3 is under the band: no claim
    assert len({c["body"]["target"] for c in claims}) == len(claims)              # no spelling claimed twice
    for c in claims:
        b = c["body"]
        assert c["t"] == "MAY_BE_SAME/1" and c["status"] == "candidate" and c["by"] == "script"
        assert b["rater"] == "script:neardup-cosine" and "cosine>=0.95" in b["method"] and "MiniLM" in b["method"]
        assert isinstance(b["confidence"], str) and b["confidence"] not in V.CERTAIN_WORDS
        assert b["calibrated"] is False and b["respect"] == N.RESPECT
    by_target = {c["body"]["target"]: c["body"] for c in claims}
    assert by_target["frag:f1"]["exact_text_equal"] and by_target["frag:f1"]["confidence"] == "high"
    assert not by_target["frag:f2"]["exact_text_equal"] and by_target["frag:f2"]["confidence"] == "low"
    assert len([r for r in recs if r["k"] == "rel"]) == 2 * len(claims)
    assert N.claims(pairs, rows, []) == []                                        # no passing band: nothing written


def test_volume_validates_and_the_door_lists_the_claims(db, tmp_path):
    rows, mat, _ = N.sample(db, n=50)
    recs = N.claims(N.all_pairs(mat, 0.5), rows, ["0.95-1.00"])
    folder = str(tmp_path / "vol")
    info = N.write_volume(folder, rows, recs)
    assert info["validator_ok"] and info["errors"] == {} and info["unresolved"] == 0
    assert info["claims"] == 2 and info["thoughts"] == 3 and info["projection"]["du_visible"] == 0
    listed = N.door_list(folder)
    assert listed["claims"] == 2 and listed["same_as"] == [["frag:f0", "frag:f1", "frag:f2"]]
    import journal as J
    view = J.load_view(folder)
    assert view.current["frag:f2"]["body"]["thought"] == TEXTS[2]                 # nothing merged, text whole
    with pytest.raises(ValueError):
        N.write_volume(os.path.join(N.REPO, "data", "x_neardup_never"), rows, recs)


def test_the_write_step_makes_no_near_duplicate_claims(tmp_path):
    import neardup_steps as S
    res = S.step_write(out=str(tmp_path))
    assert res["claims"] == 0 and "D-1550" in res["why"]
    assert os.listdir(tmp_path) == []


def test_labels_cover_every_pair_once():
    assert sorted(L.CODES) == list(range(1, 176))
    lab, lenient, why = L.label(3)
    assert lab == N.LABELS[0] and lenient == 1 and why == "identical text"
    lab, lenient, _why = L.label(27)
    assert lab == N.LABELS[1] and lenient == 1                                    # holds the other plus a further claim
    assert L.label(84)[0] == N.LABELS[2] and all(L.label(n)[0] in N.LABELS for n in L.CODES)
    with pytest.raises(ValueError):
        L._spans("x:1 c:1")
