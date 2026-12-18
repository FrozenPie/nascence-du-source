"""J-5384: DuX1 links across volumes (plan jsondu sec 3.4b, D-1192 rules 2, 3, 4, 5, 7).

Fixture: scripts/dux1/crossvol_cat.py, built from COPIES of the cat files under docs/lab/dux1_crossvol_data/src
(made once by `python scripts/dux1/crossvol_cat.py`). Volumes are written to pytest's temp folder. Lab only: no
model call, nothing under data/ is written, nothing in Du imports the code under test.
"""
import json
import os
import shutil
import sys

import pytest

DUX1 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "dux1")
sys.path.insert(0, DUX1)

import crossvol_cat as X      # noqa: E402
import door as D              # noqa: E402
import journal as J           # noqa: E402
import projection as P        # noqa: E402
import validate as V          # noqa: E402

pytestmark = pytest.mark.skipif(not X.have_sources(), reason="source copies missing: run scripts/dux1/crossvol_cat.py")


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    """The six-run fixture, built once. Tests that change it work on a copy."""
    folder = str(tmp_path_factory.mktemp("crossvol_base"))
    first = X.build(folder)
    return folder, first


def _copy(base_folder, tmp_path):
    dst = str(tmp_path / "vol")
    shutil.copytree(base_folder, dst)
    return dst


def _state(name):
    with open(os.path.join(X.SRC, name), encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- rule 5: not yet written
def test_cross_volume_link_to_unwritten_target_is_unresolved_not_an_error(tmp_path):
    folder = str(tmp_path)
    X.build(folder, upto=2)                       # schema and Du's volume only: the cat has written nothing
    rep = V.validate_dir(folder)
    assert rep.ok, rep.summary()
    assert len(rep.unresolved) == X.N_PERCEPTS
    assert {u["to"] for u in rep.unresolved} == {"cat:self"} and {u["to_vol"] for u in rep.unresolved} == {"cat"}
    P.build(folder)                               # an unresolved link does not stop the projection
    X.write(folder, "cat-1", "cat", [X.cat_state_record(X.SRC, "cat_state.json.prev")])
    rep = V.validate_dir(folder)
    assert rep.ok and rep.unresolved == []        # the cat wrote: every link now resolves


def test_same_volume_link_to_unwritten_target_stays_an_error(base, tmp_path):
    folder = _copy(base[0], tmp_path)
    p = base[1]
    X.write(folder, "du-2", "du_percepts", [X.rel("du_percepts", "bad:1", "REFERS_TO/1", p, "percept:none"),
                                            X.rel("du_percepts", "bad:2", "REFERS_TO/1", p, "percept:none2",
                                                  to_vol="du_percepts")])
    rep = V.validate_dir(folder)
    assert sorted(e["id"] for e in rep.errors if e["rule"] == "V06") == ["bad:1", "bad:2"]
    assert rep.unresolved == []


def test_link_naming_the_wrong_volume_is_refused(base, tmp_path):
    folder = _copy(base[0], tmp_path)
    X.write(folder, "du-2", "du_percepts", [X.rel("du_percepts", "bad:3", "REFERS_TO/1", base[1], "cat:self",
                                                  to_vol="tom")])
    rep = V.validate_dir(folder)
    assert [e["id"] for e in rep.errors] == ["bad:3"] and rep.errors[0]["rule"] == "V06"


# ---------------------------------------------------------------- rule 3: a link may pin a revision
def test_pinned_read_returns_the_old_revision_after_the_cat_record_is_revised(base):
    folder, p = base
    assert V.validate_dir(folder).ok
    P.build(folder)
    old, new = _state("cat_state.json.prev"), _state("cat_state.json")
    d = D.Door(folder, "lab")
    try:
        cur = d.get("cat:self")["items"][0]
        pinned = d.follow("pof:" + p)
        ev = [it for it in d.evidence_for(p, 1, 50)["items"] if it["id"] == "cat:self"]
        env = d.follow("pof:" + p, depth="envelope")["items"][0]
    finally:
        d.close()
    assert cur["rev"] == 2 and cur["body"]["copy_of"] == "data/cat_state.json"
    assert cur["body"]["last_seen"] == new["last_seen"]
    assert pinned["status"] == "unique" and pinned["to_rev"] == 1
    rec = pinned["items"][0]
    assert rec.get("rev", 1) == 1 and rec["body"]["copy_of"] == "data/cat_state.json.prev"
    assert {k: v for k, v in rec["body"].items() if k != "copy_of"} == {k: v for k, v in old.items()
                                                                        if not k.startswith("_")}
    assert len(ev) == 1 and ev[0]["link"]["to_rev"] == 1 and ev[0]["record"].get("rev", 1) == 1   # the edge carries the pin
    assert env.get("rev", 1) == 1 and env["t"] == "CAT_STATE/1" and "body" not in env


def test_unpinned_link_means_the_current_revision(base, tmp_path):
    folder = _copy(base[0], tmp_path)
    X.write(folder, "obs-2", "observer", [X.rel("observer", "see:cat", "RATES/1", "rating:" + base[1], "cat:self",
                                                to_vol="cat")])
    assert V.validate_dir(folder).ok
    P.build(folder)
    d = D.Door(folder, "lab")
    try:
        ans = d.follow("see:cat")
    finally:
        d.close()
    assert ans["items"][0]["rev"] == 2 and "to_rev" not in ans


# ---------------------------------------------------------------- rule 2: one owning volume per kind
def test_kind_written_by_the_wrong_volume_is_refused(base, tmp_path):
    folder = _copy(base[0], tmp_path)
    stolen = X.blk("du_percepts", "cat:copy", "CAT_STATE/1", "script", {"note": "Du's volume writing the cat's kind"},
                   status="candidate")
    X.write(folder, "du-2", "du_percepts", [stolen])
    rep = V.validate_dir(folder)
    bad = [e for e in rep.errors if e["rule"] == "V17"]
    assert len(bad) == 1 and bad[0]["volume"] == "du_percepts" and bad[0]["id"] == "cat:copy"
    assert "'cat'" in bad[0]["msg"]
    with pytest.raises(RuntimeError):
        P.build(folder)                           # a folder that fails validation gets no projection


def test_every_kind_in_the_fixture_has_one_owner_and_the_fixture_is_clean(base):
    folder, _ = base
    owners = V.kind_owners(folder)
    assert owners == X.OWNERS
    view = J.load_view(folder)
    for rec in view.current.values():
        assert owners[rec["t"].split("/")[0]] == rec["_volume"] if "t" in rec else True
    rep = V.validate_dir(folder)
    assert rep.ok and rep.unresolved == []


# ---------------------------------------------------------------- rule 4: the reasons
LINKS = ("ref:never", "ref:hidden", "ref:gone", "ref:quar")


@pytest.fixture()
def four(base, tmp_path):
    """One percept with five links: four whose target cannot be reached, each for a different reason, and one
    that can (the control)."""
    folder = _copy(base[0], tmp_path)
    p = base[1]
    ev = [r["id"] for r in X.cat_events(X.SRC)]
    tev = [r["id"] for r in X.tom_events(X.SRC)]
    revised = dict(X.cat_events(X.SRC)[0])
    revised["body"] = dict(revised["body"], corrected="a later correction by the cat's writer")
    X.write(folder, "cat-3", "cat", [revised])                              # ev[0] becomes revision 2
    X.write(folder, "du-2", "du_percepts", [
        X.rel("du_percepts", "ref:never", "REFERS_TO/1", p, "cat:ghost", vis="du", to_vol="cat"),
        X.rel("du_percepts", "ref:hidden", "REFERS_TO/1", p, "cat:self", vis="lab", to_vol="cat"),
        X.rel("du_percepts", "ref:gone", "REFERS_TO/1", p, tev[0], vis="du", to_vol="tom"),
        X.rel("du_percepts", "ref:quar", "REFERS_TO/1", p, ev[0], vis="du", to_vol="cat", to_rev=2),
        X.rel("du_percepts", "ref:ok", "REFERS_TO/1", p, ev[1], vis="du", to_vol="cat")])
    assert V.validate_dir(folder).ok
    J.quarantine_run(folder, "cat-3", "fixture: the correction is undone")  # revision 2 of ev[0] is set aside
    rep = V.validate_dir(folder)
    assert rep.ok, rep.summary()
    assert sorted(u["id"] for u in rep.unresolved) == ["ref:never", "ref:quar"]
    P.build(folder)
    os.rename(J.volume_path(folder, "tom"), J.volume_path(folder, "tom") + ".away")   # the tom volume is unavailable
    return folder, p, ev


def test_four_unreachable_reasons_are_told_apart_for_lab(four):
    folder, p, ev = four
    d = D.Door(folder, "lab")
    try:
        as_du = {r: d.follow(r, as_reader="du") for r in LINKS}
        own = {r: d.follow(r) for r in LINKS}
        walked = d.evidence_for(p, 1, 50)
        ok = d.follow("ref:ok", as_reader="du")
    finally:
        d.close()
    reasons = {r: a["unreachable"]["reason"] for r, a in as_du.items()}
    assert reasons == {"ref:never": "never_existed", "ref:hidden": "hidden", "ref:gone": "volume_unavailable",
                       "ref:quar": "quarantined"}
    assert all(a["items"] == [] and a["unreachable"]["for_reader"] == "du" for a in as_du.values())
    assert set(reasons.values()) <= set(D.REASONS)
    # the lab reader itself reaches the hidden record; the other three are unreachable for it too, same reasons
    assert own["ref:hidden"]["items"][0]["id"] == "cat:self"
    assert {r: own[r]["unreachable"]["reason"] for r in LINKS if r != "ref:hidden"} == {
        "ref:never": "never_existed", "ref:gone": "volume_unavailable", "ref:quar": "quarantined"}
    assert ok["status"] == "unique" and ok["items"][0]["id"] == ev[1]
    # evidence_for no longer skips them silently for lab
    told = {u["rel"]: u["reason"] for u in walked["unreachable"]}
    assert told["ref:never"] == "never_existed" and told["ref:quar"] == "quarantined"


def test_four_unreachable_reasons_are_byte_identical_for_du(four):
    folder, p, ev = four
    d = D.Door(folder, "du")
    try:
        got = {r: d.follow(r) for r in LINKS + ("ref:no_such_link",)}
        ok = d.follow("ref:ok")
        walked = d.evidence_for(p, 1, 50)
    finally:
        d.close()

    def shape(ans):                               # everything but the echo of the question asked
        return json.dumps({k: v for k, v in ans.items() if k != "args"}, sort_keys=True).encode("utf-8")
    shapes = {shape(a) for a in got.values()}
    assert len(shapes) == 1, got
    one = got["ref:never"]
    assert one["status"] == "insufficient" and one["items"] == [] and one["missing"] == ["not found"]
    assert "unreachable" not in one and "tom" not in shape(one).decode("utf-8")
    assert all(set(a["args"]) == {"rel", "depth"} for a in got.values())
    # the control: Du's door does follow a link when both ends are his to read, so the sameness is not empty
    assert ok["status"] == "unique" and ok["items"][0]["id"] == ev[1] and shape(ok) not in shapes
    assert "unreachable" not in walked and all(it["id"] != "cat:self" for it in walked["items"])
    with pytest.raises(ValueError):
        D.Door(folder, "du").follow("ref:ok", as_reader="lab")


# ---------------------------------------------------------------- rule 7: never more visible than either end
def test_link_readable_by_du_may_not_pin_a_hidden_revision(base, tmp_path):
    folder = _copy(base[0], tmp_path)
    p = base[1]
    hidden = X.blk("cat", "catev:x", "CAT_EVENT/1", "instrument", {"note": "first written hidden"}, vis="lab")
    X.write(folder, "cat-3", "cat", [hidden])
    X.write(folder, "cat-4", "cat", [dict(hidden, visibility="du", body={"note": "later made readable"})])
    X.write(folder, "du-2", "du_percepts", [
        X.rel("du_percepts", "ref:cur", "REFERS_TO/1", p, "catev:x", vis="du", to_vol="cat"),
        X.rel("du_percepts", "ref:old", "REFERS_TO/1", p, "catev:x", vis="du", to_vol="cat", to_rev=1)])
    rep = V.validate_dir(folder)
    assert [(e["rule"], e["id"]) for e in rep.errors] == [("V11", "ref:old")]
    P.build(folder, allow_damaged=True)           # even if it were built, the door does not hand it over
    d = D.Door(folder, "du")
    try:
        old, cur = d.follow("ref:old"), d.follow("ref:cur")
    finally:
        d.close()
    assert old["items"] == [] and old["missing"] == ["not found"]
    assert cur["items"][0]["body"] == {"note": "later made readable"}


# ---------------------------------------------------------------- a situation across three volumes
def test_bracket_with_members_in_three_volumes_is_returned_whole_from_any_member(base):
    folder, p = base
    P.build(folder)
    members = ["cat:self", p, "rating:" + p]
    d = D.Door(folder, "lab")
    try:
        got = {m: d.situation(m) for m in members}
    finally:
        d.close()
    du = D.Door(folder, "du")
    try:
        du_ans = du.situation(p)
    finally:
        du.close()
    for m, ans in got.items():
        assert ans["status"] == "unique", (m, ans["missing"])
        item = ans["items"][0]
        assert item["bracket"] == "sit:1" and "unreachable" not in item
        assert sorted(x["id"] for x in item["members"]) == sorted(members)
        assert {x["volume"] for x in item["members"]} == {"cat", "du_percepts", "observer"}
        assert all(x["record"]["id"] == x["id"] for x in item["members"])
    assert got[members[0]]["items"] == got[members[1]]["items"] == got[members[2]]["items"]
    assert du_ans["items"] == [] and du_ans["status"] == "insufficient"     # the bracket is hidden from Du
