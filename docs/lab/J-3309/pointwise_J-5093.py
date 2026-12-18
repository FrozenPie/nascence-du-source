"""J-5093: pointwise judge for J-3309 (no order, so no position bias). Scores ONE set of snippets 1-9 per call,
whole text (no cuts). Arm-only items and plain-only items scored separately against the same query.
usage: pointwise_J-5093.py <hub:j1|j2|tb> <arms comma> [limit]. Resumable cache judge_pw_<hub>_J-5093.jsonl.
Never the hot lane (key-writer)."""
import sys, json, sqlite3, time, urllib.request, os
D = r"C:\Nascence\docs\lab\J-3309"
HUBS = {"j1": "http://LAN-HOST:11438", "j2": "http://127.0.0.1:11440", "tb": "http://LAN-HOST:11437"}
hub, arms = sys.argv[1], sys.argv[2].split(",")
limit = int(sys.argv[3]) if len(sys.argv) > 3 else 10**9
Q = {q["cycle_id"]: q for q in json.load(open(D + r"\frozen_queries_J-3309.json", encoding="utf-8"))}
A = json.load(open(D + r"\arms_J-3309.json"))
cache_f = D + rf"\judge_pw_{hub}_J-5093.jsonl"
done = set()
if os.path.exists(cache_f):
    for l in open(cache_f, encoding="utf-8"):
        r = json.loads(l); done.add((r["cycle_id"], r["arm"], r["side"]))
cn = sqlite3.connect("file:C:/Nascence/data/memory/nascence.db?mode=ro", uri=True)
def content(fid):
    r = cn.execute("SELECT content FROM memory_fragments WHERE fragment_id=?", (fid,)).fetchone()
    return " ".join((r[0] if r else "").split())
SYS = ("You rate a set of memory snippets retrieved for an entity that is about to think or answer a query. "
       "Rate how much the set would help it answer or think about the query: relevance and specific useful "
       "substance, not mere word overlap. 1 = useless or off-topic, 9 = exactly what is needed. "
       "Output ONLY JSON: {\"score\": <integer 1-9>}.")
def ask(user):
    payload = {"model": "judge", "stream": False, "format": "json",
               "messages": [{"role": "system", "content": SYS}, {"role": "user", "content": user}],
               "options": {"temperature": 0.0, "num_predict": 30}}
    t0 = time.time(); err = None
    for _ in range(2):
        try:
            req = urllib.request.Request(HUBS[hub] + "/api/chat", json.dumps(payload).encode(), {"Content-Type": "application/json"})
            d = json.load(urllib.request.urlopen(req, timeout=240))
            v = json.loads(d["message"]["content"]).get("score")
            if isinstance(v, int) and 1 <= v <= 9: return v, None, round(time.time() - t0, 1)
            err = "parse"
        except Exception as e:
            err = type(e).__name__
    return None, err, round(time.time() - t0, 1)
n = 0
out = open(cache_f, "a", encoding="utf-8")
for r in A:
    for arm in arms:
        if r.get("no_keys") or arm not in r: continue
        a_ids = [x["id"] for x in r[arm]]; p_ids = [x["id"] for x in r["plain"]]
        sets = {"arm": [i for i in a_ids if i not in p_ids], "plain": [i for i in p_ids if i not in a_ids]}
        if not sets["arm"] and not sets["plain"]: continue
        q = Q[r["cycle_id"]]
        qtxt = f"Query: {q['raw_input']}\nSummary: {q['summary']}"
        for side, ids in sets.items():
            if (r["cycle_id"], arm, side) in done: continue
            if n >= limit: sys.exit(0)
            body = "\n".join(f"{i+1}. {content(x)}" for i, x in enumerate(ids)) or "(empty)"
            sc, err, el = ask(f"{qtxt}\n\nSnippet set:\n{body}")
            out.write(json.dumps({"cycle_id": r["cycle_id"], "arm": arm, "side": side, "hub": hub, "score": sc,
                                  "err": err, "s": el, "n": len(ids)}) + "\n"); out.flush(); n += 1
