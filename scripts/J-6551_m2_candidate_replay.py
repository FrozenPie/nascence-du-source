"""J-6551 (D-1651): offline replay of the shadow candidate relational profile `relational_b`.

Read-only. No `core` package import (the candidate module is loaded by file path and is pure Python), no model
call, no write to any store. The database is opened mode=ro. Constants are parsed from the source files.

For every row of data/associative_recall_shadow.jsonl that carries `seeds` and `trail_ids`, the typed-edge
candidates are rebuilt with the same SQL as memory_edges.edge_aware_neighbors and passed through
core/m2_candidate_profile.extend_trail twice: once with the LIVE relational weights (a check on the replay itself,
compared with what the row logged) and once with relational_b.

The old rows log only the first 6 trail activations, so the tail of a full trail is unknown. Two bounds are run:
  low  = every unlogged trail item sits as high as it can (the 6th logged activation): fewest candidates win a slot
  high = every unlogged trail item sits on its floor (0.13, or 0.22 walled): most candidates win a slot
Rows written after J-6551 loads carry `trail_full` and need no bound.

usage: python scripts/J-6551_m2_candidate_replay.py <repo with data/> <out.json> [<code tree, default: this file's]
"""
import ast, collections, datetime, importlib.util, json, sqlite3, statistics, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
repo, outp = sys.argv[1], sys.argv[2]
code = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(__file__).resolve().parent.parent

spec = importlib.util.spec_from_file_location("m2_candidate_profile", str(code / "core" / "m2_candidate_profile.py"))
cp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cp)


def consts(path, names):
    tree = ast.parse(open(path, encoding="utf-8").read())
    got = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id in names:
                got[node.targets[0].id] = ast.literal_eval(node.value)
    assert not set(names) - set(got), set(names) - set(got)
    return got


ME = consts(code / "core" / "memory_edges.py", ["MODE_EDGE_WEIGHTS", "_DEFAULT_EDGE_WEIGHT", "_DIRECT_FRAGMENT_TYPES",
                                                "_PROJECT_THROUGH", "EDGE_FLAGS_SKIP"])
AR = consts(code / "core" / "associative_recall.py", ["HOP_DECAY", "ACT_THRESHOLD", "COLD_THRESHOLD", "NEIGHBORS_PER",
                                                      "CEILING", "MAX_PER_ORIGIN"])
DEF, DIRECT, PROJ = ME["_DEFAULT_EDGE_WEIGHT"], ME["_DIRECT_FRAGMENT_TYPES"], ME["_PROJECT_THROUGH"]
LIVE = ME["MODE_EDGE_WEIGHTS"]["relational"]
PROFILES = {"live_relational": LIVE, cp.PROFILE_NAME: cp.RELATIONAL_B}
differs = sorted(k for k in set(LIVE) | set(cp.RELATIONAL_B) if LIVE.get(k) != cp.RELATIONAL_B.get(k))
assert differs == sorted(cp.CHANGED_TYPES), differs

conn = sqlite3.connect("file:" + repo + "/data/memory/nascence.db?mode=ro", uri=True, timeout=30)
conn.row_factory = sqlite3.Row
flagged = set()
if ME["EDGE_FLAGS_SKIP"] and conn.execute("SELECT 1 FROM sqlite_master WHERE name='memory_edge_flags'").fetchone():
    flagged = {r[0] for r in conn.execute("SELECT edge_id FROM memory_edge_flags")}

cols = {r[1] for r in conn.execute("PRAGMA table_info(memory_fragments)")}
META = {}
for r in conn.execute("SELECT fragment_id, cold, chapter_id, origin, layer, (embedding IS NOT NULL) AS has_emb"
                      + (", temp" if "temp" in cols else "") + " FROM memory_fragments"):
    in_matrix = bool(r["has_emb"]) and r["origin"] != "system_note" and r["layer"] != "dormant" and \
        (("temp" not in cols) or r["temp"] != "hidden")
    if in_matrix:
        META[r["fragment_id"]] = (bool(r["cold"]) or r["chapter_id"] is not None, r["origin"])
meta = META.get

sib_cache = {}


def raw_neighbors(ids):
    ids = list(dict.fromkeys(ids)); s = set(ids); out = []
    ph = ",".join("?" * len(ids)); dph = ",".join("?" * len(DIRECT))
    for r in conn.execute(
            f"SELECT edge_id, src_id, dst_id, edge_type, weight FROM memory_edges WHERE edge_type IN ({dph}) "
            f"AND src_kind='fragment' AND dst_kind='fragment' AND (src_id IN ({ph}) OR dst_id IN ({ph}))",
            (*DIRECT, *ids, *ids)):
        if r["edge_id"] in flagged:
            continue
        other = r["dst_id"] if r["src_id"] in s else (r["src_id"] if r["dst_id"] in s else None)
        if other is None or other in s:
            continue
        out.append((other, r["edge_type"], float(r["weight"] or 1.0), ""))
    for et, (fc, hk) in PROJ.items():
        hc = "dst" if fc == "src" else "src"
        for h in conn.execute(
                f"SELECT DISTINCT {hc}_id AS hub FROM memory_edges WHERE edge_type=? AND {fc}_id IN ({ph}) "
                f"AND {fc}_kind='fragment' AND {hc}_kind=?", (et, *ids, hk)).fetchall():
            key = (et, h["hub"])
            if key not in sib_cache:
                sib_cache[key] = [x["fid"] for x in conn.execute(
                    f"SELECT {fc}_id AS fid FROM memory_edges WHERE edge_type=? AND {hc}_id=? AND {fc}_kind='fragment'",
                    (et, h["hub"]))]
            out.extend((fid, et, 1.0, h["hub"]) for fid in sib_cache[key] if fid not in s)
    return out


def base_trail(d, bound):
    """The greedy trail as dicts. Exact when the row has trail_full; else the tail is set by `bound`."""
    tids, full, top = d["trail_ids"], d.get("trail_full"), d.get("top") or []
    out = []
    for i, fid in enumerate(tids):
        m = meta(fid)
        if full and i < len(full):
            o, a, w = full[i][0], full[i][1], full[i][2] == "W"
        elif i < len(top):
            o, a, w = top[i][0], top[i][1], top[i][2] == "W"
        else:
            w = bool(m[0]) if m else False
            o = m[1] if m else "lived"
            floor = AR["COLD_THRESHOLD"] if w else AR["ACT_THRESHOLD"]
            a = top[-1][1] if (bound == "low" and top) else min(floor, top[-1][1] if top else floor)
        out.append({"fragment_id": fid, "activation": a, "origin": o, "walled": w})
    return out


rows, n_lines, n_exact = [], 0, 0
with open(repo + "/data/associative_recall_shadow.jsonl", encoding="utf-8") as f:
    for line in f:
        n_lines += 1
        try:
            d = json.loads(line)
        except Exception:
            continue
        if "m2_edge_aware" in d and d.get("trail_ids") and d.get("seeds"):
            rows.append(d)
            n_exact += 1 if d.get("trail_full") else 0

C = collections.Counter
res = {p: {b: {"rows_with_new": 0, "new_ids": 0, "by_type": C(), "rows_by_type": C(), "passed_floor_by_type": C(),
               "rows_passed_floor_by_type": C(), "rows_new_where_logged_live_had_none": 0,
               "new_ids_not_in_logged_live_trail": 0, "walled_new": 0}
           for b in ("low", "high")} for p in PROFILES}
check = {b: {"rows_logged_new": 0, "rows_replay_new": 0, "rows_both": 0, "ids_logged": 0, "ids_replay": 0,
             "ids_both": 0} for b in ("low", "high")}
stored_crd, full_trail_rows = [], 0

for d in rows:
    tids = d["trail_ids"]
    raw = raw_neighbors(tids)
    stored_crd.extend(sw for _f, et, sw, _v in raw if et == "co_recalled_developing")
    full_trail_rows += 1 if len(tids) >= AR["CEILING"] else 0
    limit = AR["NEIGHBORS_PER"] * max(len(tids), 1)
    logged_live_trail = set((d.get("mode_trail_ids") or {}).get("relational") or [])
    logged_new = set(logged_live_trail) - set(tids)
    for b in ("low", "high"):
        base = base_trail(d, b)
        peak = max(t["activation"] for t in base)
        for p, wt in PROFILES.items():
            cands = cp.weigh(raw, wt, DEF)
            out, reached = cp.extend_trail(base, cands, peak=peak, limit=limit, hop_decay=AR["HOP_DECAY"],
                                           act_thr=AR["ACT_THRESHOLD"], cold_thr=AR["COLD_THRESHOLD"],
                                           max_per_origin=AR["MAX_PER_ORIGIN"], ceiling=AR["CEILING"], meta=meta)
            new = [t for t in out if t["fragment_id"] not in set(tids)]
            R = res[p][b]
            pf = C(et for fid, et in reached.items() if fid not in set(tids))
            for et, n in pf.items():
                R["passed_floor_by_type"][et] += n
                R["rows_passed_floor_by_type"][et] += 1
            if new:
                R["rows_with_new"] += 1
                R["new_ids"] += len(new)
                R["walled_new"] += sum(1 for t in new if t["walled"])
                types = C(reached.get(t["fragment_id"], "?") for t in new)
                R["by_type"].update(types)
                for et in types:
                    R["rows_by_type"][et] += 1
                R["new_ids_not_in_logged_live_trail"] += sum(1 for t in new if t["fragment_id"] not in logged_live_trail)
                if not logged_new:
                    R["rows_new_where_logged_live_had_none"] += 1
            if p == "live_relational":
                rn = {t["fragment_id"] for t in new}
                K = check[b]
                K["rows_logged_new"] += 1 if logged_new else 0
                K["rows_replay_new"] += 1 if rn else 0
                K["rows_both"] += 1 if (rn and logged_new) else 0
                K["ids_logged"] += len(logged_new); K["ids_replay"] += len(rn); K["ids_both"] += len(rn & logged_new)

for p in res:
    for b in res[p]:
        for k, v in res[p][b].items():
            if isinstance(v, C):
                res[p][b][k] = dict(v.most_common())
summary = {
    "rows": len(rows), "log_lines": n_lines, "rows_with_trail_full": n_exact, "rows_trail_already_full": full_trail_rows,
    "first": datetime.datetime.fromtimestamp(rows[0]["ts"]).isoformat() if rows else None,
    "last": datetime.datetime.fromtimestamp(rows[-1]["ts"]).isoformat() if rows else None,
    "changed_types": differs, "relational_b": cp.RELATIONAL_B, "flagged_edges_skipped": len(flagged),
    "co_recalled_developing_stored_weight_offered": (
        {"n": len(stored_crd), "min": min(stored_crd), "median": round(statistics.median(stored_crd), 4),
         "max": max(stored_crd)} if stored_crd else None),
    "replay_check_live_relational_vs_logged": check, "profiles": res,
}
json.dump(summary, open(outp, "w", encoding="utf-8"), indent=1)
print(json.dumps(summary, indent=1))
