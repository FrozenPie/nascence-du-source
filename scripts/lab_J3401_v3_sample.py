"""J-3401 reduced-sample driver (pre-declared deviation). Sample = all 12 strict-F positives + 5 ambient-mood items (L154,L066,L179,L116,L011) from the J-3205
prelabels + 36 non-positives (18 from stored-mark union, 18 from control), seed 3401. Sequential, resumable."""
import sys, os, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab_J3401_v3 as V
L = V.L
def sample():
    frame = {r["tick_ts"]: r for r in L._load_jsonl(L.UNION)}
    lab = {r["tick_ts"]: r["label"] for r in L._load_jsonl(os.path.join(L.ROOT,"docs","lab","J-3205_data","prelabels_claude.jsonl"))}
    pos = sorted(t for t in frame if lab.get(t) == "F")
    key = {r["id"]: r["tick_ts"] for r in L._load_jsonl(os.path.join(L.ROOT,"docs","lab","J-3205_data","labelling_key.jsonl"))}
    amb = sorted(key[i] for i in ("L154","L066","L179","L116","L011"))
    rest = sorted(t for t in frame if lab.get(t) != "F" and t not in amb)
    un = [t for t in rest if frame[t].get("in_union")]; ct = [t for t in rest if not frame[t].get("in_union")]
    rnd = random.Random(3401)
    return pos + amb + rnd.sample(un, 18) + rnd.sample(ct, 18), len(pos), len(un), len(ct)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    s, p, u, c = sample(); print("sample", len(s), "pos", p, "non-pos union", u, "control", c, flush=True)
    if len(sys.argv) > 1 and sys.argv[1] == "run":
        frame = {r["tick_ts"]: r for r in L._load_jsonl(L.UNION)}
        perc = json.load(open(V.PERC, encoding="utf-8")); sysm = L.production_prompt()
        done = {r["tick_ts"] for r in L._load_jsonl(V.RUNS) if r.get("how") != "unavailable"}
        for i, t in enumerate(s):
            if t in done: continue
            res = V.panel(sysm, V.v3_user(frame[t]["passage"], perc.get(str(t), "")))
            res.update({"arm": "v3", "tick_ts": t})
            open(V.RUNS, "a", encoding="utf-8").write(json.dumps(res, ensure_ascii=False) + "\n")
            print(i, res["how"], res["verdict"], flush=True)
