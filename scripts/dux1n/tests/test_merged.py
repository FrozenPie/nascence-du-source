"""J-5951: the merged cross-segment indexes (memory only) give the same answers as the per-segment walk."""
import random

import numpy as np
import pytest

import common as C
from scripts.dux1n import model as M, open_volume
from scripts.dux1n.engine import Engine

REG = C.registry()
RATERS = ("du", "model:gemma3:12b@judge1", "person:travis", "script:co_recall")


def _volume(d, seed=5951):
    """Six sealed segments and a tail: notes, links of two types spread over all of them, readings in later
    segments than their links, revised links and notes, tombstones, a pinned end and a quarantined range."""
    rnd = random.Random(seed)
    w = C.new_writer(d, auto_seal=False, leak_test=False)
    notes, links, recs = [], [], {}

    def put(r):
        w.append(r)
        recs[r["id"]] = r

    for part in range(7):
        for i in range(30):
            du = rnd.random() < 0.8
            put(C.block("n:%d:%d" % (part, i), "text %d" % i, **(C.env() if du else C.env("script", "lab"))))
            notes.append(("n:%d:%d" % (part, i), du))
        for i in range(80):
            (a, da), (b, db) = rnd.sample(notes, 2)
            du = da and db and rnd.random() < 0.9
            t = "SUPPORTS/1" if rnd.random() < 0.7 else "TRIAD/1"
            if t == "TRIAD/1":
                ends = [{"id": a, "role": "a"}, {"id": b, "role": "b", "ord": 0}]
            else:
                ends = [{"id": a, "role": "from"}, {"id": b, "role": "to"}]
                if rnd.random() < 0.1:
                    ends[1]["pin"] = 1
            put(M.link("l:%d:%d" % (part, i), t, ends, **(C.env() if du else C.env("script", "lab"))))
            links.append(("l:%d:%d" % (part, i), du))
        for i in range(40):
            lid, ldu = rnd.choice(links)
            r = rnd.choice(RATERS)
            e = C.env() if (r == "du" and ldu) else C.env("script", "lab")
            put(M.reading("r:%d:%d" % (part, i), lid, r, "pair_read/2", verdict="partly", num=0.5, space="space:s",
                          numkind="similarity", taken=C.T0 + i, **e))
        if part in (2, 4):
            for lid, _ in rnd.sample(links, 6):             # revise a link: same ends, new tier
                if recs[lid]["rev"] == 1 and "gone" not in recs[lid]:
                    put(M.revise(recs[lid], tier="observed"))
            for nid, du in rnd.sample(notes, 4):            # revise a note; one becomes lab, hiding its Du links
                if recs[nid]["rev"] == 1 and "gone" not in recs[nid]:
                    put(M.revise(recs[nid], body={"text": "changed"}))
            lid, _ = rnd.choice(links)
            if "gone" not in recs[lid]:
                w.append(M.tombstone("tomb:%s" % lid, lid, "withdrawn", **C.env("script", "lab")))
                recs[lid]["gone"] = True
        if part == 5:
            w.append({"k": "quarantine", "id": "q:1", "from_seq": w.last_seq - 60, "to_seq": w.last_seq - 20,
                      "why": "bad run", **C.env("script", "lab")})
        if part < 6:
            w.seal()
    w.commit()
    return w, [n for n, _ in notes], [l for l, _ in links]


def _same(a, b):
    assert sorted(a.cols()) == sorted(b.cols())
    for k, v in a.cols().items():
        assert v.dtype == b.cols()[k].dtype, k
        assert v.tolist() == b.cols()[k].tolist() or (v.dtype.kind == "f" and np.array_equal(v, b.cols()[k], equal_nan=True)), k
    for k in ("_ui", "_j"):
        if hasattr(a, k):
            assert getattr(a, k).tolist() == getattr(b, k).tolist(), k


@pytest.mark.parametrize("reader", ["lab", "du"])
def test_merged_indexes_answer_as_the_segment_walk_does(reader, monkeypatch):
    with C.tmpdir() as d:
        w, notes, links = _volume(d)
        fast = open_volume(w.path, reader, registry=REG)
        with monkeypatch.context() as mp:
            mp.setattr(Engine, "merged", False)
            slow = open_volume(w.path, reader, registry=REG)
            assert slow._e._merged("links") is None
        slow._e.merged = False                               # stays on the per-segment path after the patch is gone
        assert len(fast._e.units) == 7 and fast._e._merged("links") is not None
        views = [(fast, slow), (fast.as_of(400), slow.as_of(400)), (fast.as_of(fast.last_seq - 30), slow.as_of(slow.last_seq - 30))]
        views[1][1]._e.merged = views[2][1]._e.merged = False
        rnd = random.Random(1)
        n_rows = 0
        for f, s in views:
            assert f._e._m is fast._e._m                     # an as-of view shares the indexes of the view it came from
            ids = notes + links + ["no:such"]
            assert f._e.rids_of(ids).tolist() == s._e.rids_of(ids).tolist()
            for i in notes + rnd.sample(links, 60):
                a, b = f.links(i), s.links(i)
                _same(a, b)
                _same(f.ends(a), s.ends(b))
                n_rows += len(a)
                _same(f.links(i, type="TRIAD/1"), s.links(i, type="TRIAD/1"))
                _same(f.links(i, role="to"), s.links(i, role="to"))
                _same(f.links(i, type="SUPPORTS/1", role="nobody"), s.links(i, type="SUPPORTS/1", role="nobody"))
                assert f.neighbors(i) == s.neighbors(i)
            for i in links + rnd.sample(notes, 20):
                _same(f.readings(i), s.readings(i))
                _same(f.readings(i, rater="du"), s.readings(i, rater="du"))
            for _ in range(300):
                x, y = rnd.sample(notes, 2)
                r = rnd.choice(RATERS)
                assert f.pair_read(x, y, r) == s.pair_read(x, y, r)
            assert f.fetch(ids) == s.fetch(ids)
            assert f.scan(kind="link") == s.scan(kind="link")
        assert n_rows > 500
        fast.close(), slow.close(), w.close(seal=False)


def test_merged_id_dictionary_serves_the_writer_and_a_prefix_of_units():
    """The writer's engine holds sealed units only; a reader's engine asks about that prefix while loading its tail."""
    with C.tmpdir() as d:
        w, notes, links = _volume(d)
        e = w._eng
        assert e.rids_of(notes[:50]).tolist() == e._rids_scan(e.units, notes[:50]).tolist()
        lab = open_volume(w.path, "lab", registry=REG)
        le = lab._e
        assert ("ids", le._n_sealed) in le._m                # built for the sealed prefix when the tail was decoded
        tail_only = [i for i in notes if i.startswith("n:6:")]
        assert not le._rids_in(le._sealed_units(), tail_only).any() and le.rids_of(tail_only).all()
        assert le._rids_in(le._sealed_units(), notes).tolist() == le._rids_scan(le._sealed_units(), notes).tolist()
        with pytest.raises(M.Refused):                       # the writer still sees an id sealed five segments ago
            w.append(C.block(notes[0], "again"))
        lab.close(), w.close(seal=False)


def test_links_lookup_does_not_grow_with_the_number_of_segments():
    """The point of the change: one lookup touches no per-segment reverse index once the merged table is built."""
    with C.tmpdir() as d:
        w, notes, links = _volume(d)
        lab = open_volume(w.path, "lab", registry=REG)
        lab.links(notes[0])
        calls = []
        for u in lab._e.units:
            real = u.a
            u.a = lambda name, real=real: (calls.append(name), real(name))[1]
        for i in notes[:40]:
            lab.links(i)
            lab._e.rids_of([i])
        assert not {"REV_RID", "REV_OFF", "REV_END", "ID_HASH"} & set(calls)
        lab.close(), w.close(seal=False)
