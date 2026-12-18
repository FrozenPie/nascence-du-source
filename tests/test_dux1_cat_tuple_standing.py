"""DuX1 cat tuple lab (scripts/dux1/cat_tuple_standing.py): the tom-only "which cat" proposals are withdrawn by the
format's own mechanism, every proposal has one of four standings, nothing is deleted, his own rows are untouched,
and reader `du` reaches none of it.

Fixture rows only for the first tests (pytest temp folder). The last test reads the real lab folder
(docs/lab/dux1_cat_tuple_data, read-only) and is skipped when the standings were not written there.
"""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "dux1"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import cat_tuple_join as TJ              # noqa: E402
import cat_tuple_standing as ST          # noqa: E402
import cat_tuple_volumes as TV           # noqa: E402
import journal as J                      # noqa: E402
import projection as P                   # noqa: E402
import validate as V                     # noqa: E402
import test_dux1_cat_tuple as BASE       # noqa: E402

T = BASE.T
# line 1 grey (read: agree), 2 grey (not read), 3 tom (read: disagree), 11 tom (not read), 12 grey (read: cannot
# tell), 13 grey (read: disagree); 4, 6, 8 neither; 5 either; 7 unlabelled
CHECKS = {1: ("agree", "purr; she was on the windowsill"), 3: ("disagree", "a study note on a book cat"),
          12: ("cannot tell", "text names no cat"), 13: ("disagree", "a cat in a book")}
WANT = {1: "checked_agreed", 2: "candidate", 3: "rejected", 11: "rejected", 12: "candidate", 13: "rejected",
        4: "unresolved", 5: "unresolved", 6: "unresolved", 7: "unresolved", 8: "unresolved"}


def source():
    src = BASE.fixture()
    src["referents"] = src["referents"][:8] + [(11, BASE._ref(T + 4953)), (12, BASE._ref(T + 103)),
                                               (13, BASE._ref(T + 104))]
    return src


@pytest.fixture(scope="module")
def lab(tmp_path_factory):
    folder = str(tmp_path_factory.mktemp("cat_tuple_standing"))
    src = source()
    rows = [r for r in TJ.assign(src) if r["said"] is None]
    TV.write_all(folder, TV.build(rows, src))
    paths = {v: J.volume_path(folder, v) for v in (TV.REFS, TV.OBS, TV.WORLD)}
    before = {v: open(p, "rb").read() for v, p in paths.items()}
    changes = ST.apply(folder, CHECKS)
    rep = V.validate_dir(folder)
    P.build(folder)
    after = {v: open(p, "rb").read() for v, p in paths.items()}
    return folder, before, after, changes, rep


def test_decide_gives_one_of_four_standings_and_promotes_only_what_was_read():
    one = lambda cat: {"outcome": "one", "cat": cat}                                    # noqa: E731
    assert ST.decide(one(TJ.GREY))[0] == "candidate"
    assert ST.decide(one(TJ.GREY), ("agree", "x"))[:3] == ("checked_agreed", ST.CHECKER, "agree")
    assert ST.decide(one(TJ.GREY), ("cannot tell", "x"))[0] == "candidate"
    assert ST.decide(one(TJ.GREY), ("disagree", "x"))[:2] == ("rejected", ST.CHECKER)
    for check in (None, ("agree", "x"), ("cannot tell", "x"), ("disagree", "book cat")):
        s, rater, _reading, why = ST.decide(one(TJ.TOM), check)                          # the whole tom half goes
        assert (s, rater) == ("rejected", ST.DIRECTED) and "0 of 20" in why
    assert "book cat" in ST.decide(one(TJ.TOM), ("disagree", "book cat"))[3]             # with the hand-check reason
    for outcome in ("either", "neither", "unlabelled"):
        assert ST.decide({"outcome": outcome, "cat": None}, ("agree", "x"))[0] == "unresolved"
    assert set(ST.STANDINGS) == {"candidate", "checked_agreed", "rejected", "unresolved"}


def test_validation_passes_and_each_proposal_has_exactly_one_standing(lab):
    folder, _b, _a, changes, rep = lab
    assert rep.ok, rep.summary()
    view = J.load_view(folder)
    stand = [r for r in view.current.values() if r.get("t") == ST.STAND_T]
    claims = [r for r in view.current.values() if r.get("t") == ST.CLAIM_T]
    assert len(stand) == len(claims) == 11
    assert {int(r["body"]["about"].split(":")[1]): r["body"]["standing"] for r in stand} == WANT
    assert ST.tally(stand) == {"candidate": 2, "checked_agreed": 1, "rejected": 3, "unresolved": 5}
    assert changes[TV.OBS]["rev"] == 3 and changes[TV.OBS]["new"] == 0 and changes[TV.OBS]["tombstone"] == 0
    for r in stand:
        assert (r["k"], r["visibility"], r["_volume"]) == ("assess", "lab", ST.STAND)
        b = r["body"]
        assert b["observer_only"] and b["target"] == "which:" + b["about"] and b["reason"]
        assert b["rater"] == {"rejected": ST.DIRECTED if b["cat"] == TJ.TOM else ST.CHECKER,
                              "checked_agreed": ST.CHECKER}.get(b["standing"], ST.MECHANICAL)
        assert r["by"] != "founder"                                   # an agent's record is never the founder's


def test_tom_claims_are_withdrawn_by_a_rejecting_revision_and_nothing_is_deleted(lab):
    folder, before, after, _c, _rep = lab
    assert after[TV.OBS].startswith(before[TV.OBS]) and len(after[TV.OBS]) > len(before[TV.OBS])   # append only
    view = J.load_view(folder)
    for line in (3, 11, 13):
        cur = view.current["which:ref:%d" % line]
        assert (cur["k"], cur["rev"], cur["replaces"], cur["status"]) == ("rev", 2, 1, "rejected")
        w = cur["body"]["withdrawn"]
        assert w["standing"] == "stand:which:ref:%d" % line and w["reason"]
        assert [x[0] for x in view.revs[cur["id"]]] == [1, 2]                   # revision 1 is still a journal line
    assert view.current["which:ref:3"]["body"]["withdrawn"]["by"] == ST.DIRECTED
    assert "a study note on a book cat" in view.current["which:ref:3"]["body"]["withdrawn"]["reason"]
    assert "hand check disagreed" not in view.current["which:ref:11"]["body"]["withdrawn"]["reason"]
    assert view.current["which:ref:3"]["body"]["cat"] == TJ.TOM                 # what was proposed is still readable
    assert not view.tombstoned
    for line in (1, 2, 12, 4, 5):                                               # nothing else was revised
        cur = view.current["which:ref:%d" % line]
        assert (cur["rev"], cur["status"]) == (1, "candidate") and "withdrawn" not in cur["body"]


def test_his_own_rows_are_untouched_and_still_reachable(lab):
    folder, before, after, _c, _rep = lab
    assert after[TV.REFS] == before[TV.REFS] and after[TV.WORLD] == before[TV.WORLD]
    d = ST.StandingDoor(folder, "du")
    try:
        for line in WANT:
            a = d.get("ref:%d" % line)
            assert a["status"] == "unique" and "cat:" not in json.dumps(a) and "standing" not in json.dumps(a)
    finally:
        d.close()


def test_the_auditor_can_filter_on_standing(lab):
    d = ST.StandingDoor(lab[0], "lab")
    try:
        assert d.standing_counts()["counts"] == {"candidate": 2, "checked_agreed": 1, "rejected": 3, "unresolved": 5}
        rej = d.by_standing("rejected")
        assert rej["count"] == 3 and [i["about"] for i in rej["items"]] == ["ref:11", "ref:13", "ref:3"]
        assert [i["about"] for i in d.by_standing("checked_agreed")["items"]] == ["ref:1"]
        assert d.by_standing("unresolved", limit=2)["truncated"] is True
        assert d.by_standing("promoted")["status"] == "insufficient"
        p = d.which_cat("ref:3")["proposal"]
        assert (p["cat"], p["standing"], p["withdrawn"], p["standing_by"]) == (TJ.TOM, "rejected", True, ST.DIRECTED)
        p = d.which_cat("ref:1")["proposal"]
        assert (p["cat"], p["standing"], p["withdrawn"]) == (TJ.GREY, "checked_agreed", False)
        assert d.which_cat("ref:2")["proposal"]["standing"] == "candidate"
        assert d.which_cat("ref:5")["proposal"]["standing"] == "unresolved"
    finally:
        d.close()


def test_reader_du_gets_not_found_for_every_proposal_and_standing(lab):
    d = ST.StandingDoor(lab[0], "du")
    try:
        strip = lambda a: {k: v for k, v in a.items() if k != "args"}            # noqa: E731
        unknown = d.which_cat("ref:999")
        for line in WANT:
            a = d.which_cat("ref:%d" % line)
            assert strip(a) == strip(unknown) and a["items"] == [] and a["missing"] == ["not found"]
            assert "proposal" not in a
            for hidden in ("which:ref:%d" % line, "stand:which:ref:%d" % line):
                assert d.get(hidden)["items"] == []
        for s in ST.STANDINGS:
            assert strip(d.by_standing(s)) == strip(d.by_standing("no such standing"))
            assert d.by_standing(s)["missing"] == ["not found"]
        assert d.standing_counts()["items"] == [] and "counts" not in d.standing_counts()
        assert d.db.execute("SELECT COUNT(*) FROM rec WHERE vis='du' AND volume<>?", (TV.REFS,)).fetchone()[0] == 0
        assert d.db.execute("SELECT COUNT(*) FROM body_ix WHERE vis='du' AND t IN (?, ?)",
                            (ST.CLAIM_T, ST.STAND_T)).fetchone()[0] == 0
        if "fts_du" in d.tables:
            for word in ('"founder"', '"withdrawn"', '"rejected"'):
                assert d.db.execute("SELECT COUNT(*) FROM fts_du WHERE fts_du MATCH ?", (word,)).fetchone()[0] == 0
    finally:
        d.close()


def test_a_second_run_appends_no_record(lab):
    folder = lab[0]
    again = ST.apply(folder, CHECKS, tag="cat-tuple-standing-2")
    for vol in (TV.SCHEMA, TV.OBS, ST.STAND):
        assert (again[vol]["new"], again[vol]["rev"], again[vol]["tombstone"]) == (0, 0, 0)
    assert V.validate_dir(folder).ok
    P.build(folder)                          # the later tests read a projection that matches the journal


def test_hand_check_sheet_is_read_by_line(tmp_path):
    p = tmp_path / "checked.tsv"
    p.write_text("# a note\nledger_line\tts_utc\treading\twhy\ttext\n31\tx\tagree\tpurr\tThe cat\n"
                 "17\tx\tdisagree\tno world cat\t[Active imagination]\n", encoding="utf-8")
    assert ST.read_checks(str(p)) == {31: ("agree", "purr"), 17: ("disagree", "no world cat")}


REAL = os.path.join(ROOT, "docs", "lab", "dux1_cat_tuple_data")


@pytest.mark.skipif(not os.path.exists(J.volume_path(REAL, ST.STAND)), reason="standings not written to the lab folder")
def test_real_lab_folder_counts_and_reader_gate():
    lab_d, du = ST.StandingDoor(REAL, "lab"), ST.StandingDoor(REAL, "du")
    try:
        counts = lab_d.standing_counts()["counts"]
        assert counts == {"candidate": 3876, "checked_agreed": 14, "rejected": 793, "unresolved": 4420}
        q = lambda sql, *a: lab_d.db.execute(sql, a).fetchone()[0]                # noqa: E731
        assert q("SELECT COUNT(*) FROM rec WHERE t=? AND current=1 AND status='rejected'", ST.CLAIM_T) == 793
        assert q("SELECT COUNT(*) FROM body_ix WHERE t=? AND key='cat' AND value=? AND id IN "
                 "(SELECT id FROM rec WHERE current=1 AND COALESCE(status, '') <> 'rejected')", ST.CLAIM_T, TJ.TOM) == 0
        assert q("SELECT COUNT(*) FROM rev_ix WHERE id LIKE 'which:%' AND rev=1") == 9103     # nothing deleted
        assert q("SELECT COUNT(*) FROM body_ix WHERE t=? AND key='reading' AND value='disagree'", ST.STAND_T) == 11
        assert q("SELECT COUNT(*) FROM rec WHERE volume=? AND current=1 AND vis='du'", TV.REFS) == 9103
        unknown = du.which_cat("ref:0")
        claims = [r[0] for r in lab_d.db.execute("SELECT value FROM body_ix WHERE t=? AND key='target'", (ST.STAND_T,))]
        assert len(claims) == 9103
        for c in claims:
            a = du.which_cat(c[len("which:"):])
            assert a["items"] == [] and a["missing"] == ["not found"] and a["status"] == unknown["status"]
            assert du.get(c)["items"] == [] and du.get("stand:" + c)["items"] == []
        assert du.db.execute("SELECT COUNT(*) FROM rec WHERE vis='du' AND volume<>?", (TV.REFS,)).fetchone()[0] == 0
    finally:
        lab_d.close()
        du.close()
