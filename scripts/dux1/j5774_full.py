"""J-5774: j5209_full.py plus the tuple log and phase0b_batch2.join_records over every fragment_context row. Lab only (D-0981).
Usage: python j5774_full.py DB_COPY_FILE OUT_FOLDER RESULT_JSON TUPLES_COPY_FILE
dream_log and co_recall_ledger are read from data/ (read-only, Du stopped)."""
import json, os, sqlite3, sys, time
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import convert as C
import convert_fixes as F
import carriers as K
import journal as J
import validate as V
import tuples as T
import schema as S
import phase0b_batch2 as B2

DB, OUT, RES = sys.argv[1], sys.argv[2], sys.argv[3]
R = {}
T0 = time.perf_counter()
def lap(k):
    R[k + "_s"] = round(time.perf_counter() - T0, 1)

F.register(); K.register(); B2.register()
TUP = sys.argv[4]
conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
frags = [dict(r) for r in conn.execute("SELECT * FROM memory_fragments ORDER BY timestamp, fragment_id")]
have = {f["fragment_id"] for f in frags}
alle = [dict(r) for r in conn.execute("SELECT * FROM memory_edges ORDER BY edge_id")]
edges = [e for e in alle if not ((e["src_kind"] == "fragment" and e["src_id"] not in have) or (e["dst_kind"] == "fragment" and e["dst_id"] not in have))]
links = F.select_links(conn)
conn.row_factory = None
ctx_rows = K.select_context(conn)
act_rows = K.select_activity(conn)
flags = K.select_flags(conn)
shadow_ids = {r[0] for r in conn.execute("SELECT event_id FROM shadow_events")}
light_ids = {r[0] for r in conn.execute("SELECT event_id FROM light_events")}
dream_sets = K.select_dream_sets(conn)
stamps = B2.stamp_rows(conn, frags)
conn.close()
R.update(fragments=len(frags), edges_total=len(alle), edges_converted=len(edges), links=len(links),
         fragment_context_rows=len(ctx_rows), edge_flag_rows=len(flags))
lap("read")

dl_rows, dl_bad = F.read_dream_log()
drecs, dinfo = F.dream_records(dl_rows)
block_ids = set(dinfo["ids"]); ids_by_line = {n: b for b, n in dinfo["ids"].items()}
led_rows, led_blank, led_bad = K.read_ledger()
R.update(dream_log_rows=len(dl_rows), ledger_rows=len(led_rows), ledger_blank_lines=led_blank, ledger_unparsable=len(led_bad))

mrecs, miss = C.memory_records(frags, edges, skip_stub_ids=block_ids)
hidden = {f["fragment_id"] for f in frags if f.get("temp") == "hidden"}
lrecs, liss = F.link_records(links, have, hidden)
have_part_of = {e["src_id"]: e["dst_id"] for e in alle if e["edge_type"] == "part_of" and e["src_kind"] == "fragment"}
scenes = [(f["fragment_id"], f["content"]) for f in frags if f["origin"] == "dream"]
dfp = F.dream_log_fingerprint()
prec, pinfo = F.part_of_rule_records(scenes, have_part_of, block_ids, ids_by_line, F.legacy_text_index(dl_rows), {"dream_log_sha256": dfp["sha256"]})
R["part_of_rule"] = {k: (v if not isinstance(v, list) else len(v)) for k, v in pinfo.items()}

# ---- the D-1145 carriers
flag_info = K.attach_edge_flags(mrecs, flags)
book = K.StubBook({r["id"] for r in mrecs + lrecs + drecs + prec})
ctx_blocks, atm_rels, ctx_info = K.context_records(ctx_rows, have, hidden, book)
der_recs, der_info = K.derived_records([{k: f.get(k) for k in ("fragment_id", "derived_from", "chapter_id", "chapter_level", "encounter_id")} for f in frags],
                                       have, shadow_ids, light_ids, book)
srv_blocks, srv_rels, srv_info = K.serving_records(led_rows, have, book, dream_sets)
act_blocks, act_rels, act_info = K.activity_records(act_rows, have, book)
stub_recs = book.records()
R["carriers"] = {"flags": flag_info, "context": ctx_info, "derived": der_info,
                 "serving": {k: v for k, v in srv_info.items() if k != "by_source"}, "serving_by_source": srv_info["by_source"],
                 "activity": act_info, "stubs": len(stub_recs)}
R["records"] = {"memory": len(mrecs) + len(lrecs), "links": len(prec), "dynamics": len(drecs), "context": len(ctx_blocks) + len(atm_rels),
                "derived": len(der_recs), "serving": len(srv_blocks) + len(srv_rels), "activity": len(act_blocks) + len(act_rels), "stubs": len(stub_recs)}
lap("build")

os.makedirs(OUT, exist_ok=True)
with open(TUP, "rb") as fh:
    end = fh.read().rfind(bytes([10])) + 1
# T.read_rows parses every line; the live log has a space-filled line (offset kept, line skipped and counted)
import hashlib
with open(TUP, "rb") as fh:
    raw = fh.read(end)
located, off, blank = [], 0, 0
for line in raw.split(bytes([10]))[:-1]:
    if line.strip():
        located.append((off, len(line) + 1, json.loads(line)))
    else:
        blank += 1
    off += len(line) + 1
tsha, tbytes = hashlib.sha256(raw).hexdigest(), len(raw)
del raw
R["tuple_blank_lines"] = blank
trecs = T.tuple_records(located)
srecs = S.schema_records([r for _, _, r in located])
jrels, jinfo = B2.join_records(stamps, located)
tsvals = {r["ts"] for _, _, r in located if isinstance(r.get("ts"), (int, float))}
keyed = [s for s in stamps if s.get("census_ts") is not None]
exact = [r for r in jrels if r["body"].get("method") == B2.EXACT]
unm = [s for s in keyed if s["census_ts"] not in tsvals]
R["tuple_log"] = {"rows": len(located), "bytes": tbytes, "sha256": tsha}
R["join"] = dict(jinfo, composite_joined=len(jrels) - len(exact), composite_ambiguous=sum(r["body"]["ambiguous"] for r in jrels if "method" in r["body"] and r["body"]["method"] != B2.EXACT),
                 rows_with_census_ts=len(keyed), census_ts_joined=len(exact),
                 census_ts_head_match_false=sum(not r["body"]["head_match"] for r in exact),
                 census_ts_ambiguous=sum(r["body"]["ambiguous"] for r in exact),
                 census_ts_unmatched_rows=len(unm), census_ts_unmatched_values=sorted({s["census_ts"] for s in unm}),
                 head_match_false_by_source={k: sum(1 for r in exact if not r["body"]["head_match"] and next(s["source"] for s in keyed if "rel:drew_on_tuple:" + s["fragment_id"] == r["id"]) == k) for k in {s["source"] for s in keyed}})
lap("tuples")
msrc = C.rows_fingerprint(frags, edges)
sources = {"geometry_tuples": {"store": T.STORE, "rows": len(located), "sha256": tsha}, "memory_db": msrc, "memory_links": {"store": C.DB_STORE + "#memory_links", "rows": len(links)}, "dream_log": dfp,
           "fragment_context": {"store": C.DB_STORE + "#fragment_context", "rows": len(ctx_rows)},
           "memory_edge_flags": {"store": C.DB_STORE + "#memory_edge_flags", "rows": len(flags)},
           "co_recall_ledger": {"store": K.LEDGER_STORE, "rows": len(led_rows), "blank_lines": led_blank}}
vols = ["memory", "links", "dynamics", "context", "derived", "serving", "activity", "stubs", "schema", "tuples", "joins"]
counts = J.run_conversion(OUT, "carriers-full-1", {"memory": mrecs + lrecs, "links": prec, "dynamics": drecs,
                                                   "context": ctx_blocks + atm_rels, "derived": der_recs,
                                                   "serving": srv_blocks + srv_rels, "activity": act_blocks + act_rels, "stubs": stub_recs, "schema": srecs, "tuples": trecs, "joins": jrels},
                          sources, vols, owner_prefix="to_dux1/")
R["run_counts"] = counts
R["volume_bytes"] = {n: os.path.getsize(J.volume_path(OUT, n)) for n in vols}
lap("write")
del mrecs, lrecs, ctx_blocks, atm_rels, der_recs, srv_blocks, srv_rels, act_blocks, act_rels

rep = V.validate_dir(OUT)
R["validator"] = {"ok": rep.ok, "errors": len(rep.errors), "first": [(e["rule"], e["id"], e.get("msg")) for e in rep.errors[:5]]}
lap("validate")

view = J.load_view(OUT)
mem = C.memory_to_json(view)
bad_f = sum(1 for r in frags if mem["memory_fragments"].get(r["fragment_id"]) != r)
bad_e = sum(1 for r in edges if mem["memory_edges"].get(r["edge_id"]) != r)
lb = F.links_to_json(view)
bad_l = sum(1 for r in links if lb.get((r["parent_id"], r["child_id"], r["link_type"])) != r) + abs(len(lb) - len(links))
db_ = F.dream_log_to_json(view)
bad_d = sum(1 for n, row in dl_rows if db_.get(n) != row) + abs(len(db_) - len(dl_rows))
cj = K.context_to_json(view)
bad_c = sum(1 for r in ctx_rows if cj.get(r["fragment_id"]) != r) + abs(len(cj) - len(ctx_rows))
am = K.at_moment_to_json(view)
exp_am = {}
for r in ctx_rows:
    if r["fragment_id"] in have:
        d = {c: r[c] for c in K.MOMENT_KEYS if r.get(c) is not None}
        if d:
            exp_am[r["fragment_id"]] = d
bad_m = sum(1 for k, v in exp_am.items() if am.get(k) != v) + abs(len(am) - len(exp_am))
fj = K.flags_to_json(view)
edge_ids = {e["edge_id"] for e in edges}
exp_fl = {f["edge_id"]: f for f in flags if f["edge_id"] in edge_ids}
bad_fl = sum(1 for k, v in exp_fl.items() if fj.get(k) != v) + abs(len(fj) - len(exp_fl))
dj = K.derived_to_json(view)
bad_dr = 0; exp_dr = 0
for f in frags:
    exp = {}
    df = f.get("derived_from")
    if df not in (None, "", "[]"):
        try:
            lst = [x for x in json.loads(df) if isinstance(x, str)]
        except ValueError:
            lst = []
        if lst:
            exp["derived_from"] = lst
    if f.get("chapter_id"):
        exp["chapter_id"] = f["chapter_id"]
    if f.get("encounter_id"):
        exp["encounter_id"] = f["encounter_id"]
    if exp:
        exp_dr += 1
    if dj.get(f["fragment_id"], {}) != exp:
        bad_dr += 1
sj = K.serving_to_json(view)
bad_s = 0
for n, row in led_rows:
    got = sj.get(n)
    if got is None or got[0] != row or got[1] != K.is_shadow_source(row.get("source")) or got[2] != [x for x in row.get("ids", []) if isinstance(x, str)]:
        bad_s += 1
bad_s += abs(len(sj) - len(led_rows))
aj = K.activity_to_json(view)
bad_a = sum(1 for r in act_rows if aj.get(r["id"]) != r) + abs(len(aj) - len(act_rows))
R["round_trip_mismatch"] = {"fragments": bad_f, "edges": bad_e, "links": bad_l, "dream_log": bad_d, "fragment_context": bad_c,
                            "at_moment": bad_m, "edge_flags": bad_fl, "derived_rels(per fragment)": bad_dr, "co_recall_ledger": bad_s, "activity_events": bad_a}
R["round_trip_counts"] = {"fragments": len(mem["memory_fragments"]), "edges": len(mem["memory_edges"]), "links": len(lb),
                          "dream_log": len(db_), "fragment_context": len(cj), "at_moment_fragments": len(am), "edge_flags": len(fj),
                          "fragments_with_a_derived_rel": len(dj), "ledger_rows": len(sj)}
tb = T.tuples_to_json(view)
R["round_trip_mismatch"]["tuples"] = sum(1 for off, _, row in located if tb.get(off) != row) + abs(len(tb) - len(located))
got = {k: v for k, v in view.current.items() if v.get("t") == "DREW_ON_TUPLE/1"}
R["round_trip_mismatch"]["tuple_joins"] = sum(1 for r in jrels if (got.get(r["id"]) or {}).get("to") != r["to"] or got[r["id"]]["body"] != r["body"]) + abs(len(got) - len(jrels))
R["round_trip_counts"].update(tuples=len(tb), tuple_joins=len(got))
lap("round_trip")

# carried versus source counts, from the converted view
bytype = {}
for rid, rec in view.current.items():
    bytype[rec.get("t")] = bytype.get(rec.get("t"), 0) + 1
R["carried_by_type"] = {k: v for k, v in sorted(bytype.items(), key=lambda x: str(x[0]))}
has_rel = set()
for rec in view.current.values():
    if view.kind.get(rec["id"]) == "rel":
        for end in (rec["from"], rec["to"]):
            if end.startswith("frag:"):
                has_rel.add(end[5:])
R["fragments_with_a_relation_after_carriers"] = {"count": len(has_rel & have), "of": len(have), "share": round(100.0 * len(has_rel & have) / len(have), 2)}
lap("done")
json.dump(R, open(RES, "w"), indent=1, default=str)
print(json.dumps(R, indent=1, default=str))
K.unregister(); F.unregister(); B2.unregister()
