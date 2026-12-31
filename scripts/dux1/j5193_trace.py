"""J-5193 step 2: trace each sampled relationship: source -> conversion (.dux1) -> projection -> route. Read-only. Usage: j5193_trace.py DBCOPY_DIR"""
import collections, json, os, sqlite3, sys
sys.path.insert(0, os.path.dirname(__file__))
from j5178_common import Corpus
from j5193_common import Graph, Routes, FAM_DROP
D = "docs/lab/J-5193_data"; VOL = "docs/lab/dux1_phase0/volumes"; SRC = sys.argv[1]
sm = json.load(open(D + "/sample.json"))["families"]
world = json.load(open(os.path.join(SRC, "world_substrate.json"), encoding="utf-8"))
db = sqlite3.connect("file:%s?mode=ro" % os.path.join(SRC, "nascence.db").replace("\\", "/"), uri=True)
dl = {}
for l in open("data/dream_log.jsonl", encoding="utf-8"):
    try: r = json.loads(l)
    except Exception: continue
    if r.get("dream_id"): dl[r["dream_id"]] = r
dux = {}
for fn in sorted(f for f in os.listdir(VOL) if f.endswith(".dux1")):
    for line in open(os.path.join(VOL, fn), encoding="utf-8"):
        if line.startswith("{"):
            r = json.loads(line)
            if "id" in r: dux[r["id"]] = {"k": r.get("k"), "t": r.get("t"), "from": r.get("from"), "to": r.get("to"), "vis": r.get("visibility"), "status": r.get("status"), "by": r.get("by")}
pj = sqlite3.connect("file:%s?mode=ro" % (VOL + "/projection.sqlite"), uri=True)
pedges = collections.defaultdict(list)
for s, d, rid, t, vis, st, by in pj.execute("SELECT src,dst,rel_id,t,vis,status,by FROM edge"):
    pedges[(s, d)].append((rid, t, vis, by)); pedges[(d, s)].append((rid, t, vis, by))
cur = {r[0] for r in pj.execute("SELECT id FROM rec WHERE current=1")}
c = Corpus(VOL); R = Routes(c); GF = Graph(c.edges)
GH = {f: Graph(c.edges, FAM_DROP[f]) for f in ("H", "OB", "SU", "DP", "DR", "CT")}
obs_ids = {}; obs_count = collections.Counter(); hyp_src = {}
for oid, obj in world.items():
    used = {}
    for n, ob in enumerate(obj.get("observations", [])):
        base = "obs:" + str(ob.get("observation_id")); used[base] = used.get(base, 0) + 1
        obs_ids[(oid, n)] = base if used[base] == 1 else "%s~%d" % (base, used[base]); obs_count[base] += 1
    for inf in obj.get("inferences", []): hyp_src["hyp:" + inf["inference_id"]] = (oid, inf)
fragrow = lambda fid: db.execute("SELECT encounter_id,source_id,origin FROM memory_fragments WHERE fragment_id=?", (fid,)).fetchone()
ET = {"part_of": "PART_OF/1", "dreamt_from": "DREAMT_FROM/1", "correspondence_with": "CORRESPONDENCE_WITH/1", "wrote_to": "WROTE_TO/1", "received_from": "RECEIVED_FROM/1"}


def leg_check(src, dst, rid, t):
    r = dux.get(rid); conv = bool(r and r["k"] == "rel" and r["t"] == t and r["from"] == src and r["to"] == dst)
    pr = [x for x in pedges.get((src, dst), []) if x[0] == rid]
    return {"rel": rid, "conv": conv, "conv_vis": r and r["vis"], "proj": bool(pr), "proj_vis": pr[0][2] if pr else None}


rows = []
for fam in ("H", "OB", "SU", "DP", "DR", "CT"):
    for p in sm[fam]["pairs"]:
        o = {"fam": fam, "group": p["group"], "s0": [], "s1": [], "s2": [], "notes": []}
        legs = []
        if fam == "H":
            q, a = p["q"], p["a"]
            if obs_count[a] != 1: o["s0"].append("observation id %s occurs %d times in source (identity ambiguous)" % (a, obs_count[a]))
            legs.append(leg_check(a, q, "rel:supports:%s:%s" % (a[4:], q[4:]), "SUPPORTS/1"))
        elif fam == "OB":
            qn, an = int(p["q_pos"].split("/")[-1]), int(p["a_pos"].split("/")[-1]); q, a = obs_ids[(p["group"], qn)], obs_ids[(p["group"], an)]
            for x in (q, a):
                if obs_count[x.split("~")[0]] != 1: o["s0"].append("observation id %s occurs %d times in source" % (x.split("~")[0], obs_count[x.split("~")[0]]))
            for x in (q, a): legs.append(leg_check(x, "obj:" + p["group"], "rel:observation_of:" + x[4:], "OBSERVATION_OF/1"))
        elif fam == "SU":
            q, a = p["q"], p["a"]
            if p["kind"] == "transitive":
                o["s0"].append("relation is derived by following the chain, not stored as one source edge")
                legs.append({"rel": "chain", "conv": True, "proj": True})
                o["notes"].append("transitive: legs are the direct links along the chain; derived rel:chain record checked below")
                ch = [v for k, v in dux.items() if k.startswith("rel:chain:supersedes:")]
                if any({v["from"], v["to"]} == {q, a} for v in ch): o["notes"].append("a derived chain record covers exactly this pair (lab visibility, status candidate)")
                else: o["s1"].append("pair has no record of its own in DuX1: only reachable by following several stored SUPERSEDES records (the one derived chain record covers head to tail only)")
            else:
                L = leg_check(q, a, "rel:supersedes:%s:%s" % (q[4:], a[4:]), "SUPERSEDES/1"); legs.append(L)
        else:
            q, a = p["q"], p["a"]; hub = ("dream:" if fam != "CT" else "person:") + p["group"]
            for fr, es in ((q, p["q_edges"]), (a, p["a_edges"])):
                for eid, et in es: legs.append(leg_check(hub if fam == "DR" else fr, fr if fam == "DR" else hub, "edge:%d" % eid, ET[et]))
            if fam in ("DP", "DR"):
                if p["group"] not in dl: o["s0"].append("dream id %s has no row in data/dream_log.jsonl (dream entity absent from source)" % p["group"])
                else:
                    row = dl[p["group"]]; o["notes"].append("dream_log row: scenes=%s detail=%s material_sources=%s" % (row.get("scenes"), bool(row.get("scenes_detail")), bool(row.get("material_sources"))))
                hb = dux.get(hub); o["hub_t"] = hb and hb["t"]
                if hb and hb["t"] == "EXTERNAL/1": o["s1"].append("dream %s converted as an id-only stub; the dream_log row (scenes, narrative, material_sources) is not in DuX1" % p["group"])
            if fam == "DP":
                br = "br:part_of:dream:" + p["group"]
                o["bracket"] = {"rec": br in dux, "mem_q": any(x[1] == "MEMBER_OF" for x in pedges.get((q, br), [])), "mem_a": any(x[1] == "MEMBER_OF" for x in pedges.get((a, br), []))}
                b = o["bracket"]
                if not (b["rec"] and b["mem_q"] and b["mem_a"]): o["s1"].append("dream bracket / MEMBER_OF missing: %s" % b)
            if fam == "CT":
                for fr in (q, a):
                    er = fragrow(fr[5:])
                    if er and er[0] is None and er[1] is None: o["s0"].append("fragment %s has no exchange id (encounter_id, source_id null); the stored link is to the person only" % fr[5:]); break
        o["q"], o["a"], o["legs"] = q, a, legs
        for e in (q, a):
            if e not in dux: o["s1"].append("endpoint record %s not in .dux1" % e)
            elif e not in cur: o["s2"].append("endpoint %s not current in projection rec" % e)
        for L in legs:
            if L["conv"] is False: o["s1"].append("leg %s missing or wrong endpoints/type in .dux1" % L["rel"])
            if L["proj"] is False: o["s2"].append("leg %s not in projection edge table" % L["rel"])
        ct = c.typ.get(a)
        if ct is None or q not in c.typ:
            o["route"] = {"note": "endpoint not in corpus"}
        else:
            full, dif, br, dp = R.D(GF, q, ct); rk = {i: n + 1 for n, (i, _) in enumerate(full)}
            hold, hdif, hbr, hdp = R.D(GH[fam], q, ct); hk = {i: n + 1 for n, (i, _) in enumerate(hold)}
            tim = R.time(q, ct); tk = {i: n + 1 for n, (i, _) in enumerate(tim)}
            dk = {i: n + 1 for n, (i, _) in enumerate(dif)}; bk = {i: n + 1 for n, (i, _) in enumerate(br)}
            o["route"] = {"n_cand_type": sum(1 for x in c.ids if c.typ[x] == ct), "rank_D_full": rk.get(a), "rank_D_hold": hk.get(a), "rank_time": tk.get(a),
                          "rank_diffusion": dk.get(a), "rank_bridge": bk.get(a), "top10_full": rk.get(a, 99999) <= 10, "top10_hold": hk.get(a, 99999) <= 10,
                          "path_full": R.path(GF, a, dp), "q_in_graph": q in GF.ix, "q_degree_full": int(GF.deg[GF.ix[q]]) if q in GF.ix else 0}
        rows.append(o)
json.dump(rows, open(D + "/trace.json", "w"), indent=1)
S = {}
for fam in ("H", "OB", "SU", "DP", "DR", "CT"):
    rs = [r for r in rows if r["fam"] == fam]; s = {"n": len(rs)}
    s["S0_break"] = sum(1 for r in rs if r["s0"]); s["S1_break"] = sum(1 for r in rs if r["s1"]); s["S2_break"] = sum(1 for r in rs if r["s2"])
    s["S3_not_top10_full"] = sum(1 for r in rs if not r["route"].get("top10_full")); s["S3_top10_hold"] = sum(1 for r in rs if r["route"].get("top10_hold"))
    s["S3_used_by_edge"] = sum(1 for r in rs if r["route"].get("top10_full") and not r["route"].get("top10_hold"))
    s["S3_unreachable_by_graph"] = sum(1 for r in rs if r["route"].get("rank_diffusion") is None and r["route"].get("rank_bridge") is None)
    fb = collections.Counter()
    for r in rs: fb["S0" if r["s0"] else "S1" if r["s1"] else "S2" if r["s2"] else "S3" if not r["route"].get("top10_full") else "ok"] += 1
    s["first_break"] = dict(fb); S[fam] = s
json.dump(S, open(D + "/trace_summary.json", "w"), indent=1)
for f, s in S.items(): print(f, s)
