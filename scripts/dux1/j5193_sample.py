"""J-5193 step 1: pick the relationship sample from the SOURCE stores by the rule in docs/lab/J-5193_data/sample_rule.json. Read-only. Usage: j5193_sample.py DBCOPY_DIR"""
import collections, json, os, random, sqlite3, sys
D = "docs/lab/J-5193_data"; SRC = sys.argv[1]
rule = json.load(open(D + "/sample_rule.json")); SEED = rule["seed"]
pin = set(json.load(open("docs/lab/dux1_phase0/sample_pin.json"))["fragment_ids"])
world = json.load(open(os.path.join(SRC, "world_substrate.json"), encoding="utf-8"))
db = sqlite3.connect("file:%s?mode=ro" % os.path.join(SRC, "nascence.db").replace("\\", "/"), uri=True)

def pick(groups, fam_ix, n=10):
    """groups: {gid: [member,...]} ; round-robin one pair per group per pass."""
    rng = random.Random(SEED + fam_ix)
    g = {k: sorted(set(v)) for k, v in groups.items() if len(set(v)) >= 2}
    keys = sorted(g); rng.shuffle(keys)
    left = {k: [(a, b) for i, a in enumerate(g[k]) for b in g[k][i + 1:]] for k in keys}
    out = []
    while len(out) < n and any(left.values()):
        for k in keys:
            if left[k] and len(out) < n:
                out.append((k, left[k].pop(rng.randrange(len(left[k])))))
    return out, len(g), sum(len(v) for v in g.values())

res = {"seed": SEED, "families": {}}
# ---- world families
obs_pos = collections.defaultdict(list)       # observation_id -> [(oid, n)]
hyp_pos = {}
supp = collections.defaultdict(list); sup_pairs = []; obj_obs = {}
for oid, obj in world.items():
    obj_obs[oid] = [("%s/%d" % (oid, n), ob.get("observation_id")) for n, ob in enumerate(obj.get("observations", []))]
    for n, ob in enumerate(obj.get("observations", [])): obs_pos[ob.get("observation_id")].append((oid, n))
    for n, inf in enumerate(obj.get("inferences", [])):
        hyp_pos[inf["inference_id"]] = (oid, n)
        for so in inf.get("supporting_observations", []) or []: supp[inf["inference_id"]].append(str(so))
        if inf.get("superseded_by"): sup_pairs.append((inf["superseded_by"], inf["inference_id"]))
# H: group = hyp, members = observation ids; pair (hyp, obs) -> need hyp+obs, so treat each (hyp,obs) as its own member of group hyp, pair them to a singleton
rng = random.Random(SEED + 0)
hp = [(h, o) for h in sorted(supp) for o in sorted(set(supp[h]))]
byh = collections.defaultdict(list)
for h, o in hp: byh[h].append(o)
keys = sorted(byh); rng.shuffle(keys); left = {k: list(byh[k]) for k in keys}; H = []
while len(H) < 10 and any(left.values()):
    for k in keys:
        if left[k] and len(H) < 10: H.append({"group": k, "q": "hyp:" + k, "a": "obs:" + left[k].pop(rng.randrange(len(left[k])))})
res["families"]["H"] = {"universe": len(hp), "groups": len(byh), "pairs": H}
# OB: observations of the same object, pair identified by (oid, position) so duplicate observation_ids stay distinct
ob_groups = {oid: [p for p, _ in v] for oid, v in obj_obs.items() if len(v) >= 2}
pairs, ng, nm = pick(ob_groups, 1)
OB = [{"group": g, "q_pos": a, "a_pos": b, "q_oid": obj_obs[g][int(a.split("/")[-1])][1], "a_oid": obj_obs[g][int(b.split("/")[-1])][1]} for g, (a, b) in pairs]
res["families"]["OB"] = {"groups": ng, "members": nm, "pairs": OB}
# SU: direct then transitive
comp = collections.defaultdict(set); adj = collections.defaultdict(set)
for new, old in sup_pairs: adj[new].add(old); adj[old].add(new)
seen = set(); chains = {}
for h in sorted(adj):
    if h in seen: continue
    st = [h]; c = set()
    while st:
        x = st.pop()
        if x in c: continue
        c.add(x); st += list(adj[x])
    seen |= c; chains[min(c)] = sorted(c)
direct = [{"group": "direct", "q": "hyp:" + n, "a": "hyp:" + o, "kind": "direct"} for n, o in sorted(sup_pairs)]
dset = {(d["q"], d["a"]) for d in direct}; trans = []
for k, mem in chains.items():
    for i, a in enumerate(mem):
        for b in mem[i + 1:]:
            if ("hyp:" + a, "hyp:" + b) not in dset and ("hyp:" + b, "hyp:" + a) not in dset: trans.append({"group": k, "q": "hyp:" + a, "a": "hyp:" + b, "kind": "transitive"})
random.Random(SEED + 5).shuffle(trans)
res["families"]["SU"] = {"direct_total": len(direct), "transitive_total": len(trans), "pairs": (direct + trans)[:10]}
# ---- DB families
def groups_for(etypes, src_kind=None, dst_kind=None, hub="dst"):
    q = "SELECT edge_id,src_kind,src_id,dst_kind,dst_id,edge_type FROM memory_edges WHERE edge_type IN (%s)" % ",".join("?" * len(etypes))
    g = collections.defaultdict(list); allpairs = 0; edges = collections.defaultdict(list)
    for eid, sk, si, dk, di, et in db.execute(q, etypes):
        if hub == "dst" and sk == "fragment" and dk == src_kind and si in pin: g[di].append(si); edges[(di, si)].append((eid, et))
        if hub == "src" and sk == src_kind and dk == "fragment" and di in pin: g[si].append(di); edges[(si, di)].append((eid, et))
    return g, edges
for fam, ix, ets, hk, hubside in (("DP", 2, ["part_of"], "dream", "dst"), ("DR", 3, ["dreamt_from"], "dream", "src"), ("CT", 4, ["correspondence_with", "wrote_to", "received_from"], "person", "dst")):
    g, edges = groups_for(ets, hk if hubside == "src" else None, None, hubside) if False else (None, None)
    gg = collections.defaultdict(list); ed = collections.defaultdict(list); out_of_pin = 0
    for eid, sk, si, dk, di, et in db.execute("SELECT edge_id,src_kind,src_id,dst_kind,dst_id,edge_type FROM memory_edges WHERE edge_type IN (%s)" % ",".join("?" * len(ets)), ets):
        if hubside == "dst" and sk == "fragment" and dk == hk: hub, fr = di, si
        elif hubside == "src" and sk == hk and dk == "fragment": hub, fr = si, di
        else: continue
        if fr in pin: gg[hub].append(fr); ed[(hub, fr)].append([eid, et])
        else: out_of_pin += 1
    pairs, ng, nm = pick(gg, ix)
    res["families"][fam] = {"groups_in_pin": ng, "members_in_pin": nm, "edges_out_of_pin": out_of_pin,
                            "pairs": [{"group": h, "q": "frag:" + a, "a": "frag:" + b, "q_edges": ed[(h, a)], "a_edges": ed[(h, b)]} for h, (a, b) in pairs]}
json.dump(res, open(D + "/sample.json", "w"), indent=1)
print({f: (len(v["pairs"]), {k: x for k, x in v.items() if k != "pairs"}) for f, v in res["families"].items()})
