"""D-1145 carriers (J-5209): fragment_context + at_moment, column-derived rels, edge flags, co_recall_ledger. Synthetic rows only;
the full-scale numbers are in j5209_full.py. Registers the new types for this test and removes them after."""
from common import C, J, tmpdir
import convert_fixes as F
import carriers as K
import validate as V


def _frag(fid, content, ts, origin="inner_thought", temp="warm", **kw):
    d = {"fragment_id": fid, "content": content, "timestamp": ts, "origin": origin, "temp": temp, "embedding": b"\x01\x02",
         "derived_from": None, "chapter_id": None, "chapter_level": None, "encounter_id": None}
    d.update(kw)
    return d


def run(t):
    F.register()
    K.register()
    try:
        _run(t)
    finally:
        K.unregister()
        F.unregister()


def _run(t):
    frags = [_frag("a", "alpha", 1.0, chapter_id="c1", chapter_level=0, encounter_id="e1", derived_from='["b", "sh1", "zzz", {"action_type": "x"}]'),
             _frag("b", "beta", 2.0, chapter_id="c1", chapter_level=0, encounter_id="e1"),
             _frag("c1", "chapter", 3.0, origin="chapter"), _frag("h", "hidden", 4.0, temp="hidden"),
             _frag("d", "delta", 5.0, chapter_id="gone")]
    have = {f["fragment_id"] for f in frags}
    hidden = {"h"}
    edges = [{"edge_id": 1, "src_kind": "fragment", "src_id": "a", "dst_kind": "fragment", "dst_id": "b", "edge_type": "transformed_into",
              "weight": 1.0, "provenance": "p", "created": 2.5},
             {"edge_id": 2, "src_kind": "fragment", "src_id": "b", "dst_kind": "fragment", "dst_id": "c1", "edge_type": "transformed_into",
              "weight": 1.0, "provenance": "p", "created": 2.6}]
    flags = [{"edge_id": 2, "flag": "unverified_foreign", "reason": "D-0817", "flagged_at": 9.5, "job": "J-4219"},
             {"edge_id": 77, "flag": "unverified_untagged", "reason": "r", "flagged_at": 9.6, "job": "J-4219"}]
    cols = ["fragment_id", "tuple_ts", "place", "sounds", "moment_ts", "own_moment_ts"]
    ctx = [dict(zip(cols, ["a", 1.0, "study", '["tick"]', 100.5, 100.5])), dict(zip(cols, ["b", 2.0, "garden", None, 200.5, None])),
           dict(zip(cols, ["c1", 3.0, None, None, None, None])), dict(zip(cols, ["h", 4.0, "wood", None, 100.5, None])),
           dict(zip(cols, ["orphan", 9.0, "shore", None, 300.5, 301.5]))]
    led = [(1, {"ts": 10.0, "n_ids": 2, "ids": ["a", "b"], "restate_sim": 0.3, "developed": 0, "step": 1, "source": "monologue"}),
           (2, {"ts": 11.0, "n_ids": 2, "ids": ["b", "ghost"], "restate_sim": 0.4, "developed": 1, "step": 2, "source": "monologue_shadow"}),
           (4, {"ts": 12.0, "n_ids": 0, "ids": [], "restate_sim": 0.1, "developed": 0, "step": 1})]
    mrecs, _ = C.memory_records(frags, edges)
    finfo = K.attach_edge_flags(mrecs, flags)
    t.ok("carriers.edge_flags_attached_not_in_body", finfo["attached"] == 1 and finfo["edge_not_converted"] == 1
         and sum(1 for r in mrecs if "flag" in r) == 1 and all("flag" not in (r.get("body") or {}) for r in mrecs),
         "1 flag on its edge rel, 1 for an edge that was not converted is counted, the edge body is still the source row")
    book = K.StubBook({r["id"] for r in mrecs})
    cb, cr, cinfo = K.context_records(ctx, have, hidden, book)
    t.ok("carriers.context_one_block_per_row_exact_moment_rels_only",
         len(cb) == 5 and len(cr) == 3 and cinfo["no_key"] == 1 and cinfo["no_fragment"] == 1 and cinfo["both"] == 2 and cinfo["both_equal"] == 1
         and {r["id"] for r in cr} == {"atm:a:100.5", "atm:b:200.5", "atm:h:100.5"}
         and next(r for r in cr if r["id"] == "atm:a:100.5")["body"]["keys"] == ["moment_ts", "own_moment_ts"],
         "5 CONTEXT blocks; a NULL key makes no rel (c1); an orphan row has a block and no rel; equal keys make one rel: %s" % sorted(r["id"] for r in cr))
    vis = {r["id"]: r["visibility"] for r in cb}
    t.ok("carriers.context_visibility", vis["ctx:a"] == "du" and vis["ctx:h"] == "lab" and vis["ctx:orphan"] == "lab", "hidden fragment and orphan row are lab")
    drecs_, dinfo = K.derived_records(frags, have, {"sh1"}, set(), book)
    t.ok("carriers.derived_rels_exact",
         dinfo["derived_from_refs"] == 3 and dinfo["derived_from_to_fragment"] == 1 and dinfo["derived_from_to_shadow_event"] == 1
         and dinfo["derived_from_unresolved"] == 1 and dinfo["derived_from_dict_entries"] == 1 and dinfo["chapter_rels"] == 3
         and dinfo["chapter_to_missing"] == 1 and dinfo["encounter_rels"] == 2 and dinfo["encounter_groups"] == 1,
         "3 id refs (fragment, shadow event, unresolved), the dict entry makes no rel, 3 chapter rels (one to a missing chapter, stubbed), 2 encounter rels in 1 group: %s" % dinfo)
    sb, sr, sinfo = K.serving_records(led, have, book)
    t.ok("carriers.serving_events_and_served_in_rels",
         len(sb) == 3 and len(sr) == 4 and sinfo["shadow_rows"] == 1 and sinfo["ids_not_fragments"] == 1 and sinfo["rows_no_ids"] == 1
         and sb[1]["shadow"] is True and sb[0]["shadow"] is False and sb[0]["visibility"] == "lab",
         "3 SERVING blocks (the line numbers skip a blank line), 4 SERVED_IN rels, 1 shadow row marked, 1 id with no fragment stubbed")
    dled = [(1, {"ts": 1.0, "ids": ["a", "b"], "source": "dream"}), (2, {"ts": 2.0, "ids": ["a"], "source": "dream"}),
            (3, {"ts": 3.0, "ids": ["a", "b"], "source": "monologue"})]
    db_, dr_, dinf = K.serving_records(dled, have, K.StubBook(), dream_sets={frozenset(["a", "b"])})
    t.ok("carriers.serving_copies_dreamt_from",
         db_[0].get("copies") == "DREAMT_FROM" and "copies" not in db_[1] and "copies" not in db_[2] and db_[0]["body"] == dled[0][1]
         and dinf["dream_rows"] == 2 and dinf["copies_dreamt_from"] == 1,
         "only the dream row whose ids set equals a dream's DREAMT_FROM set is marked; subset and non-dream rows are not")
    acts = [{"id": 1, "ts": 10.5, "action_type": "observe", "target": "the cat", "fragment_id": "a"},
            {"id": 2, "ts": 11.5, "action_type": "observe", "target": "the black cat", "fragment_id": "a"},
            {"id": 4, "ts": 12.5, "action_type": "move", "target": "shore", "fragment_id": "nofrag"}]
    ab, ar, ainf = K.activity_records(acts, have, book)
    t.ok("carriers.activity_per_event",
         len(ab) == 3 and len(ar) == 3 and ainf["counter_fragments"] == 2 and ainf["counter_not_converted"] == 1
         and ab[0]["body"] == {"ts": 10.5, "action_type": "observe", "target": "the cat"} and ab[1]["id"] == "act:2" and ar[0]["to"] == "frag:a",
         "3 events make 3 blocks (not one counter), 3 rels, 2 distinct counter fragments, 1 stubbed")
    stubs = book.records()
    folder = tmpdir()
    vols = ["memory", "context", "derived", "serving", "activity", "stubs"]
    J.run_conversion(folder, "carriers-1", {"memory": mrecs, "context": cb + cr, "derived": drecs_, "serving": sb + sr, "activity": ab + ar, "stubs": stubs},
                     {"fixture": {"store": "FIXTURE"}}, vols, owner_prefix="to_dux1/")
    rep = V.validate_dir(folder)
    t.ok("carriers.validator_clean", rep.ok, "validate_dir: %d error(s) %s" % (len(rep.errors), [(e["rule"], e["id"]) for e in rep.errors][:3]))
    view = J.load_view(folder)
    cj = K.context_to_json(view)
    t.ok("carriers.context_round_trip", cj == {r["fragment_id"]: r for r in ctx}, "5 rows back, every column")
    am = K.at_moment_to_json(view)
    t.ok("carriers.at_moment_round_trip", am == {"a": {"moment_ts": 100.5, "own_moment_ts": 100.5}, "b": {"moment_ts": 200.5}, "h": {"moment_ts": 100.5}}, str(am))
    dj = K.derived_to_json(view)
    t.ok("carriers.derived_round_trip", dj["a"] == {"derived_from": ["b", "sh1", "zzz"], "chapter_id": "c1", "encounter_id": "e1"}
         and dj["d"] == {"chapter_id": "gone"} and "c1" not in dj, str(dj["a"]))
    t.ok("carriers.flags_round_trip", K.flags_to_json(view) == {2: flags[0]}, "edge 2 back with its flag, reason, time and job")
    sj = K.serving_to_json(view)
    t.ok("carriers.ledger_round_trip", all(sj[n][0] == row and sj[n][2] == row["ids"] for n, row in led) and sj[2][1] is True and sj[1][1] is False
         and set(sj) == {1, 2, 4}, "3 rows whole, ids in order, shadow marked")
    t.ok("carriers.activity_round_trip", K.activity_to_json(view) == {r["id"]: r for r in acts}, "3 events back whole, each with its own fragment id")
    mem = C.memory_to_json(view)
    t.ok("carriers.memory_round_trip_unchanged", all(mem["memory_fragments"].get(f["fragment_id"]) == f for f in frags)
         and all(mem["memory_edges"].get(e["edge_id"]) == e for e in edges), "fragments and edges still convert back exactly with a flag on an edge")
