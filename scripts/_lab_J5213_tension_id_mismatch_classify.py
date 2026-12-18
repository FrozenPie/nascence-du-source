import sys, json, re, sqlite3, collections
sys.path.insert(0, r"C:\Nascence\scripts")
import numpy as np
import j3048_tension_gold_build as b
conn = sqlite3.connect(b.DB_URI, uri=True)
tens = b.load_tensions()
byid = {t["id"]: t for t in tens}
rows, ts = b.load_light(conn)
pairs, stats = b.build_refuted(conn, tens, rows, ts)
att = b._jl(b.LIVE / "tension_judge_attempts.jsonl")
def norm(s): return re.sub(r"\s+", " ", (s or "")).strip()[:40]
W = 1794040896 - 1
inwin = [p for p in pairs if p["ts"] >= W]
print("pairs total", len(pairs), "in-window", len(inwin), dict(stats))
cat = collections.Counter(); detail = []
for p in inwin:
    cands = [a for a in att if abs(a["ts"] - p["ts"]) <= 120 and norm(a["thought"]) == norm(p["thought"])]
    if not cands:
        cat["no_attempt_row"] += 1; continue
    a = min(cands, key=lambda a: abs(a["ts"] - p["ts"]))
    if a["tension_id"] == p["tension_id"]:
        cat["match"] += 1; continue
    jt = byid.get(p["tension_id"]); at = byid.get(a["tension_id"])
    l_join = p["label"][:40]; l_att = (a["label"] or "")[:40]
    if l_join == l_att: c = "label40_collision (same label[:40], different id)"
    elif at is None: c = "attempt_id_not_in_archive_or_live (id change/merge)"
    else:
        c = "different_label_same_event"
        ev = None
    # drift check: sim of event to attempts tension centroid now
    evrow = next((r for r in rows if r[0] == p["event_id"]), None)
    ev_vec = b.vec(evrow[4]) if evrow else None
    simA = float(np.dot(ev_vec, np.array(at["centroid"], dtype=np.float32))) if (at and ev_vec is not None and at.get("centroid") and len(at["centroid"])==384) else None
    cat[c] += 1
    detail.append((c, l_join, l_att, a.get("sim"), simA, p["sim"], p["panel"].get("verdict"), a["verdict"]))
print(dict(cat))
sub = collections.Counter()
for d in detail:
    c, lj, la, sa, sA, sj, pv, av = d
    k = c
    if sA is None: k += " | simA none"
    elif sA < b.JOIN_SIM_FLOOR: k += " | simA<floor(drift)"
    else: k += " | simA>=floor"
    sub[k] += 1
for k, v in sub.items(): print(v, k)
print("sample different_label:")
for d in [d for d in detail if d[0].startswith("different")][:8]: print(d)
print("attempt sim vs join sim (mismatch only): att median", np.median([d[3] for d in detail if d[3] is not None]) if detail else None, "join median", np.median([d[5] for d in detail]) if detail else None)
print("attempts rows total", len(att), "tensions", len(tens))
print("---- ambiguity by candidate count")
by_label = collections.defaultdict(list)
for t in tens:
    if t.get("label") and t.get("centroid") and len(t["centroid"]) == 384: by_label[t["label"][:40]].append(t)
tab = collections.defaultdict(collections.Counter)
for p in inwin:
    cands = [a for a in att if abs(a["ts"] - p["ts"]) <= 120 and norm(a["thought"]) == norm(p["thought"])]
    if not cands: continue
    a = min(cands, key=lambda a: abs(a["ts"] - p["ts"]))
    evrow = next(r for r in rows if r[0] == p["event_id"]); ev = b.vec(evrow[4])
    n = 0
    for t in by_label[p["label"][:40]]:
        s = float(np.dot(ev, np.array(t["centroid"], dtype=np.float32)))
        if s >= b.JOIN_SIM_FLOOR and b.passes_gate(evrow[3], b.about_of(evrow[2]), t["label"]): n += 1
    tab["cand=%s" % (n if n < 3 else "3+")]["match" if a["tension_id"] == p["tension_id"] else "mismatch"] += 1
    tab["verdict=%s" % p["panel"].get("verdict")]["match" if a["tension_id"] == p["tension_id"] else "mismatch"] += 1
    tab["group_size=%d" % min(len(by_label[p["label"][:40]]), 5)]["match" if a["tension_id"] == p["tension_id"] else "mismatch"] += 1
for k in sorted(tab): print(k, dict(tab[k]))
print("att tension ids in live subconscious state vs archive:", sum(1 for d in inwin if False))
st = json.load(open(b.LIVE / "subconscious_state.json", encoding="utf-8")).get("tensions", [])
live_ids = {t["id"] for t in st}
mm = [(p, min([a for a in att if abs(a["ts"]-p["ts"])<=120 and norm(a["thought"])==norm(p["thought"])], key=lambda a: abs(a["ts"]-p["ts"]))) for p in inwin]
mm = [(p,a) for p,a in mm if a["tension_id"]!=p["tension_id"]]
print("mismatch: join id live/archived:", collections.Counter(("live" if p["tension_id"] in live_ids else "archive") for p,a in mm), "att id:", collections.Counter(("live" if a["tension_id"] in live_ids else "archive") for p,a in mm))
print("att tension resolved flag:", collections.Counter(bool(byid[a["tension_id"]].get("resolved")) for p,a in mm if a["tension_id"] in byid))
print("---- att id fate")
c2 = collections.Counter()
for p,a in mm:
    at = byid.get(a["tension_id"])
    if at is None: c2["att id absent from archive+live"] += 1
    elif not (at.get("centroid") and len(at["centroid"])==384): c2["att tension present, centroid missing/wrong len"] += 1
    else: c2["att tension present with centroid"] += 1
print(dict(c2))
ex = [(p["label"][:40], a["tension_id"][:8], p["tension_id"][:8], p["count"]) for p,a in mm if byid.get(a["tension_id"]) is None][:5]
print(ex)
print("dup ids in tens:", len(tens)-len(byid))
print("---- label of att tension now vs in attempts row")
c3 = collections.Counter(); ex=[]
for p,a in mm:
    at = byid[a["tension_id"]]
    same_now = (at["label"][:40] == p["label"][:40])
    row_eq_now = (at["label"] == a["label"])
    c3[("att_tension_current_label40_equals_ruling_label40=%s" % same_now, "attempt_row_label_equals_tension_current=%s" % row_eq_now)] += 1
    if not same_now and len(ex)<4: ex.append((a["label"][:60], at["label"][:60], p["label"][:60]))
for k,v in c3.items(): print(v,k)
for e in ex: print(e)
print("---- all attempts rows: attempt label vs stored tension label")
c4=collections.Counter()
for a in att:
    t=byid.get(a["tension_id"])
    if t is None: c4["id absent"]+=1
    else: c4["label equal" if t["label"]==a["label"] else "label differs"]+=1
print(dict(c4))
mid={p["tension_id"] for p in inwin}
print("in-window join pairs: matched ones, label equal?", sum(1 for p in inwin if byid[p["tension_id"]]["label"]==p["label"]), "(always true by construction of join)")
