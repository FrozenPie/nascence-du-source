"""Failure tests: a torn tail, a damaged tail, a flipped byte in a sealed block, and the Du-view leak test."""
import os

import numpy as np
import pytest

import common as C
from scripts.dux1n import fmt, model as M, open_volume, prove, writer as W
from scripts.dux1n.engine import SegmentDamaged, _Unit
from scripts.dux1n.lab import leak_test, verify_volume

REG = C.registry()
ROOT = C.ROOT


def _tail(w):
    return os.path.join(w.path, "tail", os.listdir(os.path.join(w.path, "tail"))[0])


@pytest.mark.parametrize("cut", [1, 5, 23, 24, 30, "half", "minus1"])
def test_tail_truncated_mid_frame_loses_at_most_the_last_record(cut):
    with C.tmpdir() as d:
        w = C.new_writer(d)
        C.fill_basic(w)
        w.commit()
        tp = _tail(w)
        size = os.path.getsize(tp)
        last_len = len(w._t_lines[-1]) + 24
        keep = {"half": last_len // 2, "minus1": last_len - 1}.get(cut, cut)
        w.abandon()
        with open(tp, "r+b") as f:
            f.truncate(size - last_len + keep)
        lab = open_volume(w.path, "lab", registry=REG)
        assert lab.last_seq == 15 and lab.tail_state == "torn" and "torn_tail" in lab.report[0]
        assert lab.count() == 15 and lab.fetch(["note:a"])[0]["id"] == "note:a"   # never a blank read
        lab.close()
        w = W.Writer(w.path, registry=REG)
        assert w.last_seq == 16                                # the journal still held the record: put back, logged
        assert any("torn tail" in m for m in w.recovery) and any("journal ran past" in m for m in w.recovery)
        q = os.listdir(os.path.join(w.path, "quarantine"))
        assert len(q) == 1 and os.path.getsize(os.path.join(w.path, "quarantine", q[0])) == keep
        assert w.append(C.block("after:1")) == 17
        w.close(seal=True)
        assert prove.check_volume(w.path, registry=REG, log_result=False)["ok"]


def test_torn_tail_without_a_journal_loses_exactly_the_last_record():
    with C.tmpdir() as d:
        w = C.new_writer(d, proving=False)
        C.fill_basic(w)
        w.commit()
        tp = _tail(w)
        w.abandon()
        with open(tp, "r+b") as f:
            f.truncate(os.path.getsize(tp) - 7)
        w = W.Writer(w.path, registry=REG)
        assert w.last_seq == 15 and len(w._t_lines) == 15
        assert w.append(M.member_link("obj:w", "br:e1", ord=2, **C.env("script", "lab"))) == 16   # seq 16 is free again
        w.close(seal=True)
        lab = open_volume(w.path, "lab", registry=REG)
        assert lab.verify() == [] and lab.count() == 16 and lab.report == []
        lab.close()


def test_damaged_tail_is_served_up_to_the_damage_and_the_writer_refuses():
    with C.tmpdir() as d:
        w = C.new_writer(d)
        C.fill_basic(w)
        w.commit()
        tp = _tail(w)
        w.abandon()
        buf = bytearray(open(tp, "rb").read())
        off = 96
        for _ in range(4):                                     # corrupt the payload of the fifth frame
            off += 24 + int.from_bytes(buf[off + 4:off + 8], "little")
        buf[off + 40] ^= 0xFF
        open(tp, "wb").write(bytes(buf))
        lab = open_volume(w.path, "lab", registry=REG)
        assert lab.tail_state == "damaged" and lab.last_seq == 4 and "damaged_tail" in lab.report[0]
        assert [r["id"] for r in lab.fetch(["note:a", "note:b", "note:c", "obj:w", "cand:s"])] == ["note:a", "note:b", "note:c", "obj:w"]
        lab.close()
        with pytest.raises(W.TailDamaged):
            W.Writer(w.path, registry=REG)
        w = W.Writer(w.path, registry=REG, repair=True)        # repaired from the text journal
        assert w.last_seq == 16 and len(os.listdir(os.path.join(w.path, "quarantine"))) == 1
        w.close(seal=True)
        assert prove.check_volume(w.path, registry=REG, log_result=False)["ok"]


def _three_segments(d):
    w = C.new_writer(d)
    C.fill_basic(w)
    w.seal()
    for i in range(40):
        w.append(C.block("two:%d" % i, "second segment %d" % i))
    w.append(M.link("link:two", "SUPPORTS/1", [{"id": "two:1", "role": "from"}, {"id": "two:2", "role": "to"}], **C.env()))
    w.seal()
    w.append(C.block("three:1"))
    w.seal()
    w.close()
    return w.path


@pytest.mark.parametrize("section", ["REST", "REC_RID", "REV_END", "ID_STREAM", "NAMES", "set"])
def test_flipped_byte_in_a_sealed_block_is_detected_and_pinned_to_its_segment(section):
    from scripts.dux1n.encode import SECTIONS
    with C.tmpdir() as d:
        p = _three_segments(d)
        seg = os.path.join(p, "seg", "00000002.dxs")
        buf = bytearray(open(seg, "rb").read())
        fo, fl, ns, _, _ = fmt.parse_trailer(buf[-64:])
        sid = 90 if section == "set" else SECTIONS[section][0]
        e = next(x for x in fmt.parse_footer(bytes(buf[fo:fo + fl]), ns) if x["id"] == sid and x["stored_len"])
        buf[e["offset"] + e["stored_len"] // 2] ^= 0x01
        open(seg, "wb").write(bytes(buf))
        probs = verify_volume(p)
        assert probs and {x["segment"] for x in probs} == {2}
        assert any(section in x["what"] and "checksum" in x["what"] for x in probs)
        assert any("file hash" in x["what"] for x in probs)
        if section == "REC_RID":                               # an index column: the volume will not open, and says why
            with pytest.raises(SegmentDamaged) as err:
                open_volume(p, "lab", registry=REG)
            assert err.value.segno == 2 and err.value.section == "REC_RID"
        else:
            # the other segments still answer; a read that needs the damaged block raises, naming the segment
            lab = open_volume(p, "lab", registry=REG)
            assert lab.fetch(["three:1"])[0]["id"] == "three:1"
            use = {"REST": lambda: lab.record_at(20), "REV_END": lambda: lab.links("two:1"),
                   "ID_STREAM": lambda: lab.fetch(["two:1"]), "NAMES": lambda: lab.record_at(20),
                   "set": lambda: lab.scan(kind="block")}[section]
            with pytest.raises(SegmentDamaged) as err:
                use()
            assert err.value.segno == 2 and "00000002.dxs" in str(err.value)
            lab.close()
        res = prove.check_volume(p, registry=REG, log_result=False, leak=False)
        assert not res["ok"] and all(x.get("segment") == 2 for x in res["problems"])


def test_du_view_answers_absent_for_a_damaged_segment():
    with C.tmpdir() as d:
        p = _three_segments(d)
        seg = os.path.join(p, "seg", "00000002.dxs")
        buf = bytearray(open(seg, "rb").read())
        fo, fl, ns, _, _ = fmt.parse_trailer(buf[-64:])
        e = next(x for x in fmt.parse_footer(bytes(buf[fo:fo + fl]), ns) if x["id"] == 34)
        buf[e["offset"] + e["stored_len"] - 3] ^= 0x10
        open(seg, "wb").write(bytes(buf))
        du = open_volume(p, "du", registry=REG)
        assert du.fetch(["two:1"]) == [] == du.fetch(["nope:x"])
        du.close()


def test_damaged_header_and_directory_are_pinned():
    with C.tmpdir() as d:
        p = _three_segments(d)
        seg = os.path.join(p, "seg", "00000003.dxs")
        buf = bytearray(open(seg, "rb").read())
        buf[40] ^= 0x01
        open(seg, "wb").write(bytes(buf))
        with pytest.raises(SegmentDamaged) as err:
            open_volume(p, "lab", registry=REG)
        assert err.value.segno == 3
        buf[40] ^= 0x01
        open(seg, "wb").write(bytes(buf))
        sp = os.path.join(p, "SEGMENTS")
        sb = bytearray(open(sp, "rb").read())
        sb[64 + 160 + 20] ^= 0x01                              # the second entry
        open(sp, "wb").write(bytes(sb))
        lab = open_volume(p, "lab", registry=REG)
        assert len(lab.segments) == 1 and "entry 2" in lab.report[0]
        lab.close()
        with pytest.raises(fmt.FormatError):                   # committed history is not truncated away
            W.Writer(p, registry=REG)
        assert os.path.getsize(sp) == 64 + 3 * 160


def _hazards(w):
    """Records the Du view must never return, written with the door's own V11 check switched off, so that the
    stored mask is the only guard."""
    e = C.env
    w.append(C.block("haz:world", "world truth, wrongly declared du", **e("world", "du")))
    w.append(C.block("haz:cand", "script candidate, wrongly declared du", **e("script", "du", status="candidate")))
    w.append(C.block("haz:agent", "agent candidate", **e("agent", "du", status="candidate")))
    w.append(M.reading("haz:rd1", "link:ab", "model:gemma3:12b@judge1", "pair_read/2", verdict="against", **e("agent", "du")))
    w.append(M.reading("haz:rd2", "note:a", "person:travis", "look/1", verdict="for", **e("founder", "du")))
    w.append(M.reading("haz:rd3", "link:ab", "script:co_recall", "spring/1", num=0.9, space="space:co_recall",
                       numkind="weight", snap=True, taken=C.T0, **e("script", "du")))
    mk = lambda lid, t, a, b, **env: M.link(lid, t, [{"id": a, "role": "from"}, {"id": b, "role": "to"}], **env)
    w.append(mk("haz:l_world", "SUPPORTS/1", "note:a", "haz:world", **e()))        # a Du link to a world record
    w.append(mk("haz:l_cand", "SUPPORTS/1", "haz:cand", "note:b", **e()))
    w.append(mk("haz:l_lab", "SUPPORTS/1", "note:a", "obj:w", **e()))
    w.append(mk("haz:l_secret", "SECRET/1", "note:a", "note:b", **e()))            # a lab_only type
    w.append(mk("haz:l_dangling", "SUPPORTS/1", "note:a", "never:written", **e()))
    w.append(mk("haz:l_on_hidden", "SUPPORTS/1", "note:c", "haz:l_world", **e()))  # a link about a hidden link
    w.append(M.member_link("haz:world", "br:e1", ord=5, **e()))
    w.append({"k": "quarantine", "id": "haz:q", "from_seq": 9999, "to_seq": 9999, "why": "x", **e("du", "du")})
    w.append({"k": "vec", "id": "haz:vec", "t": "VEC/1", "rev": 1, "of": "haz:world", "of_rev": 1,
              "space": "space:e", "dim": 2, "v": C.vec_b64([1, 2]), **e()})


HAZ = ["haz:world", "haz:cand", "haz:agent", "haz:rd1", "haz:rd2", "haz:rd3", "haz:l_world", "haz:l_cand", "haz:l_lab",
       "haz:l_secret", "haz:l_dangling", "haz:l_on_hidden", "mem:br:e1:haz:world", "haz:q", "haz:vec"]


@pytest.mark.parametrize("layout", ["tail", "sealed", "split"])
def test_leak_du_view_never_returns_hidden_rows_even_through_hops(layout):
    with C.tmpdir() as d:
        w = C.new_writer(d, enforce_v11=False)
        C.fill_basic(w)
        if layout == "split":
            w.seal()
        _hazards(w)
        if layout != "tail":
            w.seal()
        du, lab = open_volume(w.path, "du", registry=REG), open_volume(w.path, "lab", registry=REG)
        assert len(lab.fetch(HAZ)) == len(HAZ) and du.fetch(HAZ) == []
        seen = set(du.scan())
        assert not seen & set(HAZ) and not seen & {"obj:w", "cand:s", "link:aw", "link:as", "rd:m1", "rd:p1"}
        assert seen == {"note:a", "note:b", "note:c", "link:ab", "link:bc", "rd:du1", "br:e1", "mem:br:e1:note:a",
                        "mem:br:e1:note:b"}
        frontier, reached = {"note:a"}, set()
        for _ in range(4):                                     # walk four hops out from a visible record
            nxt = set()
            for i in frontier:
                ln = du.links(i)
                reached |= set(du.ids(ln.rid)) | set(du.neighbors(i))
                reached |= set(du.ids(du.readings(i).rid))
                nxt |= set(du.neighbors(i))
            frontier = nxt
        assert {"link:ab", "link:bc", "note:b", "note:c", "br:e1"} <= reached
        assert reached <= seen and not reached & set(HAZ)
        assert du.readings("link:ab").rater.tolist() == ["du"] and len(du.readings("note:a")) == 0
        assert len(du.readings("haz:l_world")) == 0 and du.members("br:e1") == ["note:b", "note:a"]
        for rater in ("model:gemma3:12b@judge1", "person:travis", "script:co_recall"):
            assert not du.pair_read("note:a", "note:b", rater)
        assert du.weight("link:ab", "script:co_recall", "space:co_recall", C.T0 + 5) is None
        assert du.as_of(du.last_seq).fetch(HAZ) == [] and du.count() == 9
        du.close(), lab.close()
        assert leak_test(w.path, registry=REG) == []
        assert prove.check_volume(w.path, registry=REG, log_result=False)["ok"]
        w.close()


def test_the_door_refuses_what_the_mask_would_hide():
    """Spec 4.5 item 1: a wrong mask needs two failures. With the door's check on, each hazard is refused (V11)."""
    with C.tmpdir() as d:
        w = C.new_writer(d)
        C.fill_basic(w)

        class Probe:
            last_seq = 0

            def append(self, rec):
                if rec["k"] in ("quarantine",):
                    return
                with pytest.raises(M.Refused) as e:
                    w.append(rec)
                assert e.value.rule == "V11", (rec["id"], str(e.value))
        _hazards(Probe())
        assert w.last_seq == 16
        w.close()


def test_the_leak_test_can_fail(monkeypatch):
    """Control: with the mask forced open, the leak test must report the hazards (so a pass means something)."""
    with C.tmpdir() as d:
        w = C.new_writer(d, enforce_v11=False, leak_test=False)
        C.fill_basic(w)
        _hazards(w)
        w.seal()
        w.close()
        assert leak_test(w.path, registry=REG) == []
        monkeypatch.setattr(_Unit, "du_mask", lambda self, rows: np.ones(len(rows), bool))
        probs = leak_test(w.path, registry=REG)
        whys = {p["why"] for p in probs}
        assert {"world-authored", "lab judge or undeclared source", "script or agent candidate", "visibility is not du"} <= whys
        assert any(p["question"].startswith("links") for p in probs) and any(p["question"] == "readings" for p in probs)


def test_seal_runs_the_leak_test_and_stops_on_a_leak(monkeypatch):
    with C.tmpdir() as d:
        w = C.new_writer(d, enforce_v11=False)
        C.fill_basic(w)
        _hazards(w)
        monkeypatch.setattr(_Unit, "du_mask", lambda self, rows: np.ones(len(rows), bool))
        with pytest.raises(AssertionError) as e:
            w.seal()
        assert "leak" in str(e.value)
        w.close()


def test_live_code_never_imports_the_lab_view():
    """Spec 4.5 item 2: `core/` and `nodes/` never import the lab module; the Du modules do not either."""
    import re
    pat = re.compile(r"dux1n(\.|\s+import\s+)lab\b|dux1n\.lab\b|LabView")
    hits = []
    for top in ("core", "nodes"):
        for base, dirs, files in os.walk(os.path.join(ROOT, top)):
            dirs[:] = [x for x in dirs if x != "__pycache__"]
            for f in files:
                if f.endswith(".py"):
                    with open(os.path.join(base, f), encoding="utf-8", errors="replace") as fh:
                        if pat.search(fh.read()):
                            hits.append(os.path.join(base, f))
    assert hits == []
    pkg = os.path.join(ROOT, "scripts", "dux1n")
    for f in ("duview.py", "views.py", "engine.py", "encode.py", "fmt.py", "model.py", "jcs.py"):
        src = open(os.path.join(pkg, f), encoding="utf-8").read()
        assert not re.search(r"^\s*(from|import)\s+[\w.]*\blab\b", src, re.M), f
        assert not re.search(r"from\s+\.\s+import\s+[^\n]*\blab\b", src), f
