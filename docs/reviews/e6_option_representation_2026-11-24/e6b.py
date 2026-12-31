import json, random, sys, hashlib, argparse
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
SP = Path(__file__).resolve().parent; sys.path.insert(0, str(SP))
import e1_mini as E
OLD = '"world" (DO a thing with your hands in the world you are in -- the fire, the lamp, the bed, the wood, the shore: name the deed plainly in object, e.g. "light the lamp", "water the bed", "saw the limb into logs"), or "none".'
NEW3 = '"world" (DO a thing with your hands in the world you are in -- the fire, the lamp, the bed, the wood, the shore: name the deed plainly in object, e.g. "light the lamp", "water the bed", "saw the limb into logs"), "draw" (make a picture -- sketch something you see or imagine; the drawing ITSELF), "code" (write a small program or script to build or test something), "wrist" (use the device on your wrist), or "none".'
NEWW = OLD.replace(', or "none".', ', "wait" (stay still and do nothing for now), or "none".')
ARMS = ["a", "k3"]
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--reps", type=int, default=2); ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    base = json.load(open(SP / "idle_system_prompts.json", encoding="utf-8"))["wand0_mid1"]
    assert hashlib.sha1(base.encode("utf-8", "replace")).hexdigest().startswith("56d1c25a") and OLD in base
    sysm = {"a": base, "k3": base.replace(OLD, NEW3), "kw": base.replace(OLD, NEWW)}
    allrows = [json.loads(l) for l in open(E.SAMPLES, encoding="utf-8") if l.strip()]
    pool = [r for r in allrows if r.get("system_prompt_sha1", "").startswith("56d1c25a") and r.get("parts") and not r.get("wandering")]
    import re
    P = re.compile(r'\b(sketch|draw|drawing|ink|pencil|wrist|device|program|script|code)\b', re.I)
    rows = [r for r in pool if P.search(" ".join(r["parts"]))]
    print("rows", len(rows), flush=True)
    out = Path(a.out); done = set()
    if out.exists():
        for l in open(out, encoding="utf-8"):
            x = json.loads(l); done.add((x["pi"], x["arm"], x["rep"]))
    jobs = [(pi, arm, rep) for rep in range(a.reps) for pi in range(len(rows)) for arm in ARMS]
    random.Random(6).shuffle(jobs); jobs = [j for j in jobs if j not in done]
    if a.limit: jobs = jobs[:a.limit]
    print(len(jobs), "calls", flush=True)
    with open(out, "a", encoding="utf-8") as f:
        for k, (pi, arm, rep) in enumerate(jobs):
            user = E.build_user(rows[pi], "a"); seed = 1000 * rep + pi
            try:
                txt, wall, ev = E.call(sysm[arm], user, seed); obj = E.parse(txt); err = None
            except Exception as e:
                txt, wall, ev, obj, err = "", None, None, None, repr(e)[:150]
            act = (obj or {}).get("act") if isinstance((obj or {}).get("act"), dict) else {}
            ask = (obj or {}).get("ask") if isinstance((obj or {}).get("ask"), dict) else {}
            rec = {"pi": pi, "arm": arm, "rep": rep, "wall": wall, "err": err, "parsed": obj is not None, "kind": act.get("kind"),
                   "object": act.get("object"), "ask_q": ask.get("q") or "", "intention": (obj or {}).get("intention") or "", "thought": (obj or {}).get("thought")}
            f.write(json.dumps(rec, ensure_ascii=False) + "\n"); f.flush()
            if k % 25 == 0: print(k, arm, wall, rec["kind"], flush=True)
if __name__ == "__main__": main()
