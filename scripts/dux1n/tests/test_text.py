"""Spec 4.4: the text view both ways, the cold export, the proving-period dual write and the agreement checker."""
import json
import os

import pytest

import common as C
from scripts.dux1n import fmt, model as M, open_volume, prove, textview
from scripts.dux1n.jcs import canon_jcs

REG = C.registry()


def every_shape(w):
    """One record of every shape in spec 4.4.1, with the awkward optional parts."""
    e = C.env
    w.append(C.block("hyp:x", "a hypothesis about thyme — with ünïcode ✓ and \"quotes\"\n", t="HYPOTHESIS/1",
                     status="established", origin="inferred", conf=0.1234, unknown_field={"kept": [1, 2.5, "x", True]}))
    w.append(C.block("obs:a", "seen"))
    w.append(M.revise(C.block("obs:a", "seen"), body={"text": "seen again", "n": 1e21, "small": 1e-7, "neg0": -0.0}))
    w.append(M.link("link:7", "TRIAD/1", [
        {"id": "obs:a", "role": "a", "pin": 2},
        {"id": "hyp:x", "role": "b", "part": {"field": "/body/text", "span": [0, 12]}, "pin": 1, "ord": 0,
         "data": {"why": "first clause", "w": 0.25}},
        {"id": "obs:far", "role": "b", "ord": 1, "vol": "world"},
        {"id": w.mint_text("a minted phrase", **e()), "role": "c", "part": {"field": "/body/text"}}],
        tier="influences", lag_s=2.5, body={"chain": ["link:1"]}, **e("script", "lab", status="candidate", conf=0.9999)))
    w.append(M.reading("rd:1", {"id": "link:7"}, "model:gemma3:12b@judge1", "pair_read/2", verdict="partly", num=0.41,
                       space="space:text_embed_v2", numkind="similarity", n=1, taken=1797000001.0,
                       evidence=["obs:a"], **e("agent", "lab", conf=0.6)))
    w.append(M.reading("rd:2", {"id": "link:7"}, "script:co_recall", "spring/1", num=0.73, space="space:co_recall",
                       numkind="weight", snap=True, n=14, taken=1797000100.0, **e("script", "lab", src="cold/raw.log#1-14")))
    w.append(M.reading("rd:3", {"id": "hyp:x", "pin": 1, "part": {"field": "/body/text", "span": [3, 9]}}, "du",
                       "own_look/1", verdict="unclear", n=0, **e()))
    w.append(M.reading("rd:4", {"id": "obs:far", "vol": "world"}, "person:travis", "mark/1", num=3, space="space:rank",
                       numkind="rank", **e("founder", "lab")))
    w.append({"k": "bracket", "id": "br:e1", "t": "EPISODE/1", "rev": 1, "body": {"open": 1797000000.0},
              "rule": {"name": "time_window", "params": {"radius_s": 600}}, **e()})
    w.append(M.member_link("obs:a", "br:e1", ord=0, **e()))
    w.append({"k": "space", "id": "space:text_embed_v2", "t": "SPACE/1", "rev": 1,
              "body": {"kind": "vector", "dim": 3, "metric": "cosine", "axes": []}, **e("script", "lab")})
    w.append({"k": "geom", "id": "geom:1", "t": "MEASURED_SHAPE/1", "rev": 1, "body": {"points": [[0, 1], [2, 3.5]]},
              **e("instrument", "lab", origin="measured")})
    w.append({"k": "vec", "id": "vec:1", "t": "VEC/1", "rev": 1, "of": "obs:a", "of_rev": 2,
              "space": "space:text_embed_v2", "dim": 3, "v": C.vec_b64([0.5, -2.0, 1e-3]), **e()})
    w.append(M.tombstone("ts:1", "rd:1", "withdrawn by the rater", **e("script", "lab")))
    w.append({"k": "checkpoint", "id": "cp:1", "note": "before run 4", "cut": {"memory": 12, "world": 88}, **e("script", "lab")})
    w.append({"k": "quarantine", "id": "q:1", "from_seq": 2, "to_seq": 2, "why": "superseded row", **e("script", "lab")})


def test_native_to_text_is_byte_identical_in_tail_and_segment():
    with C.tmpdir() as d:
        w = C.new_writer(d)
        every_shape(w)
        tail_text = b"".join(l + b"\n" for l in w._t_lines)
        assert textview.export_text(w.path, REG) == tail_text
        for line in tail_text.split(b"\n")[:-1]:
            assert canon_jcs(json.loads(line)).encode() == line           # every line is its own canonical form
        w.seal()
        assert textview.export_text(w.path, REG) == tail_text             # the sealed columns render the same bytes
        lab = open_volume(w.path, "lab", registry=REG)
        assert lab.segments[0]["content_hash"] == fmt.sha(tail_text)
        link = lab.as_of(15).fetch(["link:7"])[0]
        assert link["ends"][1] == {"id": "hyp:x", "role": "b", "part": {"field": "/body/text", "span": [0, 12]},
                                   "pin": 1, "ord": 0, "data": {"why": "first clause", "w": 0.25}}
        assert link["ends"][2] == {"id": "obs:far", "role": "b", "ord": 1, "vol": "world"} and link["lag_s"] == 2.5
        r4 = lab.fetch(["rd:4"])[0]
        assert r4["about"] == {"id": "obs:far", "vol": "world"} and "verdict" not in r4 and r4["num"] == 3
        assert lab.fetch(["rd:3"])[0]["n"] == 0 and "n" not in r4
        assert lab.fetch(["hyp:x"])[0]["unknown_field"] == {"kept": [1, 2.5, "x", True]}
        assert lab.verify() == []
        lab.close(), w.close()


def test_text_to_native_and_back():
    with C.tmpdir() as d:
        w = C.new_writer(d)
        every_shape(w)
        w.append(C.block("more:1"))
        w.seal()
        w.append(C.block("late:1"))
        text = textview.export_text(w.path, REG)
        seqs = [s["seq_hi"] for s in open_volume(w.path, "lab", registry=REG).segments]
        p2 = os.path.join(d, "copy.dux1n")
        assert textview.import_text(text, p2, name="memory", registry=REG, seal_at=seqs) == w.last_seq
        assert textview.export_text(p2, REG) == text
        a, b = open_volume(w.path, "lab", registry=REG), open_volume(p2, "lab", registry=REG)
        assert [s["content_hash"] for s in a.segments] == [s["content_hash"] for s in b.segments]
        sec = lambda v: [(e["id"], e["class"], e["key"], e["hash"]) for e in v._e.units[0].entries]
        assert sec(a) == sec(b)                                            # text -> native is deterministic, section by section
        assert a.segments[0]["chain"] != b.segments[0]["chain"]            # another volume uuid, another chain
        with pytest.raises(ValueError):
            textview.import_text(b'{"seq":5}\n', os.path.join(d, "bad.dux1n"), name="x", registry=REG)
        a.close(), b.close(), w.close()


def test_cold_export_per_segment_reads_with_plain_zstd():
    from compression import zstd
    with C.tmpdir() as d:
        w = C.new_writer(d)
        C.fill_basic(w)
        t1 = b"".join(l + b"\n" for l in w._t_lines)
        w.seal()
        w.append(C.block("late:1"))
        t2 = b"".join(l + b"\n" for l in w._t_lines)
        w.seal()
        assert sorted(os.listdir(os.path.join(w.path, "cold"))) == ["00000001.jsonl.zst", "00000002.jsonl.zst"]
        assert textview.read_cold(w.path, 1) == t1 and textview.read_cold(w.path, 2) == t2
        raw = open(os.path.join(w.path, "cold", "00000001.jsonl.zst"), "rb").read()
        assert zstd.decompress(raw) == t1 and zstd.get_frame_info(raw).dictionary_id == 0     # no dictionary needed
        w.close()


def test_proving_dual_write_and_agreement_checker():
    with C.tmpdir() as d:
        w = C.new_writer(d)
        assert json.loads(open(os.path.join(w.path, "VOLUME"), "rb").read())["proving"] is True
        C.fill_basic(w)
        w.commit()
        journal = os.path.join(w.path, "text", "journal.jsonl")
        assert open(journal, "rb").read() == b"".join(l + b"\n" for l in w._t_lines)
        sealed = open(journal, "rb").read()
        w.seal()
        w.append(C.block("late:1"))
        w.append(C.block("late:2"))
        w.commit()
        assert open(os.path.join(w.path, "text", "00000001.jsonl"), "rb").read() == sealed
        assert open(journal, "rb").read().count(b"\n") == 2
        res = prove.check_volume(w.path, registry=REG)
        assert res == {"ok": True, "problems": [], "units": 1, "tail_records": 2, "last_seq": 18}
        log = [json.loads(x) for x in open(os.path.join(w.path, "text", "check.log"), "rb").read().split(b"\n") if x]
        assert [x["what"] for x in log] == ["seal", "check"] and log[1]["ok"] is True and log[0]["leak"] == 0
        w.close()
        # the checker notices a journal that disagrees with the native file, sealed or tail
        tp = os.path.join(w.path, "text", "00000001.jsonl")
        good = open(tp, "rb").read()
        open(tp, "wb").write(good.replace(b"alpha", b"alpHa"))
        res = prove.check_volume(w.path, registry=REG, log_result=False)
        assert not res["ok"] and any(p.get("segment") == 1 and "journal" in p["what"] for p in res["problems"])
        open(tp, "wb").write(good)
        jgood = open(journal, "rb").read()
        open(journal, "wb").write(jgood.split(b"\n")[0] + b"\n")
        res = prove.check_volume(w.path, registry=REG, log_result=False)
        assert not res["ok"] and "tail" in res["problems"][0]["what"]
        open(journal, "wb").write(jgood)
        assert prove.check_volume(w.path, registry=REG, log_result=False)["ok"]


def test_proving_off_writes_no_journal():
    with C.tmpdir() as d:
        w = C.new_writer(d, proving=False)
        C.fill_basic(w)
        w.seal()
        assert os.listdir(os.path.join(w.path, "text")) == ["check.log"]
        assert os.listdir(os.path.join(w.path, "cold")) == ["00000001.jsonl.zst"]   # the cold export stays for good
        w.close()
