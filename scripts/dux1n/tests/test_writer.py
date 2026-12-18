"""Spec 4.2 / 4.3: tail frames, group commit, the lock, sealing, the chain, crash recovery, the round-trip refusal."""
import json
import os
import struct
import time

import numpy as np
import pytest

import common as C
from scripts.dux1n import fmt, model as M, open_volume, writer as W
from scripts.dux1n.encode import SECTIONS


def test_tail_header_and_frames_layout():
    with C.tmpdir() as d:
        w = C.new_writer(d)
        C.fill_basic(w)
        w.commit()
        tails = os.listdir(os.path.join(w.path, "tail"))
        assert tails == ["%016x.dxt" % 1]
        buf = open(os.path.join(w.path, "tail", tails[0]), "rb").read()
        assert buf[:8] == b"DX1T\r\n\x1a\n" and struct.unpack_from("<HHI", buf, 8) == (1, 0, 96)
        assert buf[16:32] == w.uuid and struct.unpack_from("<Q", buf, 32)[0] == 1
        assert buf[48:80] == fmt.chain0(w.uuid) and struct.unpack_from("<Q", buf, 88)[0] == fmt.x64(buf[:88])
        off, seq = 96, 1
        while off < len(buf):
            assert buf[off:off + 4] == b"DXF1"
            ln, s, h = struct.unpack_from("<IQQ", buf, off + 4)
            payload = buf[off + 24:off + 24 + ln]
            assert s == seq and h == fmt.x64(buf[off + 4:off + 16] + payload)
            assert json.loads(payload)["seq"] == seq and b"\n" not in payload
            off += 24 + ln
            seq += 1
        assert seq - 1 == w.last_seq == 16
        w.close()


def test_one_writer_lock():
    with C.tmpdir() as d:
        w = C.new_writer(d)
        with pytest.raises(W.Locked):
            W.Writer(w.path, registry=C.registry())
        w.close()
        w2 = W.Writer(w.path, registry=C.registry())
        w2.close()


def test_group_commit_fsync():
    with C.tmpdir() as d:
        w = C.new_writer(d, fsync_frames=10, fsync_s=60)
        for i in range(25):
            w.append(C.block("note:%d" % i))
        assert w.fsyncs == 2
        w.commit()
        assert w.fsyncs == 3
        w.commit()
        assert w.fsyncs == 3                                   # nothing new to commit
        w.close()
        w = W.Writer(w.path, registry=C.registry(), fsync_bytes=2000, fsync_s=60)
        w.append(C.block("big:1", "y" * 3000))
        assert w.fsyncs == 1
        w.close()
        w = W.Writer(w.path, registry=C.registry(), fsync_s=0.2)
        w.append(C.block("slow:1"))
        assert w.fsyncs == 0
        t0 = time.time()
        while w.fsyncs == 0 and time.time() - t0 < 5:
            time.sleep(0.05)
        assert w.fsyncs == 1                                   # the 1-second rule, shortened for the test
        w.close()


def test_revisions_tombstones_and_id_reuse():
    with C.tmpdir() as d:
        w = C.new_writer(d)
        a = C.block("note:a", "one")
        w.append(a)
        with pytest.raises(M.Refused):
            w.append(a)                                        # same rev again
        with pytest.raises(M.Refused):
            w.append(dict(a, rev=3))
        with pytest.raises(M.Refused):
            w.append(dict(M.revise(a), k="space", t="SPACE/1"))  # a revision keeps its kind
        w.append(M.revise(a, body={"text": "two"}))
        w.seal()
        w.append(M.revise(dict(a, rev=2), body={"text": "three"}))   # prev rev now lives in a sealed segment
        w.append(M.tombstone("ts:a", "note:a", "withdrawn", **C.env()))
        for rec in (M.revise(dict(a, rev=3)), a):
            with pytest.raises(M.Refused) as e:
                w.append(rec)
            assert e.value.rule == "V02"
        w.seal()
        with pytest.raises(M.Refused):
            w.append(a)                                        # still refused once the tombstone is sealed
        with pytest.raises(M.Refused):
            w.append(dict(a, id="note:new", seq=5))
        with pytest.raises(M.Refused):
            w.append(M.reading("rd:1", "nothing:here", "du", "look/1", verdict="for", **C.env()))
        assert w.mint_text("hello", **C.env()) == w.mint_text("hello", **C.env())
        n = w.last_seq
        w.mint_text("hello", **C.env())
        assert w.last_seq == n                                 # minting is idempotent
        w.close()


def test_seal_layout_chain_and_files():
    with C.tmpdir() as d:
        w = C.new_writer(d)
        C.fill_basic(w)
        text1 = b"".join(l + b"\n" for l in w._t_lines)
        assert w.seal() == 1
        w.append(C.block("note:z"))
        text2 = b"".join(l + b"\n" for l in w._t_lines)
        assert w.seal() == 2 and w.seal() is None
        p = w.path
        assert sorted(os.listdir(os.path.join(p, "seg"))) == ["00000001.dxs", "00000002.dxs"]
        assert os.listdir(os.path.join(p, "tail")) == ["%016x.dxt" % 18]
        buf = open(os.path.join(p, "seg", "00000001.dxs"), "rb").read()
        h = fmt.parse_seg_header(buf[:128])
        assert buf[:8] == b"DX1S\r\n\x1a\n" and (h["segno"], h["n_rows"], h["seq_lo"], h["seq_hi"]) == (1, 16, 1, 16)
        assert (h["rid_base"], h["n_links"], h["n_readings"], h["n_units"], h["pair_codec"]) == (1, 7, 3, 1, 1)
        assert h["n_ends"] == 14 and h["t_min"] == C.T0 and h["t_max"] == C.T0
        fo, fl, ns, content, fh = fmt.parse_trailer(buf[-64:])
        assert buf[-12:-8] == b"DX1E" and fh == fmt.x64(buf[fo:fo + fl]) and content == fmt.sha(text1)
        seen = set()
        for e in fmt.parse_footer(buf[fo:fo + fl], ns):
            assert e["offset"] % 64 == 0
            assert fmt.x64(buf[e["offset"]:e["offset"] + e["stored_len"]]) == e["hash"]
            seen.add(e["id"])
        assert {v[0] for v in SECTIONS.values()} | {90, 91} == seen
        uuid, entries, good, problem = fmt.read_dir(os.path.join(p, "SEGMENTS"))
        assert problem is None and uuid == w.uuid and len(entries) == 2
        c1 = fmt.chain_next(fmt.chain0(uuid), fmt.sha(text1), 1, 16)
        c2 = fmt.chain_next(c1, fmt.sha(text2), 17, 17)
        assert entries[0]["chain"] == c1 and entries[1]["chain"] == c2 == w.chain
        assert entries[0]["file_hash"] == fmt.sha(buf[:-64]) and entries[0]["content_hash"] == fmt.sha(text1)
        tail = open(os.path.join(p, "tail", "%016x.dxt" % 18), "rb").read()
        assert tail[48:80] == c2 and len(tail) == 96
        w.close()


def test_columns_follow_the_spec():
    with C.tmpdir() as d:
        w = C.new_writer(d)
        C.fill_basic(w)
        w.seal()
        lab = open_volume(w.path, "lab", registry=C.registry())
        u = lab._e.units[0]
        ids = u.own_ids(np.arange(1, 1 + u.n_new))
        assert ids[:6] == ["note:a", "note:b", "note:c", "obj:w", "cand:s", "link:ab"]      # first appearance
        assert u.a("REC_RID").tolist()[:6] == [1, 2, 3, 4, 5, 6]
        assert u.a("REC_KIND").tolist()[:6] == [1, 1, 1, 1, 1, 2] and u.a("REC_BY").tolist()[:5] == [3, 3, 3, 1, 5]
        assert u.a("REC_VIS").tolist()[:5] == [1, 1, 1, 2, 2] and u.a("REC_STATUS").tolist()[4] == 1
        assert u.a("REC_CONF").tolist()[5] == 6000 and u.a("REC_CONF").tolist()[0] == 65535
        assert u.a("LINK_ROW").tolist()[:4] == [5, 6, 7, 8] and u.a("END_OFF").tolist()[:3] == [0, 2, 4]
        assert u.a("END_RID").tolist()[:4] == [1, 2, 2, 3] and u.a("END_PIN").tolist()[:4] == [0, 0, 0, 1]
        assert u.a("LINK_LAG")[1] == 2.5 and np.isnan(u.a("LINK_LAG")[0]) and u.a("LINK_TIER").tolist()[0] == 2
        rv, ro, re_ = u.a("REV_RID"), u.a("REV_OFF"), u.a("REV_END")
        i = int(np.searchsorted(rv, 1))                                          # note:a is an end of 4 links
        assert u.a("END_LINK")[re_[ro[i]:ro[i + 1]]].tolist() == [0, 2, 3, 4]
        assert u.a("RD_ABOUT").tolist() == [6, 6, 6] and u.a("RD_NUMKIND").tolist() == [0, 3, 0]
        assert u.a("RD_N").tolist() == [0xFFFFFFFF, 1, 0xFFFFFFFF]
        assert u.set_members(1, 2).tolist() == [5, 6, 7, 8, 13, 14, 15]          # kind = link
        assert u.set_members(4, 0).tolist() == [0, 1, 2, 5, 6, 9, 12, 13, 14]    # du_ok
        codes = [u.name_code(r) for r in ("du", "model:gemma3:12b@judge1", "person:travis")]
        assert [u.set_members(3, c).tolist() for c in codes] == [[0], [1], [2]]
        hs = u.a("ID_HASH")
        assert (np.diff(hs.astype(np.float64)) >= 0).all() and len(hs) == u.n_new
        lab.close()
        w.close()


def test_set_codecs_pick_the_smaller():
    assert fmt.set_encode(np.arange(3, dtype="<u4"), 1000)[0] == fmt.SET_ROWLIST
    codec, b = fmt.set_encode(np.arange(0, 1000, 2, dtype="<u4"), 1000)
    assert codec == fmt.SET_BITS and len(b) == 125
    bits = np.frombuffer(b, "u1")
    rows = np.array([0, 1, 2, 998, 999])
    assert ((bits[rows >> 3] >> (rows & 7)) & 1).tolist() == [1, 0, 1, 1, 0]


def test_auto_seal_and_reopen_continues():
    with C.tmpdir() as d:
        w = C.new_writer(d, seal_records=50, leak_test=False)
        for i in range(120):
            w.append(C.block("note:%d" % i))
        assert len(w.entries) == 2 and len(w._t_lines) == 20
        w.close()                                              # under 4,096 records: no seal on clean shutdown
        w = W.Writer(w.path, registry=C.registry(), leak_test=False)
        assert w.last_seq == 120 and len(w._t_lines) == 20 and w.recovery == []
        assert w.append(C.block("note:more")) == 121
        w.close(seal=True)
        lab = open_volume(w.path, "lab", registry=C.registry())
        assert [s["n_rows"] for s in lab.segments] == [50, 50, 21] and lab.count("block") == 121
        assert lab.verify() == []
        lab.close()


def _corrupt_render(monkeypatch):
    from scripts.dux1n import engine
    real = engine.render

    def bad(unit, rows):
        out = real(unit, rows)
        if out and "body" in out[0]:
            out[0]["body"]["text"] = "changed by the test"
        return out
    monkeypatch.setattr(engine, "render", bad)


def test_seal_refused_on_round_trip_mismatch(monkeypatch):
    with C.tmpdir() as d:
        w = C.new_writer(d, seal_records=20)
        C.fill_basic(w)
        with monkeypatch.context() as mp:
            _corrupt_render(mp)
            with pytest.raises(W.SealRefused) as e:
                w.seal()
        assert "check 1" in str(e.value) and "seq 1" in str(e.value) and w.seal_refused
        assert os.listdir(os.path.join(w.path, "seg")) == [] and os.listdir(os.path.join(w.path, "cold")) == []
        assert fmt.read_dir(os.path.join(w.path, "SEGMENTS"))[1] == []
        for i in range(30):                                    # the tail keeps serving; sealing has stopped
            w.append(C.block("more:%d" % i))
        assert len(w.entries) == 0 and w.last_seq == 46
        lab = open_volume(w.path, "lab", registry=C.registry())
        assert lab.count("block") == 35 and lab.last_seq == 46
        lab.close()
        with pytest.raises(W.SealRefused):
            w.seal()
        w.close()


def test_seal_refused_when_reencoding_differs(monkeypatch):
    with C.tmpdir() as d:
        w = C.new_writer(d)
        C.fill_basic(w)
        real, calls = W.encode, []

        def flaky(recs, ctx):
            enc = real(recs, ctx)
            calls.append(1)
            if len(calls) == 2:                                # the re-encode of the rendered text
                enc.arr["REC_AT"] = enc.arr["REC_AT"] + 1
            return enc
        monkeypatch.setattr(W, "encode", flaky)
        with pytest.raises(W.SealRefused) as e:
            w.seal()
        assert "check 2" in str(e.value) and os.listdir(os.path.join(w.path, "seg")) == []
        w.close()


@pytest.mark.parametrize("point,recovered", [("seal.built", "unfinished"), ("seal.renamed", "unfinished"),
                                             ("seal.committed", "covered tail")])
def test_crash_during_seal_recovers(point, recovered, monkeypatch):
    with C.tmpdir() as d:
        w = C.new_writer(d)
        C.fill_basic(w)
        w.append({"k": "vec", "id": "vec:1", "t": "VEC/1", "rev": 1, "of": "note:a", "of_rev": 1,
                  "space": "space:e", "dim": 3, "v": C.vec_b64([1, 2, 3]), **C.env()})

        def fault(p):
            if p == point:
                raise W.Killed(p)
        monkeypatch.setattr(W, "FAULT", fault)
        with pytest.raises(W.Killed):
            w.seal()
        w.abandon()
        monkeypatch.setattr(W, "FAULT", None)
        w = W.Writer(w.path, registry=C.registry())
        assert any(recovered in m for m in w.recovery), w.recovery
        assert not [n for n in os.listdir(os.path.join(w.path, "seg")) if n.endswith(".tmp")]
        if point == "seal.committed":
            assert len(w.entries) == 1 and len(w._t_lines) == 0
            assert os.path.exists(os.path.join(w.path, "text", "00000001.jsonl"))
        else:
            assert len(w.entries) == 0 and len(w._t_lines) == 17
            assert os.listdir(os.path.join(w.path, "seg")) == [] and os.listdir(os.path.join(w.path, "vec")) == []
            assert w.seal() == 1
        assert w.append(C.block("after:crash")) == 18
        w.close(seal=True)
        lab = open_volume(w.path, "lab", registry=C.registry())
        assert lab.last_seq == 18 and lab.verify() == [] and lab.count() == 18
        assert len(lab.lines()) == 18
        lab.close()


def test_vectors_files_and_round_trip():
    with C.tmpdir() as d:
        w = C.new_writer(d)
        w.append(C.block("note:a"))
        w.append(C.block("note:b"))
        vecs = {"vec:1": [0.5, -1.0, 0.25, 0.0], "vec:2": [3.0, 0.0, -3.0, 1.5]}
        for i, (vid, v) in enumerate(vecs.items()):
            w.append({"k": "vec", "id": vid, "t": "VEC/1", "rev": 1, "of": "note:" + "ab"[i], "of_rev": 1,
                      "space": "space:text_embed_v2", "dim": 4, "v": C.vec_b64(v), **C.env()})
        with pytest.raises(M.Refused):
            w.append({"k": "vec", "id": "vec:3", "t": "VEC/1", "rev": 1, "of": "note:a", "of_rev": 1,
                      "space": "space:text_embed_v2", "dim": 3, "v": C.vec_b64([1, 2, 3]), **C.env()})
        w.seal()
        s16 = fmt.space16("space:text_embed_v2")
        dim, vrow, vof, mat = fmt.read_vec_file(os.path.join(w.path, "cold", "00000001.%s.f32" % s16))
        assert dim == 4 and vrow.tolist() == [2, 3] and vof.tolist() == [1, 2] and mat.tolist() == list(vecs.values())
        dim, vrow, vof, scale, norm, q = fmt.read_vec_file(os.path.join(w.path, "vec", "00000001.%s.q8" % s16))
        assert scale.tolist() == [1.0, 3.0] and q.tolist() == [[64, -127, 32, 0], [127, 0, -127, 64]]
        approx = float(scale[0] * scale[1] / 16129 * (q[0].astype(int) @ q[1].astype(int)))
        assert abs(approx - float(np.dot(mat[0], mat[1]))) < 0.05
        lab = open_volume(w.path, "lab", registry=C.registry())
        got = lab.fetch(["vec:1", "vec:2"])
        assert [g["v"] for g in got] == [C.vec_b64(v) for v in vecs.values()] and got[0]["of"] == "note:a"
        assert lab.verify() == []
        lab.close()
        w.close()


def test_dictionary_trained_at_ten_thousand_items():
    with C.tmpdir() as d:
        w = C.new_writer(d, leak_test=False, fsync_frames=10 ** 9, fsync_bytes=10 ** 12, fsync_s=3600)
        for i in range(10000):
            w.append(C.block("note:%d" % i, "the quick brown fox %d jumps over the lazy dog %d" % (i, i * 7)))
        w.seal()
        assert os.listdir(os.path.join(w.path, "dict")) == ["00000001.zdict"]
        w.append(C.block("note:last", "second segment reuses the dictionary"))
        w.seal()
        lab = open_volume(w.path, "lab", registry=C.registry())
        assert [u.head["dict_id"] for u in lab._e.units] == [1, 1]
        assert lab.fetch(["note:9999", "note:last"])[0]["body"]["text"].startswith("the quick brown fox 9999")
        assert lab.verify() == []
        lab.close()
        w.close()
