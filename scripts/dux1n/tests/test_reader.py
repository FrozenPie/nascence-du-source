"""Spec 4.2.10 and 4.5: the questions, over the tail and sealed segments as one volume, in both views."""
import inspect
import os

import numpy as np
import pytest

import common as C
from scripts.dux1n import model as M, open_volume
from scripts.dux1n.duview import DuView
from scripts.dux1n.lab import LabView

REG = C.registry()


def build(d, seal_after=(), name="memory", extra=None):
    """The basic volume, sealing after the given record counts (so the same records sit in different layouts)."""
    w = C.new_writer(d, name=name)
    real = w.append

    def counted(rec):
        s = real(rec)
        if s in seal_after:
            w.seal()
        return s
    w.append = counted
    C.fill_basic(w)
    if extra:
        extra(w)
    return w


def answers(v):
    """A canonical dump of every question for every id, to compare layouts."""
    ids = ["note:a", "note:b", "note:c", "obj:w", "cand:s", "link:ab", "link:bc", "link:aw", "link:as", "br:e1", "nope:x"]
    out = {}
    for i in ids:
        ln = v.links(i)
        e = v.ends(ln)
        rd = v.readings(i)
        out[i] = (sorted(zip(v.ids(ln.rid), ln.role.tolist(), ln.type.tolist(), ln.seq.tolist())),
                  sorted(zip(v.ids(e.rid), e.role.tolist(), e.ord.tolist(), e.pin.tolist())),
                  sorted(zip(rd.seq.tolist(), rd.rater.tolist(), rd.verdict.tolist(), rd.space.tolist(), rd.n.tolist(),
                             [None if x != x else x for x in rd.num.tolist()])),
                  v.neighbors(i), v.members(i), v.groups(i), [r["seq"] for r in v.fetch([i])])
    out["scan"] = (sorted(v.scan()), sorted(v.scan(kind="link")), sorted(v.scan(type="SUPPORTS/1")),
                   sorted(v.scan(kind="reading")), v.count("block"))
    out["pairs"] = [v.pair_read(a, b, r) for a, b in (("note:a", "note:b"), ("note:b", "note:c"), ("note:a", "obj:w"))
                    for r in ("du", "person:travis", "model:gemma3:12b@judge1", "script:none")]
    return out


def test_open_volume_returns_the_two_views():
    with C.tmpdir() as d:
        w = build(d)
        du, lab = open_volume(w.path, "du", registry=REG), open_volume(w.path, "lab", registry=REG)
        assert type(du) is DuView and type(lab) is LabView
        with pytest.raises(ValueError):
            open_volume(w.path, "admin")
        params = set(inspect.signature(DuView.__init__).parameters) | set(inspect.signature(open_volume).parameters)
        assert params == {"self", "path", "reader", "registry", "others", "_engine"}
        public = {n for n in dir(du) if not n.startswith("_")}
        assert public == {"as_of", "close", "count", "ends", "fetch", "groups", "ids", "last_seq", "links", "members",
                          "neighbors", "pair_read", "readings", "scan", "weight"}
        with pytest.raises(TypeError):
            DuView(None, _engine=lab._e)                       # a lab engine cannot be dressed as a Du view
        with pytest.raises(TypeError):
            DuView(w.path, registry=REG, others={"world": lab})
        du.close(), lab.close(), w.close()


def test_links_in_both_directions_and_ends():
    with C.tmpdir() as d:
        w = build(d, seal_after=(8,))
        lab = open_volume(w.path, "lab", registry=REG)
        ln = lab.links("note:b")                               # `to` of link:ab, `from` of link:bc, member of br:e1
        assert sorted(zip(lab.ids(ln.rid), ln.role.tolist())) == [("link:ab", "to"), ("link:bc", "from"),
                                                                  ("mem:br:e1:note:b", "member")]
        assert lab.ids(lab.links("note:b", role="from").rid) == ["link:bc"]
        assert sorted(lab.ids(lab.links("note:b", type="SUPPORTS/1").rid)) == ["link:ab", "link:bc"]
        assert len(lab.links("note:b", type="NOPE/1")) == 0 and len(lab.links("nope:x")) == 0
        one = lab.links("note:c")
        e = lab.ends(one)
        assert list(zip(lab.ids(e.rid), e.role.tolist(), e.pin.tolist())) == [("note:b", "from", 0), ("note:c", "to", 1)]
        assert sorted(lab.neighbors("note:a")) == ["br:e1", "cand:s", "note:b", "obj:w"]
        lab.close(), w.close()


def test_readings_per_rater_never_combined():
    with C.tmpdir() as d:
        w = build(d, seal_after=(10, 11))                      # the three readings sit in three units
        lab, du = open_volume(w.path, "lab", registry=REG), open_volume(w.path, "du", registry=REG)
        rd = lab.readings("link:ab")
        assert sorted(rd.rater.tolist()) == ["du", "model:gemma3:12b@judge1", "person:travis"] and len(rd) == 3
        m = lab.readings("link:ab", rater="model:gemma3:12b@judge1")
        assert (m.verdict.tolist(), m.num.tolist(), m.space.tolist(), m.numkind.tolist(), m.n.tolist(), m.conf.tolist(),
                m.taken.tolist()) == (["partly"], [0.41], ["space:text_embed_v2"], ["similarity"], [1], [0.6], [C.T0 + 1])
        assert len(lab.readings("link:ab", space="space:text_embed_v2")) == 1
        assert not hasattr(lab, "combine") and not hasattr(lab, "mean") and not hasattr(lab, "consensus")
        mine = du.readings("link:ab")
        assert mine.rater.tolist() == ["du"] and mine.verdict.tolist() == ["for"]
        assert len(du.readings("link:ab", rater="person:travis")) == 0
        assert lab.readings_by("person:travis") == ["rd:p1"]
        du.close(), lab.close(), w.close()


def test_pair_read_by_rater():
    with C.tmpdir() as d:
        def extra(w):
            w.seal()
            w.append(M.tombstone("ts:p1", "rd:p1", "withdrawn", **C.env("founder", "lab")))
        w = build(d, extra=extra)
        lab, du = open_volume(w.path, "lab", registry=REG), open_volume(w.path, "du", registry=REG)
        assert lab.pair_read("note:a", "note:b", "du") and lab.pair_read("note:b", "note:a", "model:gemma3:12b@judge1")
        assert not lab.pair_read("note:a", "note:b", "person:travis")          # that reading was tombstoned
        assert lab.as_of(16).pair_read("note:a", "note:b", "person:travis")    # but had been read as of seq 16
        assert not lab.pair_read("note:b", "note:c", "du") and not lab.pair_read("note:a", "note:c", "du")
        assert not lab.pair_read("note:a", "nope:x", "du")
        assert du.pair_read("note:a", "note:b", "du")
        assert not du.pair_read("note:a", "note:b", "model:gemma3:12b@judge1")  # one answer for any other rater
        du.close(), lab.close(), w.close()


def test_pair_filter_skips_segments_and_has_no_false_negative():
    from scripts.dux1n import fmt
    with C.tmpdir() as d:
        w = build(d, seal_after=(16,))
        lab = open_volume(w.path, "lab", registry=REG)
        u = lab._e.units[0]
        ra, rb, rc = lab._e.rids_of(["note:a", "note:b", "note:c"]).tolist()
        assert u.pair_maybe(fmt.pair_keys([ra], [rb], "du")) and u.pair_maybe(fmt.pair_keys([rb], [ra], "person:travis"))
        assert not u.pair_maybe(fmt.pair_keys([rb], [rc], "du"))
        assert not u.pair_maybe(fmt.pair_keys([ra], [rb], "script:nobody"))
        lab.close(), w.close()


def test_fetch_is_visibility_filtered():
    with C.tmpdir() as d:
        w = build(d, seal_after=(5,))
        lab, du = open_volume(w.path, "lab", registry=REG), open_volume(w.path, "du", registry=REG)
        ask = ["note:a", "obj:w", "cand:s", "nope:x", "rd:m1", "rd:du1", "link:aw", "link:ab"]
        assert [r["id"] for r in lab.fetch(ask)] == [x for x in ask if x != "nope:x"]
        assert [r["id"] for r in du.fetch(ask)] == ["note:a", "rd:du1", "link:ab"]
        assert du.fetch(["obj:w"]) == du.fetch(["nope:x"]) == []               # one answer for absence
        full = lab.fetch(["rd:m1"])[0]
        assert full["about"] == {"id": "link:ab"} and full["num"] == 0.41 and full["conf"] == 0.6 and full["seq"] == 11
        assert du.count() == 9 and lab.count() == 16 and du.count("reading") == 1 and lab.count("reading") == 3
        assert sorted(du.scan(type="SUPPORTS/1")) == ["link:ab", "link:bc"]
        du.close(), lab.close(), w.close()


@pytest.mark.parametrize("layout", [(), (16,), (3, 9, 12), (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16)])
def test_tail_and_sealed_segments_answer_as_one_volume(layout):
    with C.tmpdir() as d:
        base = build(os.path.join(d, "x"), name="memory")      # everything in the tail
        cut = build(os.path.join(d, "y"), seal_after=layout, name="memory")
        for who in ("lab", "du"):
            a, b = open_volume(base.path, who, registry=REG), open_volume(cut.path, who, registry=REG)
            assert answers(a) == answers(b), who
            assert a.last_seq == b.last_seq == 16
            for s in (0, 5, 9, 11, 16):
                assert answers(a.as_of(s)) == answers(b.as_of(s)), (who, s)
            a.close(), b.close()
        base.close(), cut.close()


def test_revisions_tombstones_and_read_as_of():
    with C.tmpdir() as d:
        w = C.new_writer(d)
        a = C.block("note:a", "one")
        w.append(a)                                            # 1
        w.append(C.block("note:b", "bee"))                     # 2
        w.append(M.link("link:ab", "SUPPORTS/1", [{"id": "note:a", "role": "from"}, {"id": "note:b", "role": "to"}], **C.env()))  # 3
        w.append(M.revise(a, body={"text": "two"}))            # 4
        w.seal()
        w.append(M.revise(dict(a, rev=2), body={"text": "three"}))   # 5
        w.append(M.tombstone("ts:l", "link:ab", "no longer held", **C.env()))   # 6
        w.seal()
        w.append(M.tombstone("ts:b", "note:b", "gone", **C.env()))    # 7 (tail)
        for who in ("lab", "du"):
            v = open_volume(w.path, who, registry=REG)
            assert v.fetch(["note:a"])[0]["body"] == {"text": "three"} and v.fetch(["note:a"])[0]["rev"] == 3
            assert v.fetch(["note:b"]) == [] and v.fetch(["link:ab"]) == [] and len(v.links("note:a")) == 0
            assert [v.as_of(s).fetch(["note:a"])[0]["body"]["text"] for s in (1, 3, 4, 5, 7)] == ["one", "one", "two", "three", "three"]
            assert v.as_of(0).fetch(["note:a"]) == [] and v.as_of(2).fetch(["link:ab"]) == []
            assert len(v.as_of(5).links("note:a")) == 1 and len(v.as_of(6).links("note:a")) == 0
            assert v.as_of(6).fetch(["note:b"])[0]["id"] == "note:b" and v.as_of(3).last_seq == 3
            assert v.as_of(4).count("block") == 2 and v.count("block") == 1
            v.close()
        lab = open_volume(w.path, "lab", registry=REG)
        assert [(r["rev"], r["seq"]) for r in lab.history("note:a")] == [(1, 1), (2, 4), (3, 5)]
        assert lab.record_at(6)["k"] == "tombstone" and lab.record_at(99) is None
        lab.close(), w.close()


def test_quarantine_sets_a_range_aside():
    with C.tmpdir() as d:
        w = build(d, seal_after=(16,))
        w.append({"k": "quarantine", "id": "q:1", "from_seq": 6, "to_seq": 7, "why": "bad run", **C.env("script", "lab")})
        for who in ("lab", "du"):
            v = open_volume(w.path, who, registry=REG)
            assert v.fetch(["link:ab", "link:bc"]) == [] and v.fetch(["note:a"]) != []
            assert sorted(v.ids(v.links("note:b").rid)) == ["mem:br:e1:note:b"]
            assert len(v.as_of(16).fetch(["link:ab", "link:bc"])) == 2      # before the quarantine was written
            assert not v.pair_read("note:a", "note:b", "du")
            v.close()
        du = open_volume(w.path, "du", registry=REG)
        assert du.fetch(["q:1"]) == []                                         # the quarantine record itself is lab
        du.close(), w.close()


def test_changing_weight_snapshots_and_decay():
    with C.tmpdir() as d:
        w = build(d)
        def snap(i, value, taken, space="space:co_recall", rater="script:co_recall"):
            w.append(M.reading("rd:s%d" % i, "link:ab", rater, "spring/1", num=value, space=space, numkind="weight",
                               snap=True, n=14, taken=taken, **C.env("script", "lab", src="cold/co_recall.log#%d" % i)))
        snap(1, 0.5, C.T0 + 10)
        snap(2, 0.9, C.T0 + 100)
        w.seal()
        snap(3, 0.7, C.T0 + 300)
        snap(4, 0.6, C.T0 + 100, space="space:lin")
        w.append(M.reading("rd:notsnap", "link:ab", "script:co_recall", "spring/1", num=0.01, space="space:co_recall",
                           numkind="weight", taken=C.T0 + 150, **C.env("script", "lab")))
        lab = open_volume(w.path, "lab", registry=REG)
        wt = lambda T, sp="space:co_recall": lab.weight("link:ab", "script:co_recall", sp, T)
        assert wt(C.T0 + 5) is None                                            # before the first snapshot
        assert wt(C.T0 + 10) == 0.5
        assert abs(wt(C.T0 + 200) - (0.1 + 0.8 * 0.5)) < 1e-12                 # one half-life after the 0.9 snapshot
        assert wt(C.T0 + 300) == pytest.approx(0.7)
        assert abs(wt(C.T0 + 110, "space:lin") - 0.5) < 1e-12 and wt(C.T0 + 9999, "space:lin") == 0.2
        assert lab.weight("link:ab", "du", "space:co_recall", C.T0 + 500) is None
        rd = lab.readings("link:ab", rater="script:co_recall", space="space:co_recall")
        assert rd.snap.tolist() == [True, True, True, False] or sorted(rd.snap.tolist()) == [False, True, True, True]
        assert len(rd) == 4                                                    # snapshots are rows, decay is computed
        du = open_volume(w.path, "du", registry=REG)
        assert du.weight("link:ab", "script:co_recall", "space:co_recall", C.T0 + 200) is None
        du.close(), lab.close(), w.close()


def test_membership_is_a_link():
    with C.tmpdir() as d:
        w = build(d, seal_after=(14,))
        lab, du = open_volume(w.path, "lab", registry=REG), open_volume(w.path, "du", registry=REG)
        assert lab.members("br:e1") == ["note:b", "note:a", "obj:w"]           # by ord
        assert du.members("br:e1") == ["note:b", "note:a"]                     # the world object's membership is lab
        assert lab.groups("note:a") == ["br:e1"] and du.groups("obj:w") == []
        w.append(M.reading("rd:mem", "mem:br:e1:note:a", "du", "look/1", verdict="partly", **C.env()))
        w.append(M.tombstone("ts:m", "mem:br:e1:note:b", "left the episode", **C.env()))
        lab2 = open_volume(w.path, "lab", registry=REG)
        assert lab2.members("br:e1") == ["note:a", "obj:w"] and lab2.as_of(16).members("br:e1") == ["note:b", "note:a", "obj:w"]
        assert lab2.readings("mem:br:e1:note:a").verdict.tolist() == ["partly"]   # a membership takes readings
        du.close(), lab.close(), lab2.close(), w.close()


def test_du_link_needs_every_end_visible_at_pinned_or_current_revision():
    with C.tmpdir() as d:
        w = build(d, seal_after=(16,))
        du = open_volume(w.path, "du", registry=REG)
        assert sorted(du.ids(du.links("note:c").rid)) == ["link:bc"]
        du.close()
        c = C.block("note:c", "gamma")
        w.append(M.revise(c, body={"text": "gamma two"}))                      # pin 1 still resolves
        du = open_volume(w.path, "du", registry=REG)
        assert sorted(du.ids(du.links("note:c").rid)) == ["link:bc"]
        du.close()
        w.append(M.tombstone("ts:c", "note:c", "gone", **C.env()))
        du, lab = open_volume(w.path, "du", registry=REG), open_volume(w.path, "lab", registry=REG)
        assert len(du.links("note:b", type="SUPPORTS/1", role="from")) == 0    # an end no longer resolves
        assert du.fetch(["link:bc"]) == [] and "link:bc" not in du.scan(kind="link")
        assert [r["id"] for r in lab.fetch(["link:bc"])] == ["link:bc"]
        assert sorted(du.neighbors("note:b")) == ["br:e1", "note:a"]
        du.close(), lab.close(), w.close()


def test_cross_volume_ends_resolve_through_the_other_du_view():
    with C.tmpdir() as d:
        other = C.new_writer(d, name="world")
        other.append(C.block("obs:seen", "Du saw this", **C.env("du", "du")))
        other.append(C.block("obj:truth", "world truth", **C.env("world", "lab")))
        other.close()
        w = C.new_writer(d, name="memory")
        w.append(C.block("note:a"))
        mk = lambda lid, target: M.link(lid, "SUPPORTS/1", [{"id": "note:a", "role": "from"},
                                                         {"id": target, "role": "to", "vol": "world"}], **C.env())
        w.append(mk("link:seen", "obs:seen"))
        w.append(mk("link:truth", "obj:truth"))
        w.append(mk("link:missing", "obs:nowhere"))
        w.seal()
        wdu = open_volume(other.path, "du", registry=REG)
        alone = open_volume(w.path, "du", registry=REG)
        assert len(alone.links("note:a")) == 0                                 # the other volume is unavailable: absent
        both = open_volume(w.path, "du", registry=REG, others={"world": wdu})
        assert both.ids(both.links("note:a").rid) == ["link:seen"]
        assert [r["id"] for r in both.fetch(["link:seen", "link:truth", "link:missing"])] == ["link:seen"]
        lab = open_volume(w.path, "lab", registry=REG)
        assert len(lab.links("note:a")) == 3
        e = lab.ends(lab.links("note:a"))
        assert sorted(set(e.vol.tolist())) == ["", "world"]
        for v in (wdu, alone, both, lab):
            v.close()
        w.close()


def test_reads_are_bulk_not_per_record():
    """A lookup in a segment of 30,000 links must not scale with the segment (D-1471): generous bound of 5 ms."""
    import time
    with C.tmpdir() as d:
        w = C.new_writer(d, leak_test=False, fsync_frames=10 ** 9, fsync_bytes=10 ** 12, fsync_s=3600)
        for i in range(1000):
            w.append(C.block("n:%d" % i))
        for i in range(30000):
            w.append(M.link("l:%d" % i, "SUPPORTS/1", [{"id": "n:%d" % (i % 1000), "role": "from"},
                                                       {"id": "n:%d" % ((i * 7 + 1) % 1000), "role": "to"}], **C.env()))
        w.seal()
        for who in ("lab", "du"):
            v = open_volume(w.path, who, registry=REG)
            v.links("n:5")
            t0 = time.perf_counter()
            for i in range(200):
                ln = v.links("n:%d" % i)
            per = (time.perf_counter() - t0) / 200
            assert len(ln) == 60 and per < 0.005, per
            v.close()
        w.close()
