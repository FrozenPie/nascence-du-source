"""DuX1 named stations (scripts/dux1/named_stations.py; founder ruling D-1226: "Count at every branch, give the 26
their own records").

  1. an `alternatives` composite counts its hop toward EVERY branch when `split` is on, and toward the composite
     only when it is off
  2. a FACTORY record written under the id a PART link already names resolves that link by itself: no link is
     revised, earlier bytes stay, the claim's `parts_not_written` list is revised (a `rev` line)
  3. a named station that is an existing record under another spelling gets a MAY_BE_SAME claim and no record
  4. the table is refused before anything is written
  5. the real tables against the real stream records, in a temp copy: no station is named-only afterwards
  6. every `source` range is the symbol's `def` at the commit the streams were traced on
  7. the id collision that kept `concerns.current_concerns` unclaimed

Lab only: volumes go to pytest's temp folder; nothing under data/ is read or written; no model call.
"""
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
DUX1 = os.path.join(os.path.dirname(HERE), "scripts", "dux1")
for p in (DUX1, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

import alias_claims as A              # noqa: E402
import door_streams as DS             # noqa: E402
import journal as J                   # noqa: E402
import named_stations as NS           # noqa: E402
import native_streams as N            # noqa: E402
import projection as P                # noqa: E402
import stands_claims as SC            # noqa: E402
import test_dux1_stands_for as SF     # noqa: E402
import validate as V                  # noqa: E402

M, R, F = N.MAP, N.REVIEW, "fac:s:"
OUTER = (F + "outer", "x.outer", "x.py", "outer", 3, 9, "def outer calls x.one")


def _got(folder, **kw):
    ans = SF._impact(folder, **kw)
    return ans, {x["factory"]: x for x in ans["items"]}


def test_an_alternatives_composite_counts_its_hop_at_every_branch(tmp_path):
    folder = SF._fixture(str(tmp_path))
    P.build(folder)
    shut_before, _ = _got(folder)
    # `ab` is on hop 3 of S1 and hop 1 of S2; say it is ONE OF a, b, or a third branch that has no record
    SF._write(folder, [(F + "ab", SC.ALT, [(1, F + "a"), (2, F + "b"), (3, F + "third")], [], SC.SOMEWHAT, "by branch")])
    assert V.validate_dir(folder).ok
    shut, got_shut = _got(folder)
    assert shut == shut_before and got_shut[F + "ab"]["hops"] == 2               # split off: at the composite only
    ans, got = _got(folder, split=True)
    assert F + "ab" not in got                                                    # no longer an identity
    for branch, own_hops in (("a", 2), ("b", 1), ("third", 0)):                   # a: its own hop and its alias c
        x = got[F + branch]
        assert x["hops"] == own_hops + 2 and x["via"] == [F + "ab"], branch       # both composite hops, at each
        assert x["breaches_at"] == 1, branch                                      # the breach sited at `ab`, at each
    assert got[F + "a"]["streams"] == got[F + "b"]["streams"] == got[F + "third"]["streams"] == 2
    assert got[F + "third"]["written"] is False and ans["identities"] - ans["identities_written"] == 1
    d = DS.StreamDoor(folder, "lab")
    assert d.stations_of(F + "ab") == [F + "a", F + "b", F + "third"]
    assert d.members_of(F + "ab")["mode"] == SC.ALT
    d.close()


def test_a_record_under_the_named_id_resolves_the_part_link_by_itself(tmp_path):
    folder = SF._fixture(str(tmp_path))
    SF._write(folder, [SF.AB, SF.O])
    assert [u["to"] for u in V.validate_dir(folder).unresolved] == [F + "outer"]
    ans, got = _got(folder, split=True)
    assert got[F + "outer"]["written"] is False and ans["identities_written"] == 3
    old = {v: open(J.volume_path(folder, v), "rb").read() for v in (M, R)}
    cur = J.load_view(folder).current
    link = J.public(cur["part:stands:reading:%so>%souter" % (F, F)])
    vols = NS.records(cur, stations=[OUTER], same=[], stands=[])
    assert [r["t"] for r in vols[M]] == ["FACTORY/1"] and vols[M][0]["by"] == "agent"
    body = vols[M][0]["body"]
    assert body["source"]["file_line"] == "x.py:3-9" and body["located"] and body["named_in"] == [F + "o"]
    counts = NS.append(folder, vols, run_id="t-named")
    assert (counts["new"], counts["rev"], counts["tombstone"]) == (1, 0, 0)       # SF.O is not in SC.STANDS: no rev
    P.build(folder, allow_damaged=True)
    for v in (M, R):
        assert open(J.volume_path(folder, v), "rb").read().startswith(old[v])     # append only
    rep = V.validate_dir(folder)
    assert rep.ok and rep.unresolved == []
    assert J.public(J.load_view(folder).current[link["id"]]) == link              # the link was not touched
    ans, got = _got(folder, split=True)
    assert got[F + "outer"]["written"] is True and got[F + "outer"]["name"] == "x.outer"
    assert ans["identities"] == ans["identities_written"] == 4
    d = DS.StreamDoor(folder, "lab")
    assert [(x["id"], x["written"]) for x in d.members_of(F + "o")["items"]] == [(F + "outer", True), (F + "a", True)]
    d.close()
    again = NS.append(folder, NS.records(J.load_view(folder).current, stations=[OUTER], same=[], stands=[]), "t-2")
    assert (again["new"], again["rev"]) == (0, 0)


def test_a_claim_that_listed_the_part_as_not_written_is_revised_not_edited(tmp_path, monkeypatch):
    folder = SF._fixture(str(tmp_path))
    SF._write(folder, [SF.O])
    monkeypatch.setattr(SC, "STANDS", [SF.O])                                     # the table the claim came from
    cid = "stands:reading:" + F + "o"
    assert J.load_view(folder).current[cid]["body"]["parts_not_written"] == [F + "outer"]
    old = open(J.volume_path(folder, R), "rb").read()
    vols = NS.records(J.load_view(folder).current, stations=[OUTER], same=[], stands=[])
    assert [r["id"] for r in vols[R]] == [cid]
    counts = NS.append(folder, vols, run_id="t-named")
    assert (counts["new"], counts["rev"]) == (1, 1)
    assert open(J.volume_path(folder, R), "rb").read().startswith(old)            # the first line is still there
    claim = J.load_view(folder).current[cid]
    assert claim["rev"] == 2 and claim["body"]["parts_not_written"] == [] and claim["via"] == SC.VIA
    assert V.validate_dir(folder).ok


def test_a_named_station_that_is_an_existing_record_gets_a_claim_and_no_record(tmp_path):
    folder = SF._fixture(str(tmp_path))
    SF._write(folder, [SF.O])
    same = [(F + "outer", F + "b", SC.SOMEWHAT, "x.outer is x.two under another spelling")]
    vols = NS.records(J.load_view(folder).current, stations=[], same=same, stands=[])
    assert vols[M] == [] and [r["t"] for r in vols[R]] == ["MAY_BE_SAME/1", "ALIAS/1", "CANONICAL/1"]
    assert all(r["by"] == "agent" and r["via"] == NS.VIA for r in vols[R])
    NS.append(folder, vols, run_id="t-same")
    P.build(folder, allow_damaged=True)
    rep = V.validate_dir(folder)
    assert rep.ok, rep.summary()
    assert F + "outer" not in J.load_view(folder).current                         # no duplicate record
    assert sorted({u["to"] for u in rep.unresolved}) == [F + "outer"]             # a name with no record, listed
    ans, got = _got(folder, split=True)
    assert F + "outer" not in got and F + "o" in got[F + "b"]["via"]              # counted at the existing record
    assert ans["identities"] == ans["identities_written"]
    d = DS.StreamDoor(folder, "lab")
    assert d.stations_of(F + "o") == [F + "b", F + "a"]
    assert d.members_of(F + "o")["items"][0]["resolves_to"] == F + "b"
    d.close()


@pytest.mark.parametrize("kw,word", [
    (dict(stations=[OUTER, OUTER]), "written twice"),
    (dict(stations=[(F + "a",) + OUTER[1:]]), "another writer"),
    (dict(stations=[(F + "nobody",) + OUTER[1:]]), "no STANDS_FOR claim names it"),
    (dict(stations=[OUTER[:4] + (None, None, "x")]), "line range"),
    (dict(stations=[(F + "outer", "x.outer", None, None, None, None, "")]), "needs a note"),
    (dict(same=[(F + "a", F + "b", SC.FAIRLY, "x")]), "has a record"),
    (dict(same=[(F + "outer", F + "nope", SC.FAIRLY, "x")]), "not a FACTORY record"),
    (dict(same=[(F + "outer", F + "b", "certain", "x")]), "confidence word"),
    (dict(stations=[OUTER], same=[(F + "outer", F + "b", SC.FAIRLY, "x")]), "has a record"),
])
def test_a_bad_table_is_refused_before_anything_is_written(tmp_path, kw, word):
    folder = SF._fixture(str(tmp_path))
    SF._write(folder, [SF.O])
    before = SF._digest(folder)
    args = dict(stations=[], same=[], stands=[])
    args.update(kw)
    with pytest.raises(ValueError) as e:
        NS.records(J.load_view(folder).current, **args)
    assert word in str(e.value)
    assert SF._digest(folder) == before


def test_a_station_not_located_in_code_is_written_with_a_note(tmp_path):
    folder = SF._fixture(str(tmp_path))
    SF._write(folder, [SF.O])
    lost = (F + "outer", "x.outer", None, None, None, None, "named in a stream; no def or call of it was found")
    vols = NS.records(J.load_view(folder).current, stations=[lost], same=[], stands=[])
    body = vols[M][0]["body"]
    assert body["located"] is False and body["source"] is None and "no def" in body["note"]
    NS.append(folder, vols, run_id="t-lost")
    assert V.validate_dir(folder).ok


def test_the_real_tables_against_the_real_stream_records(tmp_path):
    if J.last_run(A.SRC) is None:
        pytest.skip("docs/lab/dux1_streams_data is not built")
    source = SF._digest(A.SRC)
    out = str(tmp_path / "volumes")
    A.main(A.SRC, out)
    SC.main(out)
    old = {v: open(J.volume_path(out, v), "rb").read() for v in (M, R)}
    info = NS.main(out)
    assert info["validator_ok"], info["errors"]
    for v in (M, R):
        assert open(J.volume_path(out, v), "rb").read().startswith(old[v])
    b, a = info["before"], info["after"]
    assert b["stations_named_only"] == NS.THE_26 and a["stations_named_only"] == info["not_located"] == 0
    assert info["of_the_26"] + info["of_the_26_really_existing_records"] == NS.THE_26
    assert info["written"]["new"] > len(NS.STATIONS) and info["written"]["tombstone"] == 0
    assert info["written"]["rev"] == info["claims_revised"] > 0
    # 26 named-only: one is an existing record, 25 get a record; the two composites open into two more new records
    assert a["station_identities_with_a_record"] == a["identities_split"] == b["identities_split"] - 1
    assert a["composites_opened"] == b["composites_opened"] + len(NS.STANDS) == len(SC.STANDS) + len(SC.LEFT)
    assert a["changes_no_factory"] == b["changes_no_factory"]
    assert a["claims_by_mode"][SC.ALT] == b["claims_by_mode"][SC.ALT] + 1
    assert [x["factory"] for x in a["top"]] == [x["factory"] for x in b["top"]]
    assert {s[0] for s in NS.STANDS} == set(SC.LEFT)
    cur = J.load_view(out).current
    links = [r for r in cur.values() if r.get("t") == "PART/1"]
    assert all(r["to"] in cur or r["to"] == NS.SAME[0][0] for r in links)         # every part has a record, or a claim
    assert all(r.get("rev", 1) == 1 for r in links)                               # no link was repointed
    for sid, name, path, symbol, first, last, _note in NS.STATIONS:
        r = cur[sid]
        assert r["t"] == "FACTORY/1" and r["by"] == "agent" and r["via"] == NS.VIA and r["status"] == "candidate"
        assert r["body"]["source"]["file_line"] == "%s:%d-%d" % (path, first, last) and r["body"]["named_in"]
    assert all(not r["body"]["parts_not_written"] or r["body"]["parts_not_written"] == [NS.SAME[0][0]]
               for r in cur.values() if r.get("t") == "STANDS_FOR/1")
    d = DS.StreamDoor(out, "lab")
    # an alternatives composite of the real map: its one hop is counted at each of its three branches
    arms = d.stations_of(F + "pursuit_and_commitment_arms")
    assert len(arms) == 3 and d.members_of(F + "pursuit_and_commitment_arms")["mode"] == SC.ALT
    got = {x["factory"]: x for x in d.factories_by_impact(200, split=True)["items"]}
    assert all(got[x]["hops"] >= 1 and F + "pursuit_and_commitment_arms" in got[x]["via"] and got[x]["written"]
               for x in arms)
    seq = d.members_of(F + "retrieval_library_founder_route")
    assert [x["written"] for x in seq["items"]] == [True] * 4 and seq["mode"] == SC.SEQ
    assert F + "retrieve_founder_memories" in seq["stations"]                     # founder route, through its claim
    both = d.members_of(F + "concerns_current_concerns_peers_du_world_context")
    assert [x["id"] for x in both["items"]] == [F + "core_concerns_current_concerns", F + "du_world_context"]
    assert d.stations_of(NS.SAME[0][0]) == [NS.SAME[0][1]]
    assert cur[F + "concerns_current_concerns"]["body"]["census"]["file"] == "core/concerns.py"     # left as it was
    d.close()
    again = NS.main(out)
    assert again["written"]["new"] == 0 and again["after"] == a and again["before"] == b
    assert SF._digest(A.SRC) == source                                            # the source folder is only read


def test_every_source_range_is_the_def_at_the_traced_commit():
    try:
        bad = NS.verify_sources()
    except (RuntimeError, OSError) as e:
        pytest.skip("commit %s is not readable here: %s" % (NS.CHECKED_AT, e))
    assert bad == []
    assert len(NS.STATIONS) == NS.THE_26 - len(NS.SAME) + 2 and all(s[2] for s in NS.STATIONS)


def test_the_collision_that_kept_current_concerns_unclaimed():
    # a function name and a prose factory name fall on one id, because the slug drops every mark
    assert N.slug("concerns.current_concerns") == N.slug("concerns (current concerns)") == "concerns_current_concerns"
    assert N.factory_ids("concerns.current_concerns") == N.factory_ids("concerns (current concerns)")
    assert N.slug("core.concerns.current_concerns") == "core_concerns_current_concerns"
