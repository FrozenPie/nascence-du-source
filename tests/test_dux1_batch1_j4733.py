"""J-4733 (DuX1 Phase 0b batch 1): chapter scale, SAME_IN on identical thought text, the ribbon geom shape.
Synthetic rows only; writes to pytest's tmp_path. No live source is read."""
import math
import os
import sys

import pytest

DUX1 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "dux1")
sys.path.insert(0, DUX1)

import journal as J              # noqa: E402
import phase0b_batch1 as B       # noqa: E402
import validate as V             # noqa: E402


@pytest.fixture(autouse=True)
def _types():
    B.register()
    yield
    B.unregister()


def _frag(fid, **kw):
    return dict({"k": "block", "id": "frag:" + fid, "t": "EXPERIENCE/1", "by": "script", "via": "t/1", "visibility": "lab",
                 "origin": "imported", "body": {"fragment_id": fid}}, **kw)


def _tup(n, thought):
    return {"k": "block", "id": "tup:%d" % n, "t": "TUPLE/1", "by": "instrument", "via": "t/1", "visibility": "lab",
            "origin": "measured", "body": {"scene": None, "objects_state": None, "body_state": None, "own": {"thought": thought}}}


def _write(folder, recs):
    J.run_conversion(str(folder), "r-1", {"v": recs}, {"v": {"store": "fixture"}}, ["v"])
    return V.validate_dir(str(folder))


def test_chapter_scale_one_block_per_chapter_with_its_members(tmp_path):
    rows = [{"fragment_id": "a", "chapter_id": "c1", "chapter_level": 0},
            {"fragment_id": "b", "chapter_id": "c1", "chapter_level": 1},
            {"fragment_id": "c1", "chapter_id": None, "chapter_level": None},
            {"fragment_id": "d", "chapter_id": "gone", "chapter_level": 0}]
    have = {"a", "b", "c1", "d"}
    recs, info = B.chapter_scale_records(rows, have)
    assert info == {"chapters": 2, "members": 3, "chapter_fragment_missing": 1, "mixed_levels": 1}
    by = {r["id"]: r for r in recs}
    c1 = by["chapter:c1"]
    assert c1["scale"] == "chapter" and c1["built_from"]["ids"] == ["frag:a", "frag:b"] and c1["built_from"]["converted"]
    assert c1["body"]["chapter_levels"] == [0, 1] and c1["body"]["chapter_fragment"] == "frag:c1"
    assert by["chapter:gone"]["body"]["chapter_fragment"] is None       # the chapter's own row is not in the source
    rep = _write(tmp_path, [_frag(f) for f in sorted(have)] + recs)
    assert rep.ok, rep.errors[:3]
    assert B.chapters_to_json(J.load_view(str(tmp_path))) == {"c1": ["a", "b"], "gone": ["d"]}


def test_chapter_type_is_refused_when_not_registered(tmp_path):
    recs, _ = B.chapter_scale_records([{"fragment_id": "a", "chapter_id": "c1", "chapter_level": 0}], {"a"})
    B.unregister()
    assert _write(tmp_path, recs).has("V12")


def test_same_in_links_identical_thought_text_and_nothing_else(tmp_path):
    tups = [_tup(1, "The cat is by the door."), _tup(2, "the  cat is by\nthe door."), _tup(3, "The cat is by the door"),
            _tup(4, "The cat is by the door."), _tup(5, ""), _tup(6, "Rain again."), _tup(7, "The cat is by the doors.")]
    thoughts = B.tuple_thoughts(tups)
    assert [t[0] for t in thoughts] == ["tup:1", "tup:2", "tup:3", "tup:4", "tup:6", "tup:7"]     # the empty thought is not a thought
    rels, info = B.same_text_records(thoughts)
    assert info == {"thoughts": 6, "groups": 1, "rels": 3, "raw_differs": 2}
    assert [(r["from"], r["to"], r["body"]["raw_text_equal"]) for r in rels] == [("tup:2", "tup:1", False), ("tup:3", "tup:1", False), ("tup:4", "tup:1", True)]
    assert all(r["t"] == "SAME_IN/1" and r["body"]["respect"] == "thought_text" and r["body"]["exact"] is True
               and r["status"] == "candidate" and r["visibility"] == "lab" for r in rels)
    # a missing full stop is the same text (D-1550 B); one changed word is not: no near-duplicate claims
    assert not any("tup:7" in (r["from"], r["to"]) for r in rels)
    rep = _write(tmp_path, tups + rels)
    assert rep.ok, rep.errors[:3]


def test_exact_rule_drops_punctuation_and_nothing_more():
    n = B.normal_text
    assert n("Well-being, \u201cyes\u201d...") == n("well being yes")
    assert n("I don't.") == n("i don\u2019t")
    assert n("its own") != n("it's own")              # punctuation leaves a word break, words never run together
    assert n("a < b") != n("a > b")                   # symbols are not punctuation
    assert n("...") == n("...") != n("?!") and n("...")


def test_ribbon_width_and_twist_are_the_stated_arithmetic(tmp_path):
    measured = [[0, 0.0, 0.0], [1, 0.0, 0.0], [2, 0.5, 0.5], [3, 1.0, 1.0]]
    summary = [[0, 3.0, 4.0], [1, 0.0, 2.0], [2, 0.5, 0.5], [3, 2.0, 1.0]]
    rec = B.ribbon_record("fixture", ["energy", "brightness"], measured, summary, {"store": "fixture"})
    body = rec["body"]
    assert rec["k"] == "geom" and rec["t"] == "RIBBON/1" and body["shape"] == "ribbon"
    assert body["width"] == [5.0, 2.0, 0.0, 1.0]
    assert body["twist_deg"][0] == pytest.approx(math.degrees(math.acos(0.8)))
    assert body["twist_deg"][1:] == [None, None]                       # a zero offset has no direction
    assert body["stats"]["width_mean"] == 2.0 and body["stats"]["width_p90"] == 5.0
    assert body["stats"]["twist_undefined_steps"] == 2
    assert body["channels"] == {"measured": measured, "summary": summary}        # both channels whole
    rep = _write(tmp_path, [rec])
    assert rep.ok, rep.errors[:3]
    back = J.load_view(str(tmp_path)).current["geom:ribbon:fixture"]["body"]
    assert back["width"] == body["width"] and back["channels"] == body["channels"]


def test_ribbon_refuses_channels_that_do_not_line_up():
    with pytest.raises(ValueError):
        B.ribbon_record("x", ["e"], [[0, 1.0], [1, 1.0]], [[0, 1.0]], {"store": "fixture"})
    with pytest.raises(ValueError):
        B.ribbon_record("x", ["e"], [[0, 1.0]], [[5, 1.0]], {"store": "fixture"})


def test_a_ribbon_is_never_readable_by_du_as_a_script_candidate(tmp_path):
    rec = B.ribbon_record("x", ["e"], [[0, 1.0]], [[0, 2.0]], {"store": "fixture"})
    rec["visibility"] = "du"
    assert _write(tmp_path, [rec]).has("V11")


# ---------------------------------------------------------------- D-1231: both builders inside a conversion run
def test_conversion_records_wire_both_builders_across_two_volumes(tmp_path):
    rows = [{"fragment_id": "a", "chapter_id": "c1", "chapter_level": 0, "content": "x"},
            {"fragment_id": "b", "chapter_id": "c1", "chapter_level": 0, "content": "y"},
            {"fragment_id": "c", "chapter_id": None, "chapter_level": None, "content": "z"}]
    tups = [_tup(1, "Rain again."), _tup(2, "rain  again."), _tup(3, "Sun.")]
    B.unregister()                                           # the wiring registers the type itself
    recs, info = B.conversion_records(rows, {"a", "b", "c"}, tups)
    assert info["ruling"] == "D-1231" and info["chapter_scale"]["chapters"] == 1 and info["same_text"]["rels"] == 1
    assert sorted(r["t"] for r in recs) == ["CHAPTER/1", "SAME_IN/1"]
    rel = next(r for r in recs if r["t"] == "SAME_IN/1")
    assert (rel["from"], rel["to"], rel["from_vol"], rel["to_vol"]) == ("tup:2", "tup:1", "tuples", "tuples")
    folder = str(tmp_path)
    J.run_conversion(folder, "r-1", {"memory": [_frag(f) for f in "abc"], "links": recs, "tuples": tups},
                     {v: {"store": "fixture"} for v in ("memory", "links", "tuples")}, ["memory", "links", "tuples"])
    rep = V.validate_dir(folder)
    assert rep.ok, rep.errors[:3]
    assert not rep.unresolved                                # both ends of the cross-volume rel are found
    assert B.conversion_round_trip(J.load_view(folder), rows) == {"chapters": 1, "mismatch": 0}
    assert B.conversion_round_trip(J.load_view(folder), rows + [{"fragment_id": "d", "chapter_id": "c2"}])["mismatch"] == 1


def test_the_lab_build_calls_the_wiring():
    import build_phase0 as BP
    import inspect
    src = inspect.getsource(BP.gather)
    assert "B1.conversion_records(" in src and "lrecs += b1recs" in src
    assert "chapter_scale" in inspect.getsource(BP.round_trip)


# ---------------------------------------------------------------- D-1228: the F-2017 ribbon builder (no audio here)
def test_f2017_ribbon_channels_and_comparison_on_a_small_piece(tmp_path):
    import ribbon_f2017 as RB
    feats = {"sections": [
        {"start_s": 0.0, "energy": 2.0, "brightness_hz": 2000.0, "onset_density": 4.0,
         "string6": [[2.0, 2000.0, 4.0, 0, 0, 0], [1.0, 1000.0, 0.0, 0, 0, 0]]},
        {"start_s": 2.0, "energy": 4.0, "brightness_hz": 8000.0, "onset_density": 16.0,
         "string6": [[4.0, 4000.0, 8.0, 0, 0, 0], [3.0, 3000.0, 6.0, 0, 0, 0], [0.001, 100.0, 0.0, 0, 0, 0]]}]}
    measured, summary, sec_of = RB.channels(feats)
    assert len(measured) == 4 and sec_of == [0, 0, 1, 1]                  # the last, partial second is left out
    assert measured[0] == [0, 0.5, 0.5, 0.5] and summary[0] == [0, 0.5, 0.5, 0.5]
    assert summary[2] == [2, 1.0, 1.0, 1.0]                               # clipped to the top of each scale
    assert measured[1] == [1, 0.25, 0.25, 0.0] and len(RB.channels(feats, drop_last_partial=False)[0]) == 5
    rec = RB.ribbon(feats, "fixture", "md5")
    assert rec["t"] == "RIBBON/1" and rec["src"]["finding"] == "F-2017" and rec["src"]["ruling"] == "D-1228"
    assert rec["body"]["width"][0] == 0.0 and abs(rec["body"]["width"][1] - math.sqrt(0.0625 * 2 + 0.25)) < 1e-12
    assert [p["seconds"] for p in rec["body"]["sections"]] == [2, 2] and RB._self_check(rec)
    cmp_ = RB.compare(rec)
    assert cmp_["recomputed"]["seconds"] == 4 and cmp_["difference"]["seconds"] is False   # not the 520 s of F-2017
    assert _write(tmp_path, [rec]).ok
