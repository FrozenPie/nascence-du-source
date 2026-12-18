"""J-5195 part 1 extras on the DB copy (argv[1]) and a read-only backup (argv[2])."""
import sqlite3, sys, json
db = sqlite3.connect(sys.argv[1]); q = lambda s, a=(): db.execute(s, a).fetchall(); O = {}
pin = json.load(open("docs/lab/dux1_phase0/sample_pin.json")); ids = pin.get("ids") or pin.get("fragment_ids") or []
O["pin_keys"] = list(pin)[:6]; O["pin_n"] = len(ids)
if ids:
    db.execute("create temp table s(fid text primary key)"); db.executemany("insert or ignore into s values(?)", [(i,) for i in ids])
    O["sample_any_me_frag"] = q("select count(distinct fid) from s where fid in (select src_id from memory_edges where src_kind='fragment' union select dst_id from memory_edges where dst_kind='fragment')")[0][0]
    O["sample_any_ml"] = q("select count(distinct fid) from s where fid in (select parent_id from memory_links union select child_id from memory_links)")[0][0]
    O["sample_any_me_both_ends_in_sample"] = q("select count(distinct x) from (select src_id x from memory_edges where src_kind='fragment' and (dst_kind!='fragment' or dst_id in (select fid from s)) and src_id in (select fid from s) union select dst_id from memory_edges where dst_kind='fragment' and (src_kind!='fragment' or src_id in (select fid from s)) and dst_id in (select fid from s))")[0][0]
    O["sample_origin"] = q("select f.origin,count(*) from memory_fragments f join s on s.fid=f.fragment_id group by 1 order by 2 desc limit 8")
# transformed_into dangling side
O["ti_total"] = q("select count(*) from memory_edges where edge_type='transformed_into'")[0][0]
O["ti_src_missing"] = q("select count(*) from memory_edges where edge_type='transformed_into' and src_id not in (select fragment_id from memory_fragments)")[0][0]
O["ti_dst_missing"] = q("select count(*) from memory_edges where edge_type='transformed_into' and dst_id not in (select fragment_id from memory_fragments)")[0][0]
O["ti_dangling_prov"] = q("select substr(provenance,1,40),count(*) from memory_edges where edge_type='transformed_into' and dst_id not in (select fragment_id from memory_fragments) group by 1 order by 2 desc limit 5")
O["ti_dangling_by_month"] = q("select strftime('%Y-%m',created,'unixepoch'),count(*) from memory_edges where edge_type='transformed_into' and dst_id not in (select fragment_id from memory_fragments) group by 1")
b = sqlite3.connect("file:%s?mode=ro" % sys.argv[2], uri=True)
miss = [r[0] for r in db.execute("select dst_id from memory_edges where edge_type='transformed_into' and dst_id not in (select fragment_id from memory_fragments)")]
inb = 0
for i in range(0, len(miss), 500):
    ch = miss[i:i+500]; inb += b.execute("select count(*) from memory_fragments where fragment_id in (%s)" % ",".join("?"*len(ch)), ch).fetchone()[0]
O["ti_dangling_dst_present_in_backup_pre_J5113"] = [inb, len(miss)]
O["backup_counts"] = [b.execute("select count(*) from memory_fragments").fetchone()[0], b.execute("select count(*) from memory_edges").fetchone()[0], b.execute("select count(*) from memory_links").fetchone()[0]]
# edges in backup missing from live (lost)
lost = 0
try:
    b.execute("attach database ? as lv", (sys.argv[1],)) if False else None
except Exception: pass
be = {(r[0], r[1], r[2], r[3], r[4]) for r in b.execute("select src_kind,src_id,dst_kind,dst_id,edge_type from memory_edges")}
le = {(r[0], r[1], r[2], r[3], r[4]) for r in db.execute("select src_kind,src_id,dst_kind,dst_id,edge_type from memory_edges")}
import collections
O["edges_in_backup_not_live"] = collections.Counter(k[4] for k in be - le).most_common()
bl = {(r[0], r[1], r[2]) for r in b.execute("select parent_id,child_id,link_type from memory_links")}
ll = {(r[0], r[1], r[2]) for r in db.execute("select parent_id,child_id,link_type from memory_links")}
O["links_in_backup_not_live"] = collections.Counter(k[2] for k in bl - ll).most_common()
# inner_thought coverage by month; cold share
O["inner_thought_by_month"] = q("select strftime('%Y-%m',timestamp,'unixepoch'),count(*) from memory_fragments where origin='inner_thought' group by 1")
O["tombstone_cold_edged"] = q("select cold,count(*) from memory_fragments where fragment_id in (select child_id from memory_links where link_type='distilled_from') group by 1")
# edge-capable families: which origins have a writer at all
O["origins_zero_edges_min"] = q("select origin,count(*) from memory_fragments where fragment_id not in (select src_id from memory_edges where src_kind='fragment' union select dst_id from memory_edges where dst_kind='fragment' union select parent_id from memory_links union select child_id from memory_links) group by 1 order by 2 desc limit 8")
json.dump(O, open("docs/lab/J-5195_data/extra.json", "w"), indent=1, default=str)
for k, v in O.items(): print(k, json.dumps(v, default=str)[:400])
