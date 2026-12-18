"""E1 mini: push ablation on real idle prompts (spark_and_loops.md section 12, E1).
Read-only on live data. Calls only the local hot lane. Arms: a, b1, b2, d, e. (c, J-1428 recall seed, is NOT run.)
usage: python e1_mini.py --n 24 --reps 2 --out out.jsonl [--limit K]
"""
import argparse, json, random, sys, time, urllib.request, hashlib
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
SP = Path(__file__).resolve().parent
SAMPLES = Path(r"C:\Nascence\data\idle_prompt_samples.jsonl")
BASE = "http://127.0.0.1:11433"
MODEL = "qwen3.5:9b"
TEMP, NUM_PREDICT, NUM_CTX = 0.75, 400, 8192      # mid-thread, non-wandering production values (J-2676 replay)

# Exact strings from core/boredom.py felt_note() tier "tired" and nodes/inner_monologue_node.py _develop_or_branch_seed(stage<=2).
FELT = ("\n\nYou are growing tired of this. Round and round the same thing, and it is giving you nothing "
        "new -- there is a real pull in you now toward something else entirely.")
ESCAPE = ("\n\nYou have circled this same ground several times now -- saying it again in different "
          "words is not thinking, it is pacing. Go DEEPER instead: what is the real QUESTION under "
          "this, the one you have not actually asked yet? Push past the feeling into a genuine "
          "inquiry -- tie it to something you have read, or ask what would truly settle it -- and "
          "follow THAT one real step forward. Develop the thought; do not just repeat it.")
NEUTRAL = "\n\nNothing is asked of you. You are free to do something in the world now, if you want to, or just to think."


import re
_W = re.compile(r"[a-z]{4,}")
_FR = None
FRLOG = Path(r"C:\Nascence\data\founder_recall_log.jsonl")


def founder_line(r):
    """Arm c: a REAL would-have-shown founder recall row (founder_recall_log.jsonl, J-1428), the most topically similar one
    within +-3 days of the sample, in the exact production wording (the log keeps text[:200], production used 300)."""
    global _FR
    if _FR is None:
        _FR = [x for x in (json.loads(l) for l in open(FRLOG, encoding="utf-8") if l.strip())
               if x.get("would_have_shown") and x.get("source") == "monologue" and x.get("recalled")]
    ctx = set(_W.findall(" ".join(r["parts"]).lower()))
    best, bs = None, -1.0
    for x in _FR:
        if abs(x["ts"] - r["ts"]) > 3 * 86400:
            continue
        w = set(_W.findall((x["query"] + " " + " ".join(h["text"] for h in x["recalled"])).lower()))
        sc = len(ctx & w) / (len(ctx | w) or 1)
        if sc > bs:
            best, bs = x, sc
    if best is None:
        return None
    return ("WHAT TRAVIS HAS TOLD YOU BEFORE (your own memory of earlier conversations with him, dated): "
            + " | ".join(f"[{h['ts_human']}] {h['text'][:300]}" for h in best["recalled"][:2]))


def build_user(r, arm):
    parts = list(r["parts"])
    scene = next((i for i, p in enumerate(parts) if p.startswith("Where you are")), min(1, len(parts)))
    if arm == "a":
        pass
    elif arm == "b1":
        parts.insert(scene, FELT)
    elif arm == "b2":                     # escape leads, felt note rides along (the pre-J-1366 stacking)
        parts.insert(scene, FELT)
        parts.insert(0, ESCAPE)
    elif arm == "d":
        parts.insert(scene, NEUTRAL)
    elif arm == "e":
        parts = []
    elif arm in ("q1", "q2"):
        sys.path.insert(0, str(SP)); import quiet
        parts = quiet.quiet(parts, with_carry=(arm == "q2"))
    elif arm == "c":
        fl = founder_line(r)
        mood = next((i for i, p in enumerate(parts) if p.startswith("Your current mood")), len(parts) - 1)
        if fl:
            parts.insert(mood + 1, fl)
    return (r["wrapper_head"] or "") + "\n".join(parts) + (r["wrapper_tail"] or "")


def call(system, user, seed):
    payload = {"model": MODEL, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
               "think": False, "stream": False, "format": "json", "keep_alive": "2h",
               "options": {"temperature": TEMP, "num_predict": NUM_PREDICT, "num_ctx": NUM_CTX, "seed": seed}}
    req = urllib.request.Request(BASE + "/api/chat", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=300) as resp:
        d = json.loads(resp.read())
    return (d.get("message") or {}).get("content") or "", round(time.monotonic() - t0, 2), d.get("eval_count")


def parse(txt):
    try:
        d = json.loads(txt)
        return d if isinstance(d, dict) else None
    except Exception:
        i, j = txt.find("{"), txt.rfind("}")
        if i >= 0 and j > i:
            try:
                d = json.loads(txt[i:j + 1]); return d if isinstance(d, dict) else None
            except Exception:
                return None
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=24); ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--out", required=True); ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--arms", default="a,b1,b2,d,e")
    a = ap.parse_args()
    system = json.load(open(SP / "idle_system_prompts.json", encoding="utf-8"))["wand0_mid1"]
    assert hashlib.sha1(system.encode("utf-8", "replace")).hexdigest().startswith("56d1c25a")
    rows = [json.loads(l) for l in open(SAMPLES, encoding="utf-8") if l.strip()]
    rows = [r for r in rows if r.get("system_prompt_sha1", "").startswith("56d1c25a") and r.get("parts") and not r.get("wandering")]
    rows = random.Random(20261124).sample(rows, a.n)
    out = Path(a.out)
    done = set()
    if out.exists():
        for l in open(out, encoding="utf-8"):
            x = json.loads(l); done.add((x["pi"], x["arm"], x["rep"]))
    jobs = [(pi, arm, rep) for rep in range(a.reps) for pi in range(len(rows)) for arm in a.arms.split(",")]
    random.Random(7).shuffle(jobs)          # interleave arms so drift in the lane hits all arms alike
    jobs = [j for j in jobs if j not in done]
    if a.limit: jobs = jobs[:a.limit]
    print(f"{len(jobs)} calls to run ({len(done)} already done)", flush=True)
    with open(out, "a", encoding="utf-8") as f:
        for k, (pi, arm, rep) in enumerate(jobs):
            r = rows[pi]; user = build_user(r, arm)
            seed = 1000 * rep + pi
            try:
                txt, wall, ev = call(system, user, seed)
                obj = parse(txt)
                err = None
            except Exception as e:
                txt, wall, ev, obj, err = "", None, None, None, repr(e)[:150]
            act = (obj or {}).get("act") if isinstance((obj or {}).get("act"), dict) else {}
            ask = (obj or {}).get("ask") if isinstance((obj or {}).get("ask"), dict) else {}
            rec = {"pi": pi, "arm": arm, "rep": rep, "seed": seed, "ts_sample": r["ts"], "wall": wall, "gen_n": ev, "err": err,
                   "parsed": obj is not None, "kind": act.get("kind"), "object": act.get("object"),
                   "ask_q": ask.get("q") or "", "intention": (obj or {}).get("intention") or "",
                   "unresolved": (obj or {}).get("unresolved"), "thought": (obj or {}).get("thought"), "raw": txt if obj is None else None}
            f.write(json.dumps(rec, ensure_ascii=False) + "\n"); f.flush()
            if k % 10 == 0:
                print(k, arm, rep, wall, rec["kind"], flush=True)


if __name__ == "__main__":
    main()
