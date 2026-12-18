"""J-5220 Part A: independent-truth counts per family. Read-only. Prints counts."""
import sqlite3, sys, json, re, collections, math
sys.stdout.reconfigure(encoding='utf-8')
OUT = 'docs/lab/J-5220_data/'
c = sqlite3.connect('file:data/memory/nascence.db?mode=ro', uri=True)
c.execute('PRAGMA query_only=1')
R = {}
def pairs(n): return n*(n-1)//2
# A1 dream scenes
pat = re.compile(r'^\[Dream (\S+?), scene (\d+)/(\d+)\]')
scenes = collections.defaultdict(list); noprefix = 0; tot = 0; edge_pof = {}
for fid, content, ts in c.execute("select fragment_id, content, timestamp from memory_fragments where origin='dream'"):
    tot += 1
    m = pat.match(content or '')
    if m: scenes[m.group(1)].append((int(m.group(2)), int(m.group(3)), ts, fid))
    else: noprefix += 1
within = sum(pairs(len(v)) for v in scenes.values())
nscen = sum(len(v) for v in scenes.values())
multi = [v for v in scenes.values() if len(v) >= 2]
spread = [max(x[2] for x in v) - min(x[2] for x in v) for v in multi]
R['A1_dream_scenes'] = {'dream_origin_fragments': tot, 'with_prefix_id': nscen, 'no_prefix': noprefix, 'dreams_with_prefix': len(scenes),
  'dreams_with_2plus_scenes': len(multi), 'scenes_in_multi_scene_dreams': sum(len(v) for v in multi),
  'within_dream_pairs': within, 'cross_dream_pairs(non-relationships, exact by id)': pairs(nscen) - within,
  'dreams_whose_scenes_all_within_3600s': sum(1 for s in spread if s <= 3600), 'dreams_spread_gt_3600s': sum(1 for s in spread if s > 3600),
  'scenes_in_dreams_spread_gt_3600s': sum(len(v) for v, s in zip(multi, spread) if s > 3600)}
# dreams whose id-prefix scenes: how many distinct dreams in dream_log (read-only jsonl)
ids = set(); rows = 0; noid = 0
for line in open('data/dream_log.jsonl', encoding='utf-8'):
    line = line.strip()
    if not line: continue
    try: r = json.loads(line)
    except ValueError: continue
    rows += 1
    d = r.get('dream_id')
    if d: ids.add(d)
    else: noid += 1
R['A1_dream_scenes']['dream_log_rows'] = rows; R['A1_dream_scenes']['dream_log_rows_without_dream_id'] = noid; R['A1_dream_scenes']['prefix_ids_in_dream_log'] = len(set(scenes) & ids)
# A2 transformed_into
have = {r[0] for r in c.execute("select fragment_id from memory_fragments")}
src = collections.defaultdict(list)
for s, d in c.execute("select src_id, dst_id from memory_edges where edge_type='transformed_into'"): src[s].append(d)
ex = {s: [d for d in v if d in have] for s, v in src.items()}
R['A2_transformed_into'] = {'edges': sum(len(v) for v in src.values()), 'distinct_sources_(essay_side)': len(src), 'edges_with_existing_dst': sum(len(v) for v in ex.values()),
   'essays_with_1plus_existing_dst': sum(1 for v in ex.values() if v), 'essays_with_3plus_existing_dst': sum(1 for v in ex.values() if len(v) >= 3),
   'essays_with_all_dst_missing': sum(1 for v in ex.values() if not v), 'derived_from_dict_carrying_same_lineage(essay fragments)': 165}
# does the essay src fragment exist and origin
o = collections.Counter(); 
for s in src:
    r = c.execute("select origin from memory_fragments where fragment_id=?", (s,)).fetchone(); o[r[0] if r else None] += 1
R['A2_transformed_into']['src_origin'] = dict(o)
# A3 kept_from
kf = collections.defaultdict(list); dt = 0; n = 0
for s, d, prov in c.execute("select src_id, dst_id, provenance from memory_edges where edge_type='kept_from'"):
    kf[s].append(d); n += 1; dt += ('dt=' in (prov or ''))
R['A3_kept_from'] = {'edges': n, 'keepsakes': len(kf), 'keepsakes_with_2plus_fragments': sum(1 for v in kf.values() if len(v) >= 2), 'edges_whose_provenance_names_a_time_offset_dt': dt}
# A5 SRC book pieces
srcs = collections.defaultdict(list)
for fid, sid, st, so in c.execute("select fragment_id, source_id, source_type, source_offset from memory_fragments where source_id is not null and source_id!=''"):
    srcs[(st, sid)].append(so)
bt = collections.Counter(); 
for (st, sid), v in srcs.items(): bt[st] += 1
bk = [v for (st, sid), v in srcs.items() if st == 'book']
R['A5_book_adjacency'] = {'source_groups_by_type': dict(bt), 'book_pieces': sum(len(v) for v in bk), 'books': len(bk), 'books_with_3plus_pieces': sum(1 for v in bk if len(v) >= 3),
   'pieces_with_source_offset': sum(1 for v in bk for x in v if x is not None), 'cross_book_non_relationship_pairs_(exact)': pairs(sum(len(v) for v in bk)) - sum(pairs(len(v)) for v in bk)}
# A6 duplicates / content hash
R['A6_duplicate_of'] = {'links': c.execute("select count(*) from memory_links where link_type='duplicate_of'").fetchone()[0],
  'hash_groups_gt1': c.execute("select count(*) from (select content_hash from memory_fragments where content_hash is not null group by 1 having count(*)>1)").fetchone()[0],
  'fragments_in_hash_groups_gt1': c.execute("select sum(n) from (select count(*) n from memory_fragments where content_hash is not null group by content_hash having n>1)").fetchone()[0]}
# A7 correspondence
corr = {}
for et, p, n in c.execute("select edge_type, substr(provenance,1,38), count(*) from memory_edges where edge_type in ('wrote_to','received_from','correspondence_with') group by 1,2"): corr[f'{et}|{p}'] = n
R['A7_correspondence_edges'] = corr
R['A7_correspondence_origins'] = {o: n for o, n in c.execute("select origin,count(*) from memory_fragments where origin in ('letter','peer','peer_reflection') group by 1")}
# A8 object identity from world_substrate (read-only)
w = json.load(open('data/world_substrate.json', encoding='utf-8'))
nobs = {k: len(v['observations']) for k, v in w.items()}
cls = collections.defaultdict(list)
for k, v in w.items(): cls[v['object_class']].append(k)
tot_obs = sum(nobs.values()); within_o = sum(pairs(n) for n in nobs.values())
same_cls_diff = 0
for cl, ks in cls.items():
    s = sum(nobs[k] for k in ks); same_cls_diff += pairs(s) - sum(pairs(nobs[k]) for k in ks)
R['A8_object_observation_of'] = {'objects': len(w), 'observations': tot_obs, 'objects_with_obs': sum(1 for n in nobs.values() if n), 'objects_with_2plus': sum(1 for n in nobs.values() if n >= 2),
  'objects_with_3to8(J-5178 OB rule)': sum(1 for n in nobs.values() if 3 <= n <= 8), 'objects_with_9plus': sum(1 for n in nobs.values() if n >= 9), 'objects_with_60plus': sum(1 for n in nobs.values() if n >= 60),
  'observations_in_objects_with_2plus': sum(n for n in nobs.values() if n >= 2), 'within_object_pairs': within_o, 'same_class_different_object_pairs(hard negatives, exact by id)': same_cls_diff,
  'all_pairs': pairs(tot_obs), 'obs_provenance': dict(collections.Counter(o.get('provenance') for v in w.values() for o in v['observations']))}
R['A8_object_observation_of']['top_objects'] = sorted(nobs.items(), key=lambda kv: -kv[1])[:9]
json.dump(R, open(OUT + 'truth_counts.json', 'w'), indent=1, default=str)
for k, v in R.items(): print(k, json.dumps(v, default=str)[:900])
