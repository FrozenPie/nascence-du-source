"""DuX1 factories and door: the founder rulings of 2026-12-02 (J-5405; scripts/dux1/factory_rulings.py, door.py,
door_streams.py).

  D-1232 C  reader du gets `not found` at every depth when the volume file is gone; the lab reader keeps the
            projection's answer at depth id and envelope, with a note
  D-1233 D  the door reports both identity counts and names the doubted claims; a doubt does not reject a claim
  D-1227 A  a function station is re-keyed to `fac:fn:` by revision; every link to the old id still resolves
  D-1234 A  the seven lumped `_think` claims are withdrawn and replaced by block-to-station claims
  D-1235 B  PART_OF links; a hop is counted at the function only; `parts_of` answers for the file-level factory

Lab only: volumes go to pytest's temp folder; nothing under data/ is read or written; no model call.
"""
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
DUX1 = os.path.join(os.path.dirname(HERE), "scripts", "dux1")
for p in (DUX1, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

import alias_claims as A              # noqa: E402
import door as D                      # noqa: E402
import door_streams as DS             # noqa: E402
import factory_rulings as R           # noqa: E402
import journal as J                   # noqa: E402
import named_stations as NS           # noqa: E402
import native_streams as N            # noqa: E402
import projection as P                # noqa: E402
import stands_claims as SC            # noqa: E402
import test_dux1_stands_for as SF     # noqa: E402
import validate as V                  # noqa: E402
from test_dux1_streams import gone    # noqa: E402,F401  (a fixture: volume `b` deleted after the projection is built)

M, RV, F = N.MAP, N.REVIEW, "fac:s:"


# ---------------------------------------------------------------- D-1232
def test_du_gets_not_found_at_every_depth_when_the_volume_file_is_gone(gone):   # noqa: F811
    folder, _whole = gone
    du, lab = D.Door(folder, "du"), D.Door(folder, "lab")
    never = {k: v for k, v in du.get("b:never").items() if k != "args"}
    for depth in D.DEPTHS:
        lost = du.get("b:far", depth)
        assert lost["status"] == "insufficient" and lost["items"] == [] and lost["missing"] == D.NOT_FOUND, depth
        assert "volume" not in str(lost) and "note" not in lost, depth
        assert {k: v for k, v in lost.items() if k != "args"} == dict(never), depth
    assert du.opened == []                                    # he is answered before any file is tried
    for depth, item in (("id", {"id": "b:far"}), ("envelope", None)):
        seen = lab.get("b:far", depth)                        # the lab reader keeps the projection's answer
        assert len(seen["items"]) == 1 and seen["status"] == "partial", depth
        assert seen["missing"] == ["volume b is missing"] and "projection" in seen["note"], depth
        if item is not None:
            assert seen["items"] == [item]
        else:
            assert seen["items"][0]["id"] == "b:far" and "body" not in seen["items"][0]
    body = lab.get("b:far", "body")                           # as before: no item, the part is named, no note
    assert body["status"] == "partial" and body["items"] == [] and "note" not in body
    here = lab.get("a:lonely", "id")                          # a record whose volume is there: nothing changes
    assert here["status"] == "unique" and "note" not in here and du.get("a:lonely", "id")["status"] == "unique"
    du.close(), lab.close()


# ---------------------------------------------------------------- D-1233
def _doubt(folder, slug_, why="two functions"):
    cur = J.load_view(folder).current
    recs = R.doubt_records(cur, {slug_: (A.SOMEWHAT, why)})
    R.append(folder, {RV: recs}, run_id="doubt-%d" % len(J.read_manifest(folder)["runs"]))
    P.build(folder)
    return recs


def test_the_door_reports_both_counts_and_names_the_doubted_claim(tmp_path):
    folder = SF._fixture(str(tmp_path))
    P.build(folder)
    before = SF._impact(folder)
    assert before["identities_without_disputed"] == before["identities"] and before["disputed_claims"] == []
    recs = _doubt(folder, "c")
    assert V.validate_dir(folder).ok
    assert [r["t"] for r in recs] == ["DOUBT/1", "DOUBTS/1"]
    after = SF._impact(folder)
    assert after["identities"] == before["identities"]                       # the doubted claim still stands
    assert after["identities_without_disputed"] == before["identities"] + 1  # ... and the other count leaves it out
    assert [(d["claim"], d["alias"], d["canonical"]) for d in after["disputed_claims"]] == [
        ("same:" + F + "c", F + "c", F + "a")]
    assert after["disputed_claims"][0]["doubts"][0]["rater"] == A.RATER
    assert after["disputed_claims"][0]["doubts"][0]["reason"] == "two functions"
    got = {x["factory"]: x for x in after["items"]}
    assert got[F + "a"]["aliases_disputed"] == [F + "c"] and F + "c" not in got
    assert SF._impact(folder, same=False) == SF._impact(folder, same=False)
    assert "disputed_claims" not in SF._impact(folder, same=False)           # as written: no claim is followed
    split = SF._impact(folder, split=True)
    assert split["identities_without_disputed"] == split["identities"] + 1
    d = DS.StreamDoor(folder, "lab")
    same = d.same_as(F + "c")
    assert same["canonical"] == F + "a" and [x["claim"] for x in same["disputed_claims"]] == ["same:" + F + "c"]
    assert [x["disputed"] for x in same["items"] if not x["canonical"]] == [True]
    assert d.count_by("DOUBT", "method")["items"] == [{"value": A.METHOD, "count": 1}]
    d.close()
    du = DS.StreamDoor(folder, "du")
    assert du.factories_by_impact()["missing"] == D.NOT_FOUND                # a lab question, as before
    du.close()


def test_a_doubt_needs_a_standing_claim_and_a_rejected_doubt_is_not_counted(tmp_path):
    folder = SF._fixture(str(tmp_path))
    with pytest.raises(ValueError, match="no standing claim to doubt"):
        R.doubt_records(J.load_view(folder).current, {"nope": (A.SOMEWHAT, "x")})
    recs = _doubt(folder, "c")
    SF._revise(folder, recs[0]["id"], status="rejected")
    after = SF._impact(folder)
    assert after["disputed_claims"] == [] and after["identities_without_disputed"] == after["identities"]


# ---------------------------------------------------------------- D-1227
def test_function_names_and_the_function_id_space():
    for name in ("dispatch.dispatch", "_route_act", "store_fragment", "InnerMonologueNode._think", "a.b.c()"):
        assert N.is_function_name(name), name
    for name in ("look gate", "_think trigger", "record_reply + store_fragment", "wandering.render (the trail)",
                 "Orchestrator", "concerns (current concerns)"):
        assert not N.is_function_name(name), name
    assert N.fn_id("concerns.current_concerns") == "fac:fn:concerns.current_concerns"
    assert N.fn_id("a.b()") == "fac:fn:a.b" and N.fn_id("fac:fn:a.b") == "fac:fn:a.b"
    # the collision D-1227 was opened for: the function and the census name of its file no longer share an id
    assert N.factory_ids("concerns (current concerns)") == N.factory_ids("concerns.current_concerns")
    assert N.fn_id("concerns.current_concerns") not in N.factory_ids("concerns (current concerns)")


def test_rekey_by_revision_keeps_every_link_and_count(tmp_path):
    folder = SF._fixture(str(tmp_path))
    P.build(folder)
    before = SF._impact(folder)
    cur = J.load_view(folder).current
    vols, rekeyed = R.rekey_records(cur)
    assert rekeyed and all(new.startswith(N.FN) and old.startswith(F) for old, new in rekeyed.items())
    assert F + "c" not in rekeyed                                           # a spelling of `a`, not a station
    old_bytes = {v: open(J.volume_path(folder, v), "rb").read() for v in (M, RV)}
    counts = R.append(folder, vols, run_id="rekey-1")
    assert counts["rev"] == len(rekeyed) and counts["tombstone"] == 0
    for v in (M, RV):
        assert open(J.volume_path(folder, v), "rb").read().startswith(old_bytes[v])     # nothing rewritten
    assert V.validate_dir(folder).ok
    P.build(folder)
    after = SF._impact(folder)
    assert after["identities"] == before["identities"]
    cur = J.load_view(folder).current
    d = DS.StreamDoor(folder, "lab")
    for old, new in rekeyed.items():
        assert cur[old]["body"]["rekeyed_to"] == new and cur[new]["body"]["rekeyed_from"] == old
        assert cur[old]["rev"] == 2 and cur[new]["t"] == "FACTORY/1"
        assert d.canonical_of(old) == new
    assert all(r.get("rev", 1) == 1 for r in cur.values() if r.get("t") in ("RUNS_AT/1", "ALIAS/1", "CANONICAL/1")
               and r.get("via") != R.VIA)                                   # no link was repointed
    was = {x["factory"]: x for x in before["items"]}
    now = {x["factory"]: x for x in after["items"]}
    for old, new in rekeyed.items():
        if old in was:
            assert (now[new]["streams"], now[new]["hops"]) == (was[old]["streams"], was[old]["hops"])
            assert old in now[new]["aliases"] and old not in now
    if F + "a" in rekeyed:                                                  # the alias claim on the old id still lands
        assert d.canonical_of(F + "c") == rekeyed[F + "a"]
    d.close()
    with pytest.raises(ValueError, match="two function stations give"):
        twin = dict(cur[F + "c"], id=F + "twin", body=dict(cur[F + "a"]["body"]))
        R.rekey_records({k: v for k, v in dict(J.load_view(SF._fixture(str(tmp_path / "x"))).current,
                                               **{F + "twin": twin}).items()})


# ---------------------------------------------------------------- D-1235 on a small folder
def test_part_of_is_never_counted_and_parts_of_answers_for_the_whole(tmp_path):
    folder = SF._fixture(str(tmp_path))
    whole = N._blk(M, F + "the_file", "FACTORY", {"key": "the file", "kind": "script", "name": "the file",
                                                  "names": ["the file"], "census": {"file": "x.py"}})
    link = R._rel("PART_OF", F + "a", F + "the_file", "fixture", to_vol=None)
    R.append(folder, {M: [whole, link]}, run_id="po-1")
    assert V.validate_dir(folder).ok
    P.build(folder)
    ans = SF._impact(folder)
    got = {x["factory"]: x for x in ans["items"]}
    assert F + "the_file" not in got                                        # no hop was added to the whole
    d = DS.StreamDoor(folder, "lab")
    parts = d.parts_of(F + "the_file")
    assert [x["part"] for x in parts["items"]] == [F + "a"]
    assert parts["items"][0]["hops"] == got[F + "a"]["hops"] == parts["hops_at_parts"] > 0
    assert parts["hops_at_the_factory_itself"] == 0
    assert d.parts_of(F + "a")["missing"] == ["no PART_OF link names it"]
    assert d.parts_of("fac:s:nope")["missing"] == D.NOT_FOUND
    d.close()
    du = DS.StreamDoor(folder, "du")
    assert du.parts_of(F + "the_file")["missing"] == D.NOT_FOUND
    du.close()


def test_census_file_field_is_read_without_guessing():
    assert R.census_files("core/a.py") == ["core/a.py"]
    assert R.census_files("core/actions.py + hands.py + dispatch.py") == ["core/actions.py", "core/hands.py",
                                                                          "core/dispatch.py"]
    assert R.census_files("core/sky.py + core/heavens.py") == ["core/sky.py", "core/heavens.py"]
    assert R.census_files("core/life.py (+life_birds, life_mammals)") == ["core/life.py"]
    assert R.census_files("core/*_shadow.py, tag_capture, etc.") == [] and R.census_files(None) == []


# ---------------------------------------------------------------- the real tables, in a temp copy
def _has_commits():
    for rev in (R.HOPS_AT, R.MAP_TREE):
        if subprocess.run(["git", "cat-file", "-e", rev + "^{commit}"], cwd=N.REPO, capture_output=True).returncode:
            return False
    return True


def test_the_block_table_is_what_the_two_trees_and_the_block_map_say():
    if not _has_commits() or not os.path.exists(os.path.join(N.REPO, R.BLOCKS_TSV)):
        pytest.skip("the two commits or the block map tsv are not here")
    assert R.verify_blocks() == []
    wrong = [("think_trigger", [(6214, 6220, "think.post.self_interrogation", "store_thought")])]
    assert R.verify_blocks(wrong) and R.verify_blocks([("x", [(3200, 3210, "think.post.pursuits_observe", "observers")])])
    assert sorted(R.WITHDRAW) == sorted(a for a, _spans in R.BLOCKS if a != "think_trigger")
    assert len(R.WITHDRAW) == 7 and len(R.DOUBTS) == 2
    assert len(R.station_rows()) == 25


def test_the_real_tables_against_the_real_stream_records(tmp_path):
    if J.last_run(A.SRC) is None or not os.path.exists(os.path.join(N.REPO, R.STATIONS_TSV)):
        pytest.skip("docs/lab/dux1_streams_data is not built, or the block map tsv is not here")
    source = SF._digest(A.SRC)
    out = str(tmp_path / "volumes")
    A.main(A.SRC, out)
    SC.main(out)
    NS.main(out)
    old = {v: open(J.volume_path(out, v), "rb").read() for v in (M, RV)}
    res = R.main(out, str(tmp_path))
    assert res["validator_ok"], res["errors"]
    for v in (M, RV):
        assert open(J.volume_path(out, v), "rb").read().startswith(old[v])
    info, b, a = res["info"], res["before"], res["after"]
    assert res["written"]["tombstone"] == 0 and res["written"]["rev"] == info["rekeyed"] + 3 * len(R.WITHDRAW)
    assert a["as_written"] == b["as_written"] and a["changes_no_factory"] == b["changes_no_factory"]
    assert a["unresolved_links"] == b["unresolved_links"]
    # D-1233: no doubt was recorded before; two claims are doubted after, and both counts are given
    assert b["closed"]["disputed_claims"] == [] and b["closed"]["identities_without_disputed"] == b["closed"]["identities"]
    for mode in ("closed", "split"):
        assert a[mode]["disputed_claims"] == sorted("same:" + F + x for x in R.DOUBTS)
        assert a[mode]["identities_without_disputed"] == a[mode]["identities"] + len(R.DOUBTS)
    # D-1234: seven lumped spellings come apart; five of the eight block spellings share a station with another
    assert a["closed"]["identities"] == b["closed"]["identities"] + 5
    assert [x["name"] for x in a["split"]["top"]] == [x["name"] for x in b["split"]["top"]]
    assert res["top_five_unchanged_by_name"] is True
    cur = J.load_view(out).current
    for alias in R.WITHDRAW:
        aid = "same:" + F + alias
        assert cur[aid]["status"] == "rejected" and cur[aid]["body"]["withdrawn_by"] == "D-1234"
        assert cur["alias:%s>%s" % (aid, F + alias)]["status"] == "rejected"
    for alias in R.DOUBTS:
        assert cur["same:" + F + alias]["status"] != "rejected"                  # doubted, still standing
    stations = [r for r in cur.values() if r["id"].startswith(R.ST)]
    assert len(stations) == 25 and all(r["t"] == "FACTORY/1" and r["body"]["station_of"] == R.THINK for r in stations)
    assert sum(1 for r in stations if r["body"]["source"]["contiguous"]) == 8    # the block map's own count
    d = DS.StreamDoor(out, "lab")
    assert d.canonical_of(F + "innermonologuenode_think_commitment_scan_block") == R.ST + "observers"
    assert d.canonical_of(F + "innermonologuenode_think_pursuits_block") == R.ST + "observers"
    assert d.stations_of(F + "think_replace_store") == [R.ST + "deliberation", R.ST + "store_thought"]
    assert d.stations_of(F + "innermonologuenode_think_seed_assembly") == [R.ST + "seed_place_senses",
                                                                           R.ST + "prompt_build"]
    # D-1227: every function station is under fac:fn:, the old id resolves to it, no link was repointed
    assert info["rekeyed"] == len([r for r in cur.values() if (r.get("body") or {}).get("rekeyed_from")]) > 80
    assert d.canonical_of(R.THINK_OLD) == R.THINK == "fac:fn:InnerMonologueNode._think"
    assert d.canonical_of(F + "literal_will_classify_dispatch_dispatch") == "fac:fn:dispatch.dispatch"
    assert cur["fac:fn:core.concerns.current_concerns"]["body"]["rekeyed_from"] == F + "core_concerns_current_concerns"
    assert cur[F + "concerns_current_concerns"]["body"].get("census") and "rekeyed_to" not in cur[
        F + "concerns_current_concerns"]["body"]                                 # the census factory keeps its id
    assert all(r.get("rev", 1) == 1 for r in cur.values() if r.get("t") in ("RUNS_AT/1", "PART/1", "CHANGES/1"))
    # D-1235: part-of links exist, and no hop moved to a file-level factory because of them
    po = [r for r in cur.values() if r.get("t") == "PART_OF/1"]
    assert len(po) == info["part_of_links"] and len([r for r in po if r["from"].startswith(R.ST)]) == 25
    whole = next(r["to"] for r in po if r["from"] == "fac:fn:wandering.perceive")
    assert cur[whole]["body"]["census"]["file"] == "core/wandering.py"
    parts = d.parts_of(whole)
    mine = next(x for x in parts["items"] if x["part"] == "fac:fn:wandering.perceive")
    assert mine["hops"] >= 10 and parts["hops_at_parts"] >= mine["hops"]
    ranked = {x["factory"]: x for x in d.factories_by_impact(200)["items"]}
    assert ranked.get(whole, {"hops": 0})["hops"] == parts["hops_at_the_factory_itself"]
    think = d.parts_of(R.THINK)
    assert think["parts"] == 25 and think["hops_at_the_factory_itself"] == ranked[R.THINK]["hops"] == 2
    assert think["hops_at_parts"] == 6                       # the six hops of the eight block spellings' stations
    d.close()
    # a second run, and the earlier writers run again, write nothing
    assert R.main(out, str(tmp_path))["written"]["new"] == 0
    assert NS.main(out)["written"]["new"] == 0 and SC.main(out)["written"]["new"] == 0
    assert J.load_view(out).current.keys() == cur.keys()
    assert SF._digest(A.SRC) == source                                           # the source folder was not written
