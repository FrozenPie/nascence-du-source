"""Full-scale check of converter fixes 1 to 3 (D-1126..D-1128), lab only, read-only on COPIES.
Usage: python j5199_full.py DB_COPY_FILE OUT_FOLDER RESULT_JSON
DB_COPY_FILE: a copy of nascence.db (+ -wal, -shm beside it). dream_log.jsonl is read from data/ (read-only; Du down).
Builds every memory_fragments row, every memory_edges row (as convert.py does), every memory_links row, every dream_log row
and the part_of rule records into OUT_FOLDER, validates the folder, converts all back and compares with the source."""
import json, os, sqlite3, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import convert as C
import convert_fixes as F
import journal as J
import validate as V

DB, OUT, RES = sys.argv[1], sys.argv[2], sys.argv[3]
R = {}
T0 = time.perf_counter()
def lap(k):
    R[k + "_s"] = round(time.perf_counter() - T0, 1)

F.register()
conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
frags = [dict(r) for r in conn.execute("SELECT * FROM memory_fragments ORDER BY timestamp, fragment_id")]
have = {f["fragment_id"] for f in frags}
alle = [dict(r) for r in conn.execute("SELECT * FROM memory_edges ORDER BY edge_id")]
edges = [e for e in alle if not ((e["src_kind"] == "fragment" and e["src_id"] not in have) or (e["dst_kind"] == "fragment" and e["dst_id"] not in have))]
links = F.select_links(conn)
conn.close()
R.update(fragments=len(frags), edges_total=len(alle), edges_converted=len(edges), edges_dropped_missing_fragment=len(alle) - len(edges), links=len(links))
lap("read")

dl_rows, dl_bad = F.read_dream_log()
drecs, dinfo = F.dream_records(dl_rows)
R.update(dream_log_rows=len(dl_rows), dream_log_unparsable=dl_bad, dream_blocks=len(drecs), dream_ids_minted=len(dinfo["minted"]),
         dream_issues=dinfo["issues"][:5], dream_issues_n=len(dinfo["issues"]))
block_ids = set(dinfo["ids"])
ids_by_line = {n: b for b, n in dinfo["ids"].items()}

mrecs, miss = C.memory_records(frags, edges, skip_stub_ids=block_ids)
hidden = {f["fragment_id"] for f in frags if f.get("temp") == "hidden"}
lrecs, liss = F.link_records(links, have, hidden)
have_part_of = {e["src_id"]: e["dst_id"] for e in alle if e["edge_type"] == "part_of" and e["src_kind"] == "fragment"}
scenes = [(f["fragment_id"], f["content"]) for f in frags if f["origin"] == "dream"]
dfp = F.dream_log_fingerprint()
prec, pinfo = F.part_of_rule_records(scenes, have_part_of, block_ids, ids_by_line, F.legacy_text_index(dl_rows), {"dream_log_sha256": dfp["sha256"]})
R["part_of_rule"] = {k: (v if not isinstance(v, list) else len(v)) for k, v in pinfo.items()}
R["part_of_rule_conflict_examples"] = pinfo["conflict"][:3]
R["link_issues"] = liss
R["memory_issues"] = len(miss)
R["records"] = {"memory": len(mrecs), "links": len(lrecs), "rules": len(prec), "dreams": len(drecs)}
lap("build")

os.makedirs(OUT, exist_ok=True)
msrc = C.rows_fingerprint(frags, edges)
sources = {"memory_db": msrc, "memory_links": {"store": C.DB_STORE + "#memory_links", "rows": len(links)}, "dream_log": dfp}
counts = J.run_conversion(OUT, "fixes-full-1", {"memory": mrecs + lrecs, "links": prec, "dynamics": drecs}, sources,
                          ["memory", "links", "dynamics"], owner_prefix="to_dux1/")
R["run_counts"] = counts
R["volume_bytes"] = {n: os.path.getsize(J.volume_path(OUT, n)) for n in ("memory", "links", "dynamics")}
lap("write")
del mrecs, lrecs

rep = V.validate_dir(OUT)
R["validator"] = {"ok": rep.ok, "errors": len(rep.errors), "first": [(e["rule"], e["id"], e["msg"] if "msg" in e else None) for e in rep.errors[:5]]}
lap("validate")

view = J.load_view(OUT)
mem = C.memory_to_json(view)
bad_f = sum(1 for r in frags if mem["memory_fragments"].get(r["fragment_id"]) != r)
bad_e = sum(1 for r in edges if mem["memory_edges"].get(r["edge_id"]) != r)
lb = F.links_to_json(view)
bad_l = sum(1 for r in links if lb.get((r["parent_id"], r["child_id"], r["link_type"])) != r) + abs(len(lb) - len(links))
db_ = F.dream_log_to_json(view)
bad_d = sum(1 for n, row in dl_rows if db_.get(n) != row) + abs(len(db_) - len(dl_rows))
R["round_trip_mismatch"] = {"fragments": bad_f, "edges": bad_e, "links": bad_l, "dream_log": bad_d}
R["round_trip_counts"] = {"fragments": len(mem["memory_fragments"]), "edges": len(mem["memory_edges"]), "links": len(lb), "dream_log": len(db_)}
lap("round_trip")

# completeness re-measure from the converted view
has_rel, fam = set(), {}
for rec in view.current.values():
    if view.kind.get(rec["id"]) != "rel":
        continue
    for end in (rec["from"], rec["to"]):
        if end.startswith("frag:"):
            has_rel.add(end[5:])
src_has = set()
for e in edges:
    for k, i in (("src_kind", "src_id"), ("dst_kind", "dst_id")):
        if e[k] == "fragment":
            src_has.add(e[i])
R["fragments_with_a_relation"] = {"before_fix_edges_only": len(src_has), "after_fix": len(has_rel & have), "of": len(have),
                                  "after_share": round(100.0 * len(has_rel & have) / len(have), 2)}
dream_scene_ids = {f["fragment_id"] for f in frags if f["origin"] == "dream"}
po = {rec["from"][5:] for rec in view.current.values() if view.kind.get(rec["id"]) == "rel" and rec["t"] == "PART_OF/1" and rec["from"].startswith("frag:")}
R["dream_scenes_with_part_of"] = {"after_fix": len(po & dream_scene_ids), "of": len(dream_scene_ids)}
dreams_stub = sum(1 for rec in view.current.values() if rec.get("t") == "EXTERNAL/1" and rec["id"].startswith("dream:"))
R["dream_id_only_stubs_left"] = dreams_stub
lap("done")
json.dump(R, open(RES, "w"), indent=1, default=str)
print(json.dumps(R, indent=1, default=str))
F.unregister()
