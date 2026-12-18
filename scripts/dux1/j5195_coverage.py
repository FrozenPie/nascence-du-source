"""J-5195 part 1: edge coverage on a COPY of the live memory DB (argv[1]). Read-only; no core import. Writes docs/lab/J-5195_data/coverage.json"""
import sqlite3, sys, json, collections, datetime
db = sqlite3.connect(sys.argv[1]); q = lambda s, a=(): db.execute(s, a).fetchall()
OUT = {}
N = q("select count(*) from memory_fragments")[0][0]; OUT["n_fragments"] = N
db.execute("create temp table fe(fid text, src text, etype text)")
db.execute("insert into fe select src_id,'me',edge_type from memory_edges where src_kind='fragment'")
db.execute("insert into fe select dst_id,'me',edge_type from memory_edges where dst_kind='fragment'")
db.execute("insert into fe select parent_id,'ml',link_type from memory_links")
db.execute("insert into fe select child_id,'ml',link_type from memory_links")
db.execute("create index tfe on fe(fid)")
db.execute("create temp table fx as select fid, max(src='me') me, max(src='ml') ml, count(*) n from fe group by fid")
db.execute("create index tfx on fx(fid)")
db.execute("create temp table f as select f.fragment_id fid, f.origin, f.layer, f.kind, f.timestamp ts, f.cold, f.abstraction_level al, f.source_type st, strftime('%Y-%m',f.timestamp,'unixepoch') mo, coalesce(x.me,0) me, coalesce(x.ml,0) ml, (x.fid is not null) any_ from memory_fragments f left join fx x on x.fid=f.fragment_id")
OUT["any"] = q("select count(*),sum(any_),sum(me),sum(ml),sum(me=1 and ml=1) from f")[0]
OUT["dangling_fragment_endpoints_of_edges"] = q("select count(distinct fid) from fe where fid not in (select fragment_id from memory_fragments)")[0][0]
def grp(col, lim=40):
    return q(f"select {col},count(*),sum(any_),round(100.0*sum(any_)/count(*),2),sum(me),sum(ml) from f group by 1 order by 2 desc limit {lim}")
for k in ("origin", "layer", "kind", "al", "cold", "st", "mo"):
    OUT["by_" + k] = grp(k)
# by edge type: distinct fragments touched, and by origin
OUT["frags_by_etype"] = q("select src,etype,count(distinct fid) from fe group by 1,2 order by 3 desc")
OUT["etype_by_origin"] = q("select fe.src,fe.etype,f.origin,count(distinct fe.fid) from fe join f on f.fid=fe.fid group by 1,2,3 order by 4 desc limit 60")
# monthly creation rate
OUT["me_month"] = q("select strftime('%Y-%m',created,'unixepoch') m,edge_type,count(*) from memory_edges group by 1,2 order by 1,3 desc")
OUT["ml_month"] = q("select strftime('%Y-%m',created,'unixepoch') m,link_type,count(*) from memory_links group by 1,2 order by 1,3 desc")
OUT["frag_month"] = q("select strftime('%Y-%m',timestamp,'unixepoch'),count(*) from memory_fragments group by 1 order by 1")
OUT["frag_month_origin"] = q("select strftime('%Y-%m',timestamp,'unixepoch') m,origin,count(*) from memory_fragments group by 1,2 having count(*)>200 order by 1,3 desc")
# outage
OUT["outage_week"] = q("select strftime('%Y-%W',timestamp,'unixepoch') w,count(*) from memory_fragments where timestamp between strftime('%s','2026-06-20') and strftime('%s','2026-08-31') group by 1 order by 1")
OUT["outage_edges_week"] = q("select strftime('%Y-%W',created,'unixepoch') w,count(*) from memory_edges where created between strftime('%s','2026-06-20') and strftime('%s','2026-08-31') group by 1 order by 1")
OUT["outage_links_week"] = q("select strftime('%Y-%W',created,'unixepoch') w,count(*) from memory_links where created between strftime('%s','2026-06-20') and strftime('%s','2026-08-31') group by 1 order by 1")
# dangling per edge type (fragment endpoint missing) = created then lost (row deleted)
OUT["dangling_me"] = q("""select edge_type,count(*) from memory_edges e where (src_kind='fragment' and src_id not in (select fragment_id from memory_fragments)) or (dst_kind='fragment' and dst_id not in (select fragment_id from memory_fragments)) group by 1""")
OUT["dangling_ml"] = q("""select link_type,count(*) from memory_links where parent_id not in (select fragment_id from memory_fragments) or child_id not in (select fragment_id from memory_fragments) group by 1""")
OUT["flags"] = q("select flag,count(*) from memory_edge_flags group by 1")
OUT["flags_by_etype"] = q("select e.edge_type,fl.flag,count(*) from memory_edge_flags fl left join memory_edges e on e.edge_id=fl.edge_id group by 1,2")
# family coverage: dream scenes = origin 'dream'
OUT["dream_origin"] = q("select count(*),sum(fid in (select src_id from memory_edges where edge_type='part_of')) from f where origin='dream'")[0]
OUT["dream_origin_by_month"] = q("select mo,count(*),sum(fid in (select src_id from memory_edges where edge_type='part_of')) from f where origin='dream' group by 1 order by 1")
OUT["dreams"] = q("select count(distinct dst_id) from memory_edges where edge_type='part_of'")[0][0]
OUT["dreams_with_sources"] = q("select count(distinct src_id) from memory_edges where edge_type='dreamt_from'")[0][0]
OUT["dream_src_frag_exist"] = q("select count(*),sum(dst_id in (select fragment_id from memory_fragments)) from memory_edges where edge_type='dreamt_from' and dst_kind='fragment'")[0]
OUT["dream_overlap_scene_and_source"] = q("select count(distinct fid) from f where fid in (select src_id from memory_edges where edge_type='part_of') and fid in (select dst_id from memory_edges where edge_type='dreamt_from' and dst_kind='fragment')")[0][0]
# correspondence
OUT["letter_like"] = q("select origin,count(*),sum(any_) from f where origin in ('letter','peer','correspondence','letter_in','letter_out','peer_letter') or origin like '%letter%' or origin like '%peer%' group by 1")
OUT["corr_edges_distinct_frag"] = q("select edge_type,count(distinct src_id) from memory_edges where edge_type in ('correspondence_with','wrote_to','received_from') group by 1")
OUT["corr_frag_with_both"] = q("select count(*) from (select src_id from memory_edges where edge_type in ('wrote_to','received_from') intersect select src_id from memory_edges where edge_type='correspondence_with')")[0][0]
json.dump(OUT, open("docs/lab/J-5195_data/coverage.json", "w"), indent=1, default=str)
print("any,sum_any,me,ml,both", OUT["any"], "dangling endpoints", OUT["dangling_fragment_endpoints_of_edges"])
