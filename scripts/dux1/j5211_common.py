"""J-5211 shared helpers (lab, read-only): fragment table from the DB COPY, the converted relation graph per tested relation, 2-hop reach, truth rules.
Never opens the live DB. Reads a DB copy and the pickle written by j5209_edges.py from the Part 1 conversion."""
import collections, hashlib, pickle, re, sqlite3, unicodedata

RELS = ("L", "Ld", "Lr", "Lu", "CH", "EN", "DF", "MO", "SV")          # relations under test (L = all three link types)
SEED_Q = "J-5211-q|"


def rank(x):
    return hashlib.sha256((SEED_Q + x).encode()).hexdigest()


def norm(s):
    s = unicodedata.normalize("NFC", s or "").replace("\r\n", "\n").replace("\r", "\n")
    return re.sub(r"\s+", " ", s).strip()


def ro(path):
    return sqlite3.connect("file:%s?mode=ro" % path.replace("\\", "/"), uri=True)


def load_frags(db):
    c = ro(db)
    F = {}
    for r in c.execute("SELECT fragment_id,content,origin,timestamp,source_type,source_id,source_offset,source_pass,temp FROM memory_fragments"):
        F["frag:" + r[0]] = {"text": r[1] or "", "origin": r[2], "ts": r[3], "stype": r[4], "sid": r[5], "off": r[6], "pass": r[7], "temp": r[8]}
    edges = c.execute("SELECT edge_type,src_kind,src_id,dst_kind,dst_id FROM memory_edges").fetchall()
    c.close()
    return F, edges


class Rel:
    """Adjacency (undirected) per relation, built from the converted graph pickle."""
    def __init__(self, pkl_edges, pkl_cand=None):
        P = pickle.load(open(pkl_edges, "rb"))
        self.serve = P["serve"]
        adj = {k: collections.defaultdict(set) for k in ("Ld", "Lr", "Lu", "CH", "EN", "DF", "MO", "MOc", "SV", "SVns", "SVnd", "SVnsnd")}
        lk = {"DISTILLED_FROM": "Ld", "RELATES_TO": "Lr", "DUPLICATE_OF": "Lu"}
        dm = {"MEMBER_OF_CHAPTER": "CH", "IN_ENCOUNTER": "EN", "DERIVED_FROM": "DF"}
        for rid, t, a, b, by, vol, status in P["rels"]:
            ks = []
            if vol == "memory" and not rid.startswith("edge:"):
                ks = [lk[t]]
            elif vol == "context" and t == "AT_MOMENT":
                ks = ["MO"]
            elif vol == "derived":
                ks = [dm[t]]
            elif vol == "serving":
                sh, src = P["serve"][b]
                ks = ["SV"] + ([] if sh else ["SVns"]) + ([] if src == "dream" else ["SVnd"]) + ([] if (sh or src == "dream") else ["SVnsnd"])
            for k in ks:
                adj[k][a].add(b); adj[k][b].add(a)
        if pkl_cand:
            C = pickle.load(open(pkl_cand, "rb"))
            for k in ("MO",):
                for a, b in adj[k].items():
                    adj["MOc"][a] |= b
            for fid, ts in C["candidate_pairs"]:
                a, b = "frag:" + fid, "moment:%r" % (ts,)
                adj["MOc"][a].add(b); adj["MOc"][b].add(a)
        adj["L"] = collections.defaultdict(set)
        for k in ("Ld", "Lr", "Lu"):
            for a, bs in adj[k].items():
                adj["L"][a] |= bs
        self.adj = adj

    def reach(self, rel, q, hops=2, exclude_nodes=()):
        """Fragment-nodes (prefix 'frag:') within `hops` of q using only relation `rel`, excluding q."""
        A = self.adj[rel]
        seen = {q}; front = {q}
        for _ in range(hops):
            nxt = set()
            for n in front:
                for m in A.get(n, ()):
                    if m not in seen:
                        seen.add(m); nxt.add(m)
            front = nxt
        return {n for n in seen if n.startswith("frag:") and n != q}


def families(F, edges):
    """Truth sets per family: dict family -> {query_id: set(truth_ids)} (before hygiene)."""
    out = {}
    ti = collections.defaultdict(set)
    for t, sk, s, dk, d in edges:
        if t == "transformed_into" and sk == "fragment" and dk == "fragment" and "frag:" + s in F and "frag:" + d in F:
            ti["frag:" + s].add("frag:" + d); ti["frag:" + d].add("frag:" + s)
    out["TI"] = dict(ti)
    def groups(cond, mem, grp):
        g = collections.defaultdict(set)
        for t, sk, s, dk, d in edges:
            if cond(t, sk, dk):
                m, k = mem(s, d), grp(s, d)
                if m in F:
                    g[k].add(m)
        return g
    dr = groups(lambda t, sk, dk: t == "dreamt_from" and dk == "fragment", lambda s, d: "frag:" + d, lambda s, d: s)
    dp = groups(lambda t, sk, dk: t == "part_of" and sk == "fragment" and dk == "dream", lambda s, d: "frag:" + s, lambda s, d: d)
    kp = groups(lambda t, sk, dk: t == "kept_from" and dk == "fragment", lambda s, d: "frag:" + d, lambda s, d: s)
    for name, g in (("DR", dr), ("DP", dp), ("KP", kp)):
        fg = collections.defaultdict(set)
        for k, ms in g.items():
            for m in ms:
                fg[m].add(k)
        o = {}
        for m, ks in fg.items():
            tr = set().union(*[g[k] for k in ks]) - {m}
            if tr:
                o[m] = tr
        out[name] = o
    # SRC: reading pieces of one book, 2 before and 2 after by distinct source_offset
    books = collections.defaultdict(dict)
    for fid, r in F.items():
        if r["stype"] == "book" and r["sid"] and r["off"] is not None:
            books[r["sid"]].setdefault(r["off"], []).append(fid)
    src = {}
    for sid, byoff in books.items():
        offs = sorted(byoff)
        first = [sorted(byoff[o])[0] for o in offs]
        for i, o in enumerate(offs):
            tr = {first[j] for j in (i - 2, i - 1, i + 1, i + 2) if 0 <= j < len(offs)}
            for q in byoff[o]:
                if tr:
                    src[q] = set(tr)
    out["SRC"] = src
    return out


def hygiene(F, q, truth):
    nq = norm(F[q]["text"])
    return {t for t in truth if t in F and t != q and norm(F[t]["text"]) != nq}
