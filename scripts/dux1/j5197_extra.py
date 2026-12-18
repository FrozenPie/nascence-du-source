"""J-5197 extras: frontier question ids, edges the current selector would drop, the 282 unprefixed dream scenes vs dream_log.
Read-only on a COPY (argv[1]). Appends 'extra' to docs/lab/J-5197_data/report.json."""
import json, os, re, sqlite3, sys, collections
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
P = os.path.join(REPO, "docs", "lab", "J-5197_data", "report.json")
R = json.load(open(P))
db = sqlite3.connect(sys.argv[1]); q = lambda s, a=(): db.execute(s, a).fetchall()
X = {}
fr = json.load(open(os.path.join(REPO, "data", "frontier.json"), encoding="utf-8"))
qids = {str(x.get("id")) for x in fr.get("questions", [])}
X["frontier_questions"] = len(qids)
ans = {i for (i,) in q("select distinct dst_id from memory_edges where edge_type='answers'")}
X["answers_question_ids"] = len(ans)
X["answers_ids_in_frontier_json"] = len(ans & qids)
fin = {i for (i,) in q("select distinct dst_id from memory_edges where dst_kind='frontier'")}
X["frontier_kind_ids"] = len(fin)
X["frontier_kind_ids_in_frontier_json"] = len(fin & qids)
# edges the current selector drops in a FULL conversion: a fragment endpoint with no memory_fragments row
X["edges_with_missing_fragment_endpoint"] = q("""select edge_type,count(*) from memory_edges where
    (src_kind='fragment' and src_id not in (select fragment_id from memory_fragments)) or
    (dst_kind='fragment' and dst_id not in (select fragment_id from memory_fragments)) group by 1 order by 2 desc""")
X["edges_with_missing_fragment_endpoint_total"] = sum(n for _, n in X["edges_with_missing_fragment_endpoint"])
# edges whose kind endpoint is a non-fragment: stubbed as EXTERNAL/1
X["external_stub_ids_by_kind"] = q("""select k,count(distinct i) from (select src_kind k,src_id i from memory_edges where src_kind<>'fragment'
    union all select dst_kind,dst_id from memory_edges where dst_kind<>'fragment') group by 1 order by 2 desc""")
# unprefixed dream scenes vs dream_log: exact text tie only (never time or similarity)
dl = []
for line in open(os.path.join(REPO, "data", "dream_log.jsonl"), encoding="utf-8", errors="replace"):
    line = line.strip()
    if line:
        dl.append(json.loads(line))
norm = lambda s: " ".join((s or "").split())
by_narr = collections.defaultdict(list)
for r in dl:
    for key in ("narrative", "final_narrative"):
        if r.get(key):
            by_narr[norm(r[key])].append((r.get("dream_id"), key))
    for sc in (r.get("scenes_detail") if isinstance(r.get("scenes_detail"), list) else []):
        if isinstance(sc, dict) and sc.get("narrative"):
            by_narr[norm(sc["narrative"])].append((r.get("dream_id"), "scene"))
PAT = re.compile(r"^\[Dream (\S+?), scene (\d+)/(\d+)\]")
exact = ambiguous = none = with_id = 0
total = 0
for fid, content in q("select fragment_id,content from memory_fragments where origin='dream'"):
    if PAT.match(content or ""):
        continue
    total += 1
    hits = by_narr.get(norm(content))
    if not hits:
        none += 1
        continue
    ids = {h[0] for h in hits}
    if len(hits) == 1 or len(ids) == 1:
        exact += 1
        if None not in ids:
            with_id += 1
    else:
        ambiguous += 1
X["unprefixed_scene_total"] = total
X["unprefixed_exact_text_match_in_dream_log"] = exact
X["unprefixed_exact_match_that_carries_a_dream_id"] = with_id
X["unprefixed_ambiguous_match"] = ambiguous
X["unprefixed_no_text_match"] = none
# dream_log ids with no scene fragments: do they have dreamt_from edges, and when
miss = {r["dream_id"] for r in dl if r.get("dream_id")} - {m.group(1) for (c,) in q("select substr(content,1,60) from memory_fragments where origin='dream'") for m in [PAT.match(c or "")] if m}
X["dream_log_ids_without_scene_fragments"] = len(miss)
X["of_those_with_dreamt_from"] = len(miss & {i for (i,) in q("select distinct src_id from memory_edges where edge_type='dreamt_from'")})
R["extra"] = X
json.dump(R, open(P, "w"), indent=1, default=str)
print(json.dumps(X, default=str)[:3000])
