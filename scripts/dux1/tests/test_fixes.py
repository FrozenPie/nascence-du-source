"""Converter fixes 1 to 3 (D-1126, D-1127, D-1128): memory_links, part_of backfill, dream_log bodies. Synthetic rows
only; the full-scale numbers are in j5199_full.py. Registers the new types for this test and removes them after."""
import os
import copy

from common import C, J, tmpdir
import convert_fixes as F
import validate as V


def _frag(fid, content, ts, origin="inner_thought", temp="warm"):
    return {"fragment_id": fid, "content": content, "timestamp": ts, "origin": origin, "temp": temp, "embedding": b"\x01\x02"}


def run(t):
    F.register()
    try:
        _run(t)
    finally:
        F.unregister()


def _run(t):
    frags = [
        _frag("f1", "[Dream dream_100, scene 1/2] first", 1.0, "dream"),      # has the source edge
        _frag("f2", "[Dream dream_100, scene 2/2] second", 2.0, "dream"),     # prefix, no edge: backfilled
        _frag("f3", "[Dream dream_999, scene 1/1] orphan", 3.0, "dream"),     # prefix, dream has no block: reported
        _frag("f4", "[Dream dream_100, scene 1/2] conflict", 4.0, "dream"),   # source edge names another dream
        _frag("f5", "The sea air is thick", 5.0, "dream"),                    # no prefix: exact text of a legacy row
        _frag("f6", "A scene nobody logged", 6.0, "dream"),                   # no prefix, no match
        _frag("g1", "gist text", 7.0, "gist"), _frag("g2", "source one", 8.0), _frag("g3", "source two", 9.0),
        _frag("h1", "hidden thing", 10.0, "inner_thought", "hidden"),
    ]
    have_part_of = {"f1": "dream_100", "f4": "dream_555"}
    edges = [{"edge_id": 1, "src_kind": "fragment", "src_id": "f1", "dst_kind": "dream", "dst_id": "dream_100", "edge_type": "part_of",
              "weight": 1.0, "provenance": "x", "created": 1.5},
             {"edge_id": 2, "src_kind": "dream", "src_id": "dream_100", "dst_kind": "fragment", "dst_id": "g2", "edge_type": "dreamt_from",
              "weight": 1.0, "provenance": "y", "created": 1.6}]
    links = [{"parent_id": "g1", "child_id": "g2", "link_type": "distilled_from", "weight": 0.9, "created": 20.0},
             {"parent_id": "g1", "child_id": "g3", "link_type": "distilled_from", "weight": 0.8, "created": 21.0},
             {"parent_id": "g2", "child_id": "g3", "link_type": "relates_to", "weight": 0.6, "created": 22.0},
             {"parent_id": "g2", "child_id": "g3", "link_type": "duplicate_of", "weight": 1.0, "created": 23.0},
             {"parent_id": "g1", "child_id": "h1", "link_type": "relates_to", "weight": 0.7, "created": 24.0},
             {"parent_id": "g1", "child_id": "gone", "link_type": "distilled_from", "weight": 0.75, "created": 25.0}]
    dl = [(1, {"ts": 1780000000.5, "dream_id": "dream_100", "scenes": 2, "narrative": "n1", "symbols": ["a", "b"]}),
          (2, {"ts": 1780000100.25, "narrative": "The sea  air is thick", "final_narrative": "end", "symbols": []}),
          (3, {"ts": 1780000100.25, "narrative": "another row with the same ts"}),
          (5, {"ts": 1780000200.0, "dream_id": "dream_200", "narrative": "n"})]
    drecs, dinfo = F.dream_records(dl)
    t.ok("fixes.dream_blocks_whole_and_ids_minted",
         len(drecs) == 4 and dinfo["ids"]["dream:dream_100"] == 1 and dinfo["minted"] == ["dream:legacy_1780000100.25", "dream:legacy_1780000100.25_L3"]
         and len(dinfo["issues"]) == 1, "4 rows to 4 blocks; 2 minted ids, the ts collision got its line: %s" % dinfo["minted"])
    block_ids = set(dinfo["ids"])
    mrecs, miss = C.memory_records(frags, edges, skip_stub_ids=block_ids)
    t.ok("fixes.no_dream_stub_where_a_block_exists", not any(r["id"] == "dream:dream_100" for r in mrecs),
         "the id-only EXTERNAL stub for dream_100 is not written; the DREAM block carries the id")
    lrecs, liss = F.link_records(links, {f["fragment_id"] for f in frags}, {"h1"})
    ids_by_line = {n: b for b, n in dinfo["ids"].items()}
    prec, pinfo = F.part_of_rule_records([(f["fragment_id"], f["content"]) for f in frags if f["origin"] == "dream"], have_part_of,
                                         block_ids, ids_by_line, F.legacy_text_index(dl), {"dream_log_sha": "test"})
    t.ok("fixes.part_of_rule_counts", pinfo["prefix"] == 1 and pinfo["text"] == 1 and pinfo["already_edged"] == 1
         and len(pinfo["conflict"]) == 1 and len(pinfo["no_block"]) == 1 and pinfo["no_text_match"] == 1,
         "1 by prefix (f2), 1 by exact text (f5 to the minted row; whitespace normalised), 1 already edged, 1 conflict left alone, 1 dream without a block, 1 no match: %s" % {k: v for k, v in pinfo.items() if k != "conflict"})
    f5 = [r for r in prec if r["from"] == "frag:f5"][0]
    t.ok("fixes.minted_scene_points_at_minted_dream", f5["to"] == "dream:legacy_1780000100.25" and f5["body"]["origin"] == "rule:text"
         and f5["visibility"] == "lab" and f5["status"] == "candidate", "f5 -> %s, %s, lab candidate" % (f5["to"], f5["body"]["origin"]))
    kinds = {r["t"]: 0 for r in lrecs}
    for r in lrecs:
        kinds[r["t"]] += 1
    vis = {r["id"]: r["visibility"] for r in lrecs if r["k"] == "rel"}
    t.ok("fixes.links_keep_type_direction_and_visibility",
         kinds.get("DISTILLED_FROM/1") == 3 and kinds.get("RELATES_TO/1") == 2 and kinds.get("DUPLICATE_OF/1") == 1
         and vis["link:g1:g2:distilled_from"] == "du" and vis["link:g2:g3:duplicate_of"] == "lab"
         and vis["link:g1:h1:relates_to"] == "lab" and vis["link:g1:gone:distilled_from"] == "lab"
         and sum(1 for r in lrecs if r["t"] == "EXTERNAL/1") == 1 and "dangling" not in str(liss),
         "gist link du, dedup mark lab, a link to a hidden fragment lab, a missing endpoint stubbed (1 stub)")

    folder = tmpdir()
    desired = {"memory": mrecs + lrecs, "links": prec, "dynamics": drecs}
    counts = J.run_conversion(folder, "fixes-1", desired, {"fixture": {"store": "FIXTURE"}}, ["memory", "links", "dynamics"], owner_prefix="to_dux1/")
    rep = V.validate_dir(folder)
    t.ok("fixes.validator_clean", rep.ok, "validate_dir on the converted folder: %d error(s) %s" % (len(rep.errors), [(e["rule"], e["id"]) for e in rep.errors][:3]))
    view = J.load_view(folder)
    back = F.links_to_json(view)
    bad = sum(1 for r in links if back.get((r["parent_id"], r["child_id"], r["link_type"])) != r) + abs(len(back) - len(links))
    t.ok("fixes.links_round_trip", bad == 0, "%d links in, %d back, %d mismatch" % (len(links), len(back), bad))
    back = F.dream_log_to_json(view)
    bad = sum(1 for n, row in dl if back.get(n) != row) + abs(len(back) - len(dl))
    t.ok("fixes.dream_log_round_trip", bad == 0, "%d rows in, %d back, %d mismatch (every field, nested lists included)" % (len(dl), len(back), bad))
    mem = C.memory_to_json(view)
    t.ok("fixes.existing_memory_round_trip_unchanged", all(mem["memory_fragments"].get(f["fragment_id"]) == f for f in frags)
         and len(mem["memory_edges"]) == len(edges), "fragments and edges still convert back exactly")
    # the source's own part_of row stays a source row; the backfilled ones are separate, candidate, lab, with their rule
    own = [r for r in view.current.values() if r.get("id") == "edge:1"][0]
    rules = [r for r in view.current.values() if str(r.get("id", "")).startswith("rule:part_of:")]
    t.ok("fixes.backfill_never_merged_into_source_edges", own["origin"] == "imported" and len(rules) == 2
         and all(r["origin"] == "inferred" and r.get("rule", {}).get("version") == 1 for r in rules),
         "edge:1 untouched (imported); 2 rule records (inferred, versioned rule)")
    # the validator catches a minted id that lands on a real id
    bad_recs = copy.deepcopy(drecs) + [dict(drecs[0], src={"store": F.DREAM_LOG_STORE, "table": "dream_log", "pk": 99})]
    f2 = tmpdir()
    try:
        J.run_conversion(f2, "fixes-dup", {"dynamics": bad_recs}, {"fixture": {"store": "FIXTURE"}}, ["dynamics"], owner_prefix="to_dux1/")
        dup = V.validate_dir(f2).has("V05")
    except Exception:
        dup = True
    t.ok("fixes.id_collision_is_caught", dup, "a second block on the same id is flagged (V05) or refused")
