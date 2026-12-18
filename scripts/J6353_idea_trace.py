# J-6353: read-only. Follow 30 ideas born in the last 14 days (12 dream-born questions, 10 stands, 5 other questions,
# 3 settled T4 rows) through questions, thoughts, line stops, stands, consolidation and dreams by ids and memory_edges.
# Memory opened mode=ro; writes only the JSON named on the command line.
import collections, json, random, sqlite3, sys, time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "data"
db = sqlite3.connect(f"file:{(D / 'memory/nascence.db').as_posix()}?mode=ro", uri=True)


def jl(name):
    out = []
    for line in open(D / name, encoding="utf-8", errors="replace"):
        try:
            out.append(json.loads(line.strip().strip("\x00")))
        except ValueError:
            pass
    return out


Q = {}
for f in ("frontier_archive.json", "frontier.json"):
    for r in json.load(open(D / f, encoding="utf-8"))["questions"]:
        Q[r["id"]] = r
END = max(r["born"] for r in Q.values())
SINCE = END - 14 * 86400
new = [r for r in Q.values() if r["born"] >= SINCE]
ledger = jl("commitment_ledger.jsonl")
stands = [r for r in ledger if r.get("event") == "formed" and r.get("ts", 0) >= SINCE]
dreams = [r for r in jl("dream_log.jsonl") if r.get("ts", 0) >= SINCE]
rng = random.Random(6353)
eq = collections.defaultdict(list)                       # question id -> [(src_kind, src_id, type)]
for sk, si, dk, di, et in db.execute("select src_kind,src_id,dst_kind,dst_id,edge_type from memory_edges where dst_kind='question'"):
    eq[di].append((sk, si, et))


def edges_of(fid):
    return (db.execute("select dst_kind,dst_id,edge_type from memory_edges where src_kind='fragment' and src_id=?", (fid,)).fetchall(),
            db.execute("select src_kind,src_id,edge_type from memory_edges where dst_kind='fragment' and dst_id=?", (fid,)).fetchall())


def frag(fid):
    return db.execute("select origin,replay_count,content from memory_fragments where fragment_id=?", (fid,)).fetchone()


def downstream(fids):
    """What later used these fragments: by origin of the child, by edge type, replayed, dreamt."""
    used, replayed, children = collections.Counter(), 0, []
    for fid in fids:
        row = frag(fid)
        if row and row[1]:
            replayed += 1
        out, inn = edges_of(fid)
        for kind, i, et in inn:                          # something was made from / dreamt from this fragment
            if kind == "dream":
                used["dreamt"] += 1
            elif kind == "fragment":
                c = frag(i)
                if c:
                    used[c[0]] += 1
                    children.append((c[0], c[2]))
            else:
                used[kind] += 1
    return dict(used), replayed, children


rows = []
dreamq = [r for r in new if r.get("source") == "dream"]
others = [r for r in new if r.get("source") in ("asked", "curiosity", "claim", "consequence", "pursuit") and eq.get(r["id"])]
for r in rng.sample(dreamq, min(12, len(dreamq))) + rng.sample(others, 5):
    ln = r.get("line") or {}
    st = ln.get("stops") or {}
    fids = [i for k, i, _ in eq.get(r["id"], []) if k == "fragment"]
    used, replayed, _ = downstream(fids)
    rows.append({"kind": "question", "id": r["id"], "source": r.get("source"), "born": r["born"], "text": r["q"],
                 "asked_by": bool(r.get("asked_by")), "about": bool(r.get("about")), "status": r["status"],
                 "line": ln.get("state"), "grounds": (st.get("grounds") or {}).get("outcome"),
                 "judge": {k: (st.get("judge") or {}).get(k) for k in "abc"} if st.get("judge") else None,
                 "resolved_how": r.get("resolved_how"), "finding": bool(r.get("finding")),
                 "thought_fragments": len(fids), "fragment_edges": used, "replayed": replayed,
                 "edge_kinds": dict(collections.Counter(f"{k}:{e}" for k, _, e in eq.get(r["id"], [])))})
for r in rng.sample(stands, 10):
    later = [x for x in ledger if x.get("id") == r["id"] and x.get("ts", 0) > r["ts"]]
    # the thought the stand was read from: same cycle, else none
    cyc = str(r.get("cycle_id") or "")
    src = db.execute("select src_id,src_kind from memory_edges where dst_kind='cycle' and dst_id=? limit 5", (cyc,)).fetchall() if cyc else []
    rows.append({"kind": "stand", "id": r["id"], "born": r["ts"], "text": r["statement"], "cycle_id": bool(cyc),
                 "edges_to_cycle": len(src), "later_events": dict(collections.Counter(x["event"] for x in later)),
                 "edges_naming_stand": db.execute("select count(*) from memory_edges where src_id=? or dst_id=?", (r["id"], r["id"])).fetchone()[0],
                 "source_state": db.execute("select count(*) from source_state where id=?", (r["id"],)).fetchone()[0],
                 "creation_facts": db.execute("select count(*) from creation_facts where id=?", (r["id"],)).fetchone()[0]})
solid = [r for r in jl("logs/provisional_identity.jsonl") if r.get("event") == "solidify"]
recent = [r for r in solid if r.get("ts", 0) >= SINCE]
for r in recent[-3:]:
    rows.append({"kind": "t4", "born": r["ts"], "text": r.get("self_image"), "theme": r.get("theme"), "fields": sorted(r)})
dq_all = dreamq
summary = {
    "window": [time.strftime("%m-%d", time.localtime(SINCE)), time.strftime("%m-%d", time.localtime(END))],
    "questions_born": len(new), "stands_formed": len(stands), "dreams": len(dreams), "t4_solidified_in_window": len(recent), "t4_solidified_ever": len(solid),
    "dream_q": len(dq_all),
    "dream_q_line": dict(collections.Counter((r.get("line") or {}).get("state") for r in dq_all)),
    "dream_q_status": dict(collections.Counter(r["status"] for r in dq_all)),
    "dream_q_grounds": dict(collections.Counter(((r.get("line") or {}).get("stops") or {}).get("grounds", {}).get("outcome") for r in dq_all)),
    "dream_q_with_dream_id": sum(any(k == "dream" for k, _, _ in eq.get(r["id"], [])) or "dream_id" in (r.get("asked_by") or {}) for r in dq_all),
    "dream_q_with_thought_fragment": sum(any(k in ("fragment", "follow_return") for k, _, _ in eq.get(r["id"], [])) for r in dq_all),
}
json.dump({"summary": summary, "rows": rows, "dream_questions": [r["q"] for r in dq_all]}, open(sys.argv[1], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(summary))
for r in rows:
    print(json.dumps({k: v for k, v in r.items() if k not in ("born", "id", "text", "fields")}), "|", (r.get("text") or "")[:90])
