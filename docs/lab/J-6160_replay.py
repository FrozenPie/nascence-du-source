"""J-6160: replay the achievement judge (P-0125, core/commitment_ledger._ACHIEVED_JUDGE_SYS) on shuffled and real pairs.
Read-only on data/; writes only docs/lab/J-6160_data/. Lane: --lane hot (llama-server :11433, stand-in) or falcon (:11440, the live seat).
Resumable: python docs/lab/J-6160_replay.py build ; python ... run --lane hot [--limit N] ; python ... report"""
import argparse, collections, glob, json, random, sys, time, urllib.request
from pathlib import Path
import core   # before anything else
assert "Nascence" in core.__file__
from core.commitment_ledger import _ACHIEVED_JUDGE_SYS
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[2]; DATA = ROOT / "data"; OUT = Path(__file__).resolve().parent / "J-6160_data"
PAIRS = OUT / "pairs.jsonl"
LANES = {"hot": "http://127.0.0.1:11433", "falcon": "http://127.0.0.1:11440", "gemma": "http://127.0.0.1:11442"}

def build():
    rnd = random.Random(6160)
    rows = [json.loads(l) for l in open(DATA / "logs/commitment_achieved_shadow.jsonl", encoding="utf-8") if l.strip()]
    g = [r for r in rows if r.get("gated") and r.get("judge_verdict")]
    pairs = {}
    for r in g:
        pairs.setdefault((r["stand_id"], r["deed_key"]), r)   # first ask
    fulf = {k for k, v in pairs.items() if any(x["judge_verdict"] == "fulfilled" for x in g if (x["stand_id"], x["deed_key"]) == k)} if False else None
    verd = collections.defaultdict(set)
    for r in g: verd[(r["stand_id"], r["deed_key"])].add(r["judge_verdict"])
    out = []
    # logged pool (deed text as logged, up to 300 chars)
    real_f = [k for k in pairs if "fulfilled" in verd[k]]
    real_n = [k for k in pairs if verd[k] == {"not_fulfilled"}]
    for k in real_f: out.append({"arm": "real_fulfilled", "stand_id": k[0], "statement": pairs[k]["statement"], "deed": pairs[k]["deed"], "orig": sorted(verd[k])})
    for k in rnd.sample(real_n, min(150, len(real_n))): out.append({"arm": "real_not_fulfilled", "stand_id": k[0], "statement": pairs[k]["statement"], "deed": pairs[k]["deed"], "orig": sorted(verd[k])})
    pool = list(pairs.values())
    stands = {}
    for r in pool: stands.setdefault(r["stand_id"], r["statement"])
    for i in range(300):   # shuffled, logged-length: a stand with a deed that was proposed for a DIFFERENT stand
        d = rnd.choice(pool)
        sid = rnd.choice([s for s in stands if s != d["stand_id"]])
        out.append({"arm": "shuffled_logged", "stand_id": sid, "deed_from": d["stand_id"], "statement": stands[sid], "deed": d["deed"]})
    # night-queue pool: full text, never judged
    waits = []
    for p in glob.glob(str(DATA / "commitment_night/*.wait.json")):
        w = json.load(open(p, encoding="utf-8")); waits.append(w)
    wsta = {}
    for w in waits: wsta.setdefault(w["row"]["stand_id"], w["full"]["statement"])
    for w in waits:
        out.append({"arm": "night_real", "stand_id": w["row"]["stand_id"], "statement": w["full"]["statement"], "deed": w["full"]["deed"]})
    for i in range(300):
        w = rnd.choice(waits); sid = rnd.choice([s for s in wsta if s != w["row"]["stand_id"]])
        out.append({"arm": "shuffled_full", "stand_id": sid, "deed_from": w["row"]["stand_id"], "statement": wsta[sid], "deed": w["full"]["deed"]})
    with open(PAIRS, "w", encoding="utf-8") as f:
        for i, o in enumerate(out): o["i"] = i; f.write(json.dumps(o, ensure_ascii=False) + "\n")
    print("built", len(out), dict(collections.Counter(o["arm"] for o in out)))

def ask(lane, st, deed):
    user = f"COMMITMENT: {st}\nDEED: {deed}"
    body = {"model": "x", "messages": [{"role": "system", "content": _ACHIEVED_JUDGE_SYS}, {"role": "user", "content": user}],
            "max_tokens": 120, "temperature": 0.0, "stream": False}
    if lane == "hot":
        body["chat_template_kwargs"] = {"enable_thinking": False}; body["response_format"] = {"type": "json_object"}
        url = LANES[lane] + "/v1/chat/completions"
    elif lane == "gemma":   # J-6266: llama-server seat, same body as hot
        body["chat_template_kwargs"] = {"enable_thinking": False}; body["response_format"] = {"type": "json_object"}
        body["model"] = "gemma-4-26b-a4b"
        url = LANES[lane] + "/v1/chat/completions"
    else:   # J-6266: falcon hub, ollama-style /api/chat as core/model_client.py does (think false, format json)
        body = {"model": "falcon3:7b", "messages": body["messages"], "think": False, "stream": False, "format": "json",
                "options": {"temperature": 0.0, "num_predict": 120}}
        url = LANES[lane] + "/api/chat"
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=180))
    c = r["message"]["content"] if lane == "falcon" else r["choices"][0]["message"]["content"]
    try: d = json.loads(c)
    except ValueError: return "unparsed", c[:200]
    return str(d.get("verdict", "")).strip().lower(), str(d.get("why", ""))

def run(lane, limit, arms):
    done = set()
    rf = OUT / f"results_{lane}.jsonl"
    if rf.exists():
        for l in open(rf, encoding="utf-8"):
            try: done.add(json.loads(l)["i"])
            except ValueError: pass
    todo = [json.loads(l) for l in open(PAIRS, encoding="utf-8")]
    todo = [o for o in todo if o["i"] not in done and (not arms or o["arm"] in arms)]
    if limit: todo = todo[:limit]
    with open(rf, "a", encoding="utf-8") as f:
        for n, o in enumerate(todo):
            t = time.time()
            try: v, why = ask(lane, o["statement"], o["deed"])
            except Exception as e: v, why = "error", type(e).__name__
            f.write(json.dumps({"i": o["i"], "arm": o["arm"], "stand_id": o["stand_id"], "verdict": v, "why": why, "s": round(time.time() - t, 2)}, ensure_ascii=False) + "\n"); f.flush()
            if n % 50 == 0: print(n, len(todo), flush=True)

def report(lane):
    res = [json.loads(l) for l in open(OUT / f"results_{lane}.jsonl", encoding="utf-8")]
    by = collections.defaultdict(collections.Counter)
    for r in res: by[r["arm"]][r["verdict"]] += 1
    for a, c in by.items():
        n = sum(c.values()); print(a, n, dict(c), "fulfilled %.1f%%" % (100 * c["fulfilled"] / n))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("--lane", default="hot"); ap.add_argument("--limit", type=int, default=0); ap.add_argument("--arms", default="")
    a = ap.parse_args()
    if a.cmd == "build": build()
    elif a.cmd == "run": run(a.lane, a.limit, set(a.arms.split(",")) - {""})
    else: report(a.lane)
