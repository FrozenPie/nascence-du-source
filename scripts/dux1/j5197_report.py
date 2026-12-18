"""J-5197: DuX1 conversion completeness report. Read-only measurement on a COPY of the live memory DB (argv[1]);
no core import, no converter or data change. Writes docs/lab/J-5197_data/report.json.
Usage: python j5197_report.py COPY_DB"""
import collections, json, os, re, sqlite3, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUTDIR = os.path.join(REPO, "docs", "lab", "J-5197_data")
os.makedirs(OUTDIR, exist_ok=True)
# copy of convert.py DU_EDGE_TYPES (line 25): types the converter marks visible to Du; the rest are lab-only
DU_EDGE_TYPES = {"transformed_into", "part_of", "dreamt_from", "kept_from", "co_recalled_developing",
                 "correspondence_with", "wrote_to", "received_from", "answers"}
db = sqlite3.connect(sys.argv[1])
q = lambda s, a=(): db.execute(s, a).fetchall()
OUT = {}

# ---------------------------------------------------------------- A. source inventory
OUT["fragments_total"] = q("select count(*) from memory_fragments")[0][0]
OUT["frag_origin"] = q("select origin,count(*) from memory_fragments group by 1 order by 2 desc")
OUT["frag_incomplete"] = q("""select sum(content is null or trim(content)=''), sum(embedding is null), sum(timestamp is null),
    sum(origin is null or origin=''), sum(content_hash is null or content_hash=''), sum(temp='hidden') from memory_fragments""")[0]
OUT["frag_incomplete_cols"] = ["empty_content", "no_embedding", "no_timestamp", "no_origin", "no_content_hash", "temp_hidden"]
OUT["frag_incomplete_by_origin"] = q("""select origin,count(*),sum(embedding is null),sum(content is null or trim(content)='')
    from memory_fragments group by 1 having sum(embedding is null)>0 or sum(content is null or trim(content)='')>0
    order by 2 desc limit 12""")
OUT["dup_content_hash"] = q("""select count(*),sum(n) from (select count(*) n from memory_fragments where content_hash is not null
    and content_hash<>'' group by content_hash having n>1)""")[0]
OUT["dup_content_hash_by_origin"] = q("""select origin,count(*) from memory_fragments where content_hash in
    (select content_hash from memory_fragments where content_hash<>'' group by 1 having count(*)>1) group by 1 order by 2 desc limit 8""")
OUT["edges_total"] = q("select count(*) from memory_edges")[0][0]
OUT["links_total"] = q("select count(*) from memory_links")[0][0]

# dream_log.jsonl (source of dream bodies)
dl, bad = [], 0
for line in open(os.path.join(REPO, "data", "dream_log.jsonl"), encoding="utf-8", errors="replace"):
    line = line.strip()
    if not line:
        continue
    try:
        dl.append(json.loads(line))
    except ValueError:
        bad += 1
OUT["dream_log"] = {"rows": len(dl), "unparsable": bad,
                    "with_dream_id": sum(1 for r in dl if r.get("dream_id")),
                    "without_dream_id": sum(1 for r in dl if not r.get("dream_id")),
                    "with_narrative": sum(1 for r in dl if r.get("narrative")),
                    "with_final_narrative": sum(1 for r in dl if r.get("final_narrative")),
                    "with_scenes_detail": sum(1 for r in dl if r.get("scenes_detail")),
                    "with_seed": sum(1 for r in dl if r.get("seed")),
                    "with_material_sources": sum(1 for r in dl if r.get("material_sources")),
                    "key_variants": len({tuple(sorted(r)) for r in dl})}
ids = collections.Counter(r["dream_id"] for r in dl if r.get("dream_id"))
OUT["dream_log"]["distinct_dream_ids"] = len(ids)
OUT["dream_log"]["dream_ids_repeated"] = sum(1 for v in ids.values() if v > 1)
OUT["dream_log"]["first_ts"] = min(float(r["ts"]) for r in dl)
OUT["dream_log"]["first_ts_with_id"] = min(float(r["ts"]) for r in dl if r.get("dream_id"))
dl_ids = set(ids)

# ---------------------------------------------------------------- B. the two edge stores
OUT["me_by_type"] = q("""select edge_type,src_kind,dst_kind,count(*),count(distinct src_id),count(distinct dst_id),
    round(min(weight),3),round(max(weight),3),sum(provenance is null or provenance=''),count(distinct provenance),
    min(created),max(created) from memory_edges group by 1,2,3 order by 4 desc""")
OUT["me_by_type_cols"] = ["type", "src_kind", "dst_kind", "n", "dist_src", "dist_dst", "wmin", "wmax", "no_prov", "dist_prov", "tmin", "tmax"]
OUT["me_converter_visibility"] = {"du": q("select count(*) from memory_edges where edge_type in (%s)" % ",".join("?" * len(DU_EDGE_TYPES)),
                                          tuple(DU_EDGE_TYPES))[0][0]}
OUT["me_converter_visibility"]["lab_only"] = OUT["edges_total"] - OUT["me_converter_visibility"]["du"]
OUT["ml_by_type"] = q("""select link_type,count(*),count(distinct parent_id),count(distinct child_id),round(min(weight),3),round(max(weight),3),
    min(created),max(created),count(distinct cast(created/86400 as int)) from memory_links group by 1 order by 2 desc""")
OUT["ml_by_type_cols"] = ["type", "n", "dist_parent", "dist_child", "wmin", "wmax", "tmin", "tmax", "distinct_days"]
# direction semantics of links: what kind of fragment sits on each side
OUT["ml_direction"] = q("""select l.link_type,pf.layer,cf.layer,count(*) from memory_links l
    left join memory_fragments pf on pf.fragment_id=l.parent_id left join memory_fragments cf on cf.fragment_id=l.child_id
    group by 1,2,3 order by 4 desc limit 14""")
OUT["ml_direction_abstr"] = q("""select l.link_type,round(avg(pf.abstraction_level),2),round(avg(cf.abstraction_level),2),
    round(avg(pf.timestamp<cf.timestamp),3) from memory_links l join memory_fragments pf on pf.fragment_id=l.parent_id
    join memory_fragments cf on cf.fragment_id=l.child_id group by 1""")
OUT["ml_direction_abstr_cols"] = ["type", "avg_abstraction_parent", "avg_abstraction_child", "share_parent_older_than_child"]
# endpoints
OUT["ml_endpoint_missing"] = q("""select link_type,sum(parent_id not in (select fragment_id from memory_fragments)),
    sum(child_id not in (select fragment_id from memory_fragments)),count(*) from memory_links group by 1""")
OUT["ml_self_links"] = q("select count(*) from memory_links where parent_id=child_id")[0][0]
# reciprocal rows (same type both ways)
OUT["ml_reciprocal"] = q("""select a.link_type,count(*) from memory_links a join memory_links b on a.parent_id=b.child_id
    and a.child_id=b.parent_id and a.link_type=b.link_type group by 1""")
OUT["me_reciprocal_ff"] = q("""select a.edge_type,count(*) from memory_edges a join memory_edges b on a.src_id=b.dst_id and a.dst_id=b.src_id
    and a.edge_type=b.edge_type and a.src_kind='fragment' and a.dst_kind='fragment' group by 1""")
# same fragment pair in both stores
OUT["pair_overlap"] = q("""select e.edge_type,l.link_type,count(*) from memory_edges e join memory_links l on
    ((e.src_id=l.parent_id and e.dst_id=l.child_id) or (e.src_id=l.child_id and e.dst_id=l.parent_id))
    where e.src_kind='fragment' and e.dst_kind='fragment' group by 1,2 order by 3 desc limit 10""")
# a pair carrying more than one link type
OUT["ml_pair_multi_type"] = q("""select count(*) from (select 1 from (select min(parent_id,child_id) a,max(parent_id,child_id) b,link_type
    from memory_links group by 1,2,3) group by a,b having count(*)>1)""")[0][0]
# duplicate_of: superseded and chained
OUT["dupof"] = {
    "rows": q("select count(*) from memory_links where link_type='duplicate_of'")[0][0],
    "child_still_a_fragment": q("""select count(*) from memory_links l where link_type='duplicate_of' and child_id in
        (select fragment_id from memory_fragments)""")[0][0],
    "parent_still_a_fragment": q("""select count(*) from memory_links l where link_type='duplicate_of' and parent_id in
        (select fragment_id from memory_fragments)""")[0][0],
    "child_is_also_a_parent_of_dupof": q("""select count(*) from memory_links a where link_type='duplicate_of' and child_id in
        (select parent_id from memory_links where link_type='duplicate_of')""")[0][0],
    "child_has_other_link_or_edge": q("""select count(*) from memory_links a where link_type='duplicate_of' and (child_id in
        (select parent_id from memory_links where link_type<>'duplicate_of') or child_id in
        (select child_id from memory_links where link_type<>'duplicate_of') or child_id in (select src_id from memory_edges where src_kind='fragment')
        or child_id in (select dst_id from memory_edges where dst_kind='fragment'))""")[0][0],
    "same_content_hash": q("""select count(*) from memory_links l join memory_fragments p on p.fragment_id=l.parent_id
        join memory_fragments c on c.fragment_id=l.child_id where link_type='duplicate_of' and p.content_hash=c.content_hash""")[0][0],
}
# endpoint resolution for memory_edges, by kind
res = {}
def exists_sql(kind):
    return {"fragment": "select fragment_id from memory_fragments", "shadow_event": "select event_id from shadow_events",
            "light_event": "select event_id from light_events", "cycle": "select cycle_id from shadow_events union select cycle_id from light_events",
            "question": "select episode_id from investigative_episodes"}.get(kind)
for kind in [k for (k,) in q("select src_kind from memory_edges union select dst_kind from memory_edges")]:
    ids_k = set()
    for col in ("src", "dst"):
        ids_k |= {i for (i,) in q(f"select distinct {col}_id from memory_edges where {col}_kind=?", (kind,))}
    if kind == "dream":
        have = dl_ids
        note = "dream_log.jsonl dream_id"
    elif exists_sql(kind):
        have = {i for (i,) in q(exists_sql(kind))}
        note = "table"
    else:
        have, note = None, "no source table known (id only)"
    res[kind] = {"distinct_ids": len(ids_k), "resolve": (len(ids_k & have) if have is not None else None), "against": note}
OUT["me_endpoint_resolution"] = res

# ---------------------------------------------------------------- C. dream identity and the part_of backfill rule
PAT = re.compile(r"^\[Dream (\S+?), scene (\d+)/(\d+)\]")
partof = {fid: d for fid, d in q("select src_id,dst_id from memory_edges where edge_type='part_of' and src_kind='fragment'")}
partof_multi = q("select count(*) from (select src_id from memory_edges where edge_type='part_of' group by 1 having count(*)>1)")[0][0]
rows = q("select fragment_id,substr(content,1,80),timestamp from memory_fragments where origin='dream'")
D = {"scene_fragments": len(rows)}
parsed = {}
noparse = []
for fid, t, ts in rows:
    m = PAT.match(t or "")
    if m:
        parsed[fid] = (m.group(1), int(m.group(2)), int(m.group(3)), ts)
    else:
        noparse.append((fid, ts))
D["prefix_parses"] = len(parsed)
D["prefix_missing"] = len(noparse)
D["prefix_missing_ts_range"] = [min(t for _, t in noparse), max(t for _, t in noparse)] if noparse else None
D["with_part_of"] = sum(1 for f, *_ in rows if f in partof)
D["part_of_rows_multi_per_src"] = partof_multi
# validate the rule against the 1,990 that already have the edge
agree = conflict = 0
conf_samples = []
for fid, (d, i, n, ts) in parsed.items():
    if fid in partof:
        if partof[fid] == d:
            agree += 1
        else:
            conflict += 1
            if len(conf_samples) < 3:
                conf_samples.append((fid, d, partof[fid]))
D["rule_agrees_with_existing_edge"] = agree
D["rule_conflicts_existing_edge"] = conflict
D["rule_conflict_samples"] = conf_samples
D["edge_present_but_prefix_missing"] = sum(1 for f, _ in noparse if f in partof)
D["candidates_for_backfill"] = sum(1 for f in parsed if f not in partof)
D["unprefixed_without_edge_unfillable"] = sum(1 for f, _ in noparse if f not in partof)
# does one dream id map to exactly one dream: ids in prefix vs dream_log vs edge dst ids
pre_ids = collections.defaultdict(list)
for fid, (d, i, n, ts) in parsed.items():
    pre_ids[d].append((i, n, ts, fid))
D["distinct_dream_ids_in_prefix"] = len(pre_ids)
D["prefix_ids_in_dream_log"] = len(set(pre_ids) & dl_ids)
D["prefix_ids_not_in_dream_log"] = len(set(pre_ids) - dl_ids)
edge_dream_ids = {d for d in partof.values()}
D["part_of_dream_ids"] = len(edge_dream_ids)
D["part_of_ids_in_dream_log"] = len(edge_dream_ids & dl_ids)
D["part_of_ids_not_in_dream_log"] = len(edge_dream_ids - dl_ids)
D["dream_log_ids_with_no_scene_fragments"] = len(dl_ids - set(pre_ids) - edge_dream_ids)
# scene uniqueness: (dream, scene idx) -> one fragment? n consistent? idx<=n?
dupscene = bad_idx = incons = mism_dl = 0
scenes_by_dream = {}
dl_scenes = {}
for r in dl:
    if r.get("dream_id"):
        try:
            dl_scenes[r["dream_id"]] = int(r.get("scenes"))
        except (TypeError, ValueError):
            pass
for d, lst in pre_ids.items():
    c = collections.Counter(i for i, *_ in lst)
    dupscene += sum(1 for v in c.values() if v > 1)
    bad_idx += sum(1 for i, n, *_ in lst if i < 1 or i > n)
    if len({n for _, n, *_ in lst}) > 1:
        incons += 1
    scenes_by_dream[d] = (len(c), max(n for _, n, *_ in lst))
    if d in dl_scenes and dl_scenes[d] != max(n for _, n, *_ in lst):
        mism_dl += 1
D["duplicate_scene_index_within_dream"] = dupscene
D["scene_index_out_of_range"] = bad_idx
D["dreams_with_inconsistent_scene_total"] = incons
D["dreams_whose_scene_total_differs_from_dream_log"] = mism_dl
D["dreams_complete_all_scenes_present"] = sum(1 for k, (have, tot) in scenes_by_dream.items() if have == tot)
D["dreams_incomplete_scenes_missing"] = sum(1 for k, (have, tot) in scenes_by_dream.items() if have != tot)
# dreams where a part_of exists for some scenes but not others (mixed)
mixed = 0
for d, lst in pre_ids.items():
    has = [f in partof for *_, f in lst]
    if any(has) and not all(has):
        mixed += 1
D["dreams_with_mixed_edge_state"] = mixed
# fragment ids of backfill candidates by dream-log presence
D["candidates_whose_dream_in_dream_log"] = sum(1 for f, (d, *_x) in parsed.items() if f not in partof and d in dl_ids)
cand_ts = [parsed[f][3] for f in parsed if f not in partof]
if cand_ts:
    D["candidates_ts_range"] = [min(cand_ts), max(cand_ts)]
# dreamt_from: sources per dream vs dream_log seed
D["dreamt_from_dreams"] = q("select count(distinct src_id) from memory_edges where edge_type='dreamt_from'")[0][0]
D["dreamt_from_ids_in_dream_log"] = len({s for (s,) in q("select distinct src_id from memory_edges where edge_type='dreamt_from'")} & dl_ids)
# dreams as EXTERNAL stubs in converter: every distinct dream id named by an edge
OUT["dream"] = D

# ---------------------------------------------------------------- D. four-state per fragment origin
db.execute("create temp table fx as select f.fragment_id fid, f.origin, f.cold,"
           " (f.fragment_id in (select src_id from memory_edges where src_kind='fragment') or f.fragment_id in (select dst_id from memory_edges where dst_kind='fragment')) me,"
           " (f.fragment_id in (select parent_id from memory_links) or f.fragment_id in (select child_id from memory_links)) ml from memory_fragments f")
OUT["state_by_origin"] = q("""select origin,count(*),sum(me=1 and ml=0),sum(me=0 and ml=1),sum(me=1 and ml=1),sum(me=0 and ml=0)
    from fx group by 1 order by 2 desc limit 26""")
OUT["state_by_origin_cols"] = ["origin", "n", "edges_only", "links_only", "both", "neither"]
OUT["state_totals"] = q("select count(*),sum(me=1 and ml=0),sum(me=0 and ml=1),sum(me=1 and ml=1),sum(me=0 and ml=0) from fx")[0]
# of the 'neither' set: how many are cold, and how many are raw origins that a gist could later distil
OUT["neither_cold"] = q("select sum(cold=1),count(*) from fx where me=0 and ml=0")[0]
# fragments with a links-only relation: the DuX1 converter shows them as unrelated
OUT["converter_blind_links_only"] = q("select count(*) from fx where me=0 and ml=1")[0][0]

# ---------------------------------------------------------------- E. identity uncertainty
OUT["identity"] = {
    "fragment_id_not_uuid": q("select count(*) from memory_fragments where fragment_id not glob '????????-????-????-????-????????????'")[0][0],
    "edge_person_ids": q("select dst_id,count(*) from memory_edges where dst_kind='person' group by 1 order by 2 desc limit 6"),
    "edge_person_prov": q("select provenance,count(*) from memory_edges where dst_kind='person' group by 1 order by 2 desc limit 4"),
    "dup_hash_groups": OUT["dup_content_hash"],
}
json.dump(OUT, open(os.path.join(OUTDIR, "report.json"), "w"), indent=1, default=str)
print("ok", OUTDIR)
