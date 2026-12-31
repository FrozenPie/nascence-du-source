"""J-5236 (F-6121): offline join of judge_panel_log 'resolves' rulings to a tension WITHOUT the stored label.
Key = sharpened label (latest critic correction among member events, as core/tension_ledger.score_tension shows it),
[:40], matching the panel-log context. Read-only: sqlite ro/immutable, live jsonl read only. No model calls."""
import sys, re, json, sqlite3, collections
sys.path.insert(0, r"C:\Nascence\scripts")
import numpy as np
import j3048_tension_gold_build as b

def sharpened(conn, t, cache, at=None):
    ids = t.get("member_event_ids") or []
    if not ids: return None
    best = None
    for i in range(0, len(ids), 500):
        ch = ids[i:i+500]
        for eid, corr, ts in conn.execute("select event_id,corrections,timestamp from shadow_events where event_id in (%s)" % ",".join("?"*len(ch)), ch):
            try: c = json.loads(corr or "[]")
            except Exception: c = []
            if c and (at is None or ts <= at) and (best is None or ts > best[1]): best = (c, ts)
    if best and best[0]:
        return str(best[0][0]).strip().rstrip(".")
    return None

def _events(conn, t):
    ids = t.get("member_event_ids") or []; out = []
    for i in range(0, len(ids), 500):
        ch = ids[i:i+500]
        for corr, in conn.execute("select corrections from shadow_events where event_id in (%s)" % ",".join("?"*len(ch)), ch):
            try: c = json.loads(corr or "[]")
            except Exception: c = []
            if c: out.append(str(c[0]).strip().rstrip("."))
    return out + [t.get("label") or ""]

def build_refuted_v2(conn, tensions, rows, ts):
    pl = [r for r in b._jl(b.LIVE / "judge_panel_log.jsonl") if r.get("key") == "resolves"]
    idx = collections.defaultdict(list)
    for t in tensions:
        if not (t.get("centroid") and len(t["centroid"]) == 384): continue
        for e in _events(conn, t):
            lab = e[:40]
            if t not in idx[lab]: idx[lab].append(t)
    st = collections.Counter(); out = []
    for p in pl:
        ctx = p.get("context") or ""
        l40 = ctx[len("tension:"):] if ctx.startswith("tension:") else ""
        i = int(np.searchsorted(ts, p["ts"], side="right")) - 1
        if i < 0 or p["ts"] - ts[i] > b.JOIN_WINDOW: st["no_event"] += 1; continue
        ev = rows[i]; v = b.vec(ev[4]); best = None
        for t in idx.get(l40, []):
            if v is None: break
            sim = float(np.dot(v, np.array(t["centroid"], dtype=np.float32)))
            if sim >= b.JOIN_SIM_FLOOR and b.passes_gate(ev[3], b.about_of(ev[2]), t["label"]) and (best is None or sim > best[0]): best = (sim, t)
        if best is None: st["gate_fail"] += 1; continue
        st["joined"] += 1; out.append({"ts": p["ts"], "tension_id": best[1]["id"], "thought": ev[3] or "", "sim": best[0], "ncand": len(idx.get(l40, []))})
    st["rulings"] = len(pl)
    return out, st

if __name__ == "__main__":
    conn = sqlite3.connect(b.DB_URI, uri=True)
    tens = b.load_tensions(); rows, ts = b.load_light(conn)
    old, ost = b.build_refuted(conn, tens, rows, ts)
    new, nst = build_refuted_v2(conn, tens, rows, ts)
    att = b._jl(b.LIVE / "tension_judge_attempts.jsonl")
    norm = lambda s: re.sub(r"\s+", " ", (s or "")).strip()[:40]
    W = 1794040896 - 1
    print("old", dict(ost)); print("new", dict(nst))
    for name, pairs in (("old", old), ("new", new)):
        inw = [p for p in pairs if p["ts"] >= W]; c = collections.Counter()
        for p in inw:
            cs = [a for a in att if abs(a["ts"]-p["ts"]) <= 120 and norm(a["thought"]) == norm(p["thought"])]
            if not cs: c["no_attempt"] += 1; continue
            a = min(cs, key=lambda a: abs(a["ts"]-p["ts"]))
            c["match" if a["tension_id"] == p["tension_id"] else "mismatch"] += 1
        print(name, "in-window", len(inw), dict(c))
    pre = [p for p in new if p["ts"] < W]
    print("new pre-window joined", len(pre), "ambiguous(ncand>1)", sum(1 for p in pre if p["ncand"] > 1))
    print("new in-window ncand dist", collections.Counter(p["ncand"] for p in new if p["ts"] >= W))
    # diagnostic: for in-window mismatches, is the attempt's tension among label candidates, and does it fail sim or gate?
    byid = {t["id"]: t for t in tens}; d = collections.Counter()
    for p in new:
        if p["ts"] < W: continue
        cs = [a for a in att if abs(a["ts"]-p["ts"]) <= 120 and norm(a["thought"]) == norm(p["thought"])]
        if not cs: continue
        a = min(cs, key=lambda a: abs(a["ts"]-p["ts"]))
        if a["tension_id"] == p["tension_id"]: continue
        t = byid.get(a["tension_id"])
        if t is None: d["attempt_tension_gone"] += 1; continue
        i = int(np.searchsorted(ts, p["ts"], side="right")) - 1; ev = rows[i]; v = b.vec(ev[4])
        sim = float(np.dot(v, np.array(t["centroid"], dtype=np.float32))) if v is not None and t.get("centroid") and len(t["centroid"])==384 else None
        incand = t["id"] in [x["id"] for x in [tt for tt in tens if tt["id"]==t["id"]]]
        d["sim<floor" if sim is not None and sim < b.JOIN_SIM_FLOOR else "sim_ok_but_other_won" if sim is not None else "nosim"] += 1
        d["live_sim_vs_now_gap"] += 0
    print("mismatch diag", dict(d))
