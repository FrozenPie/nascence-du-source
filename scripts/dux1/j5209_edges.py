"""J-5209 Part 2 step 1: stream the Part 1 volumes and keep only what the graph needs (rels, bracket members, SERVING flags).
Read-only on the folder. Usage: python j5209_edges.py VOLUMES_FOLDER OUT_PICKLE. Prints counts only."""
import json, os, pickle, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import journal as J

FOLDER, OUT = sys.argv[1], sys.argv[2]
rels = []                     # (id, t, from, to, by, volume, status)
members = collections.defaultdict(list)   # bracket id -> [member ids] in order
brackets = {}                 # bracket id -> by
serve = {}                    # line number -> (shadow, source)
ctx_ids = 0
for vol in J.volume_names(FOLDER):
    path = J.volume_path(FOLDER, vol)
    n = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.startswith('{"k":"rel"'):
                r = json.loads(line)
                rels.append((r["id"], r["t"].split("/")[0], r["from"], r["to"], r.get("by"), vol, r.get("status")))
            elif line.startswith('{"k":"member"'):
                r = json.loads(line)
                members[r["br"]].extend(r.get("add", []))
            elif line.startswith('{"k":"bracket"'):
                r = json.loads(line)
                brackets[r["id"]] = r.get("by")
            elif line.startswith('{"k":"block"') and vol == "serving":
                r = json.loads(line)
                if r.get("t") == "SERVING/1":
                    serve[r["id"]] = (bool(r.get("shadow")), (r.get("body") or {}).get("source"))
            n += 1
    print(vol, n, flush=True)
pickle.dump({"rels": rels, "members": dict(members), "brackets": brackets, "serve": serve}, open(OUT, "wb"), protocol=4)
cnt = collections.Counter((r[5], r[1]) for r in rels)
print("rels", len(rels), "brackets", len(brackets), "serve", len(serve))
print(sorted(cnt.items(), key=lambda x: -x[1])[:25])
