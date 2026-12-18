"""DuX1 cat tuple lab (scripts/dux1/cat_tuple_*.py): which cat a record of Du's refers to, by label join, written
as observer-only candidate assessments that reader `du` cannot reach.

Fixture rows only: no live file is read, nothing under data/ is touched, volumes go to pytest's temp folder.
"""
import json
import os
import sys

import pytest

DUX1 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "dux1")
sys.path.insert(0, DUX1)

import cat_tuple_join as TJ          # noqa: E402
import cat_tuple_sources as TS       # noqa: E402
import cat_tuple_volumes as TV       # noqa: E402
import journal as J                  # noqa: E402
import projection as P               # noqa: E402
import validate as V                 # noqa: E402

T = 1800000000.0


def _tup(ts, place, distant=False):
    return {"ts": ts, "place": place, "standpoint": "at_the_door", "in_transit": 0, "cat_at": None, "cat_loc": None,
            "cat_act": None, "distant": distant, "cat_ref": None, "light": "day", "sun": "morning"}


def _ref(ts, source="census", place=None, which=None, text="the cat is here"):
    return {"ts": ts, "source": source, "which": which, "distinguished": which is not None, "text": text, "place": place}


def fixture():
    return {
        "pubs": [(T, "windowsill", "watching"), (T + 2000, "garden", "stalking something"),
                 (T + 4000, "away_hunting", "hunting"), (T + 6000, "garden_wall", "facing the tom on the wall"),
                 (T + 8000, "under_desk", "hiding from the tom"), (T + 100000, "by_the_fire", "sleeping")],
        "tom_visits": [(T + 5900, T + 7900, "wall")],
        "tom_events": [(T + 7000, T + 7600, "yowl", "study")],
        "tuples": [_tup(T + 100, "study"), _tup(T + 2500, "garden"), _tup(T + 4950, "shore", distant=True),
                   _tup(T + 5200, "wood"), _tup(T + 6500, "garden"), _tup(T + 9500, "garden"),
                   _tup(T + 90000, "study")],
        "referents": [(1, _ref(T + 100)),                                    # study, she is on the windowsill: grey
                      (2, _ref(T + 2500)),                                   # garden, she is in the garden: grey
                      (3, _ref(T + 4950)),                                   # shore, far shape shown, she hunts: tom
                      (4, _ref(T + 5200)),                                   # wood, no cat in reach: neither
                      (5, _ref(T + 6500, "react", "garden")),                # both on the wall: either
                      (6, _ref(T + 9500, "look", "garden")),                 # she is under the desk, he left: neither
                      (7, _ref(T + 50000)),                                  # no tuple near, no place: unlabelled
                      (8, _ref(T + 90000)),                                  # her state is a day old: unknown, neither
                      (9, _ref(T + 6502, "census", None, "tom", "the black cat on the wall")),
                      (10, _ref(T + 102, "census", None, "grey", "my grey one"))],
        "tom_state": {"born_ts": 1.0, "scars": {"ear": "nicked"}}, "tom_ledger": {"first_ts": T + 5900},
        "grey_state": {"name": "Ash", "phase": "companion", "born_ts": 2.0, "appeared_ts": T - 9000}}


@pytest.fixture(scope="module")
def judged():
    src = fixture()
    return src, TJ.assign(src)


def test_each_verdict_comes_from_labels(judged):
    by = {r["line"]: r for r in judged[1]}
    assert (by[1]["verdict"], by[1]["cat"], by[1]["place_from"]) == ("one", TJ.GREY, "tuple")
    assert (by[2]["verdict"], by[2]["cat"]) == ("one", TJ.GREY)
    assert (by[3]["verdict"], by[3]["cat"], by[3]["tom"]) == ("one", TJ.TOM, ["distant_cat_recent"])
    assert by[4]["verdict"] == "neither" and by[4]["cat"] is None
    assert by[5]["verdict"] == "either" and by[5]["place_from"] == "record" and by[5]["tom"] == ["visit:wall"]
    assert by[6]["verdict"] == "neither"
    assert by[7]["verdict"] == "unlabelled" and by[7]["place"] is None


def test_a_stale_world_state_is_unknown_not_a_place(judged):
    by = {r["line"]: r for r in judged[1]}
    assert by[8]["verdict"] == "neither" and by[8]["grey"] is False


def test_the_tom_in_the_study_needs_the_step_or_a_sound():
    idx = TJ.Index(fixture())
    assert idx.tom_reach("study", T + 6000, T + 6100) == []            # on the wall, not seen from the study
    assert idx.tom_reach("study", T + 7100, T + 7200) == ["yowl"]      # the yowl reaches the study
    assert idx.tom_reach("garden", T + 6000, T + 6100) == ["visit:wall"]


def test_tally_by_month_and_the_bar_is_not_moved(judged):
    unsaid = [r for r in judged[1] if r["said"] is None]
    tal = TJ.tally(unsaid)
    assert tal["rows"] == 8 and tal["one"] == 3
    assert tal["counts"] == {"one_grey": 2, "one_tom": 1, "neither": 3, "either": 1, "unlabelled": 1}
    assert sum(sum(m.values()) for m in tal["by_month"].values()) == 8
    v = TJ.verdict(tal)
    assert v["met"] is False and v["one_share"] == 0.375                # 3 of 8 is under half: not met
    assert TJ.verdict({"one_share": 0.5})["met"] is False               # exactly half is not "over half"
    assert TJ.verdict({"one_share": 0.51})["met"] is True


def test_rows_where_he_said_which_cat_check_the_rule(judged):
    assert TJ.said_check(judged[1]) == {"tom": {"either": 1}, "grey": {"one_grey": 1}}


def _du(rid, t, ts, **body):
    return {"k": "block", "id": rid, "t": t + "/1", "by": "du", "times": {"experienced": ts}, "body": body}


def test_brackets_that_do_not_hang_together_say_why():
    idx = TJ.Index(fixture())
    current = {
        "enc:1": {"k": "bracket", "id": "enc:1", "t": "ENCOUNTER/1", "body": {"start": T + 10, "end": T + 60}},
        "enc:2": {"k": "bracket", "id": "enc:2", "t": "ENCOUNTER/1", "body": {"start": T + 2100, "end": T + 6500}},
        "a": _du("a", "SIGHTING", T + 10, seen_from="study", content="the cat sits."),
        "b": _du("b", "REACH", T + 60, place="study", content="I stroke her."),
        "c": _du("c", "SIGHTING", T + 2100, seen_from="garden", content="the cat stalks."),
        "d": _du("d", "REACH", T + 6500, place="garden", content="I watch the black cat and her."),
        "e": _du("e", "LOOK", T + 5200, seen_from="study", content="nothing.")}
    rows, counts = TJ.check_brackets(current, {"enc:1": ["a", "b"], "enc:2": ["c", "d", "e"]}, idx)
    assert counts["brackets"] == 2 and counts["hang_together"] == 1
    bad = [r for r in rows if not r["ok"]][0]
    assert bad["bracket"] == "enc:2" and bad["places"] == ["garden", "study"]
    assert bad["why"] == {"tom_in_reach": 1, "text_points_at_tom": 1, "grey_out_of_reach": 1, "more_than_one_place": 2}


def test_cross_attachment_finds_the_other_cat_and_the_ember_row():
    idx = TJ.Index(fixture())
    current = {
        "cat:self": {"k": "block", "id": "cat:self", "t": "CAT_IDENTITY/1", "by": "world", "body": {}},
        "st": {"k": "block", "id": "st", "t": "CAT_STATE/1", "by": "world", "body": {"activity": "facing the tom on the wall"}},
        "n": _du("n", "NAMING", T - 99999, content="I gave her a name today: Ember.", name="Ember"),
        "m": _du("m", "MENTION", T + 4950, place="shore", content="I remember the ember of the fire and the other cat."),
        "r": {"k": "rel", "id": "about:m>cat:self", "t": "ABOUT/1", "from": "m", "to": "cat:self", "body": {}}}
    x = TJ.cross_attachment(current, idx)
    assert x["entities"] == ["cat:self"] and x["about_targets"] == {"cat:self": 1}
    assert [e["id"] for e in x["ember"]] == ["n"] and x["ember"][0]["verdict"] == "unlabelled"   # "ember" the coal is not the name
    assert x["text_points_at_tom"] == ["m"] and x["tom_only_in_reach"] == ["m"]
    assert x["world_states_about_the_tom"] == 1


def test_tuple_file_is_streamed_and_cut_at_since(tmp_path):
    p = tmp_path / "tuples.jsonl"
    rows = [{"ts": T - 50, "place": "study"}, {"ts": T + 5, "place": "garden", "cat_at": "garden",
                                               "objects": {"cat": {"location": "garden"}, "distant_cat_recent": True},
                                               "sun": {"phase": "dusk"}, "thought": "x" * 70}]
    p.write_bytes(b"\n".join(json.dumps(r).encode() for r in rows) + b"\nnot json\n")
    out, bad = TS.tuples(str(p), T)
    assert bad == 1 and len(out) == 1
    assert out[0]["place"] == "garden" and out[0]["distant"] is True and out[0]["sun"] == "dusk"
    assert "thought" not in out[0]


def test_tom_visits_pair_begin_and_end():
    led = [(1, {"ts": 10.0, "kind": "visit_begin", "where": "wall"}), (2, {"ts": 20.0, "kind": "yowl", "until_s": 30}),
           (3, {"ts": 25.0, "kind": "seen", "his_place": "garden"}), (4, {"ts": 90.0, "kind": "visit_end"})]
    visits, events = TS.tom_visits(led)
    assert visits == [(10.0, 90.0, "wall")]
    assert events == [(20.0, 50.0, "yowl", None), (25.0, 25.0, "seen", "garden")]


@pytest.fixture(scope="module")
def lab(tmp_path_factory, judged):
    folder = str(tmp_path_factory.mktemp("cat_tuple"))
    src, rows = judged
    unsaid = [r for r in rows if r["said"] is None]
    vols = TV.build(unsaid, src)
    TV.write_all(folder, vols)
    rep = V.validate_dir(folder)
    P.build(folder)
    return folder, vols, rep


def test_volumes_validate_and_every_claim_is_an_observer_candidate(lab):
    _folder, vols, rep = lab
    assert rep.ok, rep.rules()
    assert len(vols[TV.OBS]) == len(vols[TV.REFS]) == 8 and len(vols[TV.WORLD]) == 2
    for a in vols[TV.OBS]:
        assert (a["k"], a["visibility"], a["status"], a["by"]) == ("assess", "lab", "candidate", "script")
        b = a["body"]
        assert b["rater"] == "script:cat_tuple_v1" and b["observer_only"] and b["uses_hidden_world_state"]
        assert isinstance(b["confidence"], str) and b["confidence"] not in ("certain", "sure", "1.0")
        assert (b["cat"] is not None) == (b["outcome"] == "one")
    assert {r["id"] for r in vols[TV.WORLD]} == {TJ.GREY, TJ.TOM}
    assert all(r["visibility"] == "lab" for r in vols[TV.WORLD] + vols[TV.SCHEMA])


def test_a_proposal_is_never_a_merge(lab):
    _folder, vols, _rep = lab
    assert not [r for v in vols.values() for r in v if r["k"] == "rel"]          # no ABOUT link to either cat
    for r in vols[TV.REFS]:
        assert "cat" not in r["body"] and "labels" not in r["body"]              # his row holds his text only
    assert TV.words({"verdict": "one", "cat": TJ.TOM, "tom": ["distant_cat_recent"]}) == "very low"
    assert TV.words({"verdict": "one", "cat": TJ.TOM, "tom": ["visit:wall"]}) == "low"
    assert TV.words({"verdict": "either", "cat": None, "tom": ["yowl"]}).startswith("none")


def test_the_auditor_is_told_which_cat(lab):
    d = TV.TupleDoor(lab[0], "lab")
    try:
        a = d.which_cat("ref:3")
        assert a["status"] == "unique" and a["proposal"]["cat"] == TJ.TOM and a["proposal"]["is_a_merge"] is False
        assert a["items"][0]["body"]["labels"]["tom_in_reach"] == ["distant_cat_recent"]
        assert d.which_cat("ref:1")["proposal"] == {"outcome": "one", "cat": TJ.GREY, "confidence": "moderate",
                                                    "rater": "script:cat_tuple_v1", "is_a_merge": False}
        assert d.which_cat("ref:5")["proposal"]["outcome"] == "either"
        assert d.which_cat("ref:999")["status"] == "insufficient"
    finally:
        d.close()


def test_reader_du_gets_nothing_about_which_cat(lab):
    d = TV.TupleDoor(lab[0], "du")
    try:
        known, unknown = d.which_cat("ref:3"), d.which_cat("ref:999")
        strip = lambda a: {k: v for k, v in a.items() if k != "args"}            # noqa: E731
        assert strip(known) == strip(unknown) and known["items"] == [] and "proposal" not in known
        assert d.get("ref:3")["status"] == "unique"                              # his own row is his to read
        assert "cat:" not in json.dumps(d.get("ref:3"))                          # and it names no cat
        for hidden in ("which:ref:3", TJ.TOM, TJ.GREY, "q:which_cat"):
            assert d.get(hidden)["items"] == []
        assert d.db.execute("SELECT COUNT(*) FROM rec WHERE vis='du' AND volume<>?", (TV.REFS,)).fetchone()[0] == 0
        assert d.db.execute("SELECT COUNT(*) FROM body_ix WHERE vis='du' AND t='WHICH_CAT/1'").fetchone()[0] == 0
        if "fts_du" in d.tables:
            n = d.db.execute("SELECT COUNT(*) FROM fts_du WHERE fts_du MATCH ?", ('"cat_tuple_v1"',)).fetchone()[0]
            assert n == 0
    finally:
        d.close()
