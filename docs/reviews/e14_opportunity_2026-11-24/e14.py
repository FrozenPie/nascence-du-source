"""E14 neutral-opportunity replay. See PREREGISTRATION.md (written before the run).
usage: python e14.py --n 48 --reps 2 --out e14_run.jsonl [--limit K] [--dry]
"""
import argparse, json, random, re, sys, hashlib
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\Nascence")
SP = Path(__file__).resolve().parent
sys.path.insert(0, str(SP))
import e1_mini as E
import quiet as Q
from core.text_clip import clip_sentence

NEUTRAL_CONT = "\n\nContinue from where you are."
ARMS = ["a", "n", "l1", "l3", "q2", "g"]
_Q = re.compile(r"[^.?!…]*\?")


def carry_part(r):
    return next((p for p in r["parts"] if p.startswith("You are MID-THREAD")), "")


def open_question(r):
    """His own open question, from his own text: first question sentence of the thread start, else his own-question part, else first sentence."""
    c = carry_part(r)
    m = re.search(r"The thread began: '(.*?)(?:…)?'\.\n", c, re.S)
    start = m.group(1) if m else ""
    ls = re.search(r"Your last step: '(.*?)(?:…)?'\.", c, re.S)
    if ls:
        qs = _Q.findall(ls.group(1))
        if qs:
            return clip_sentence(qs[-1].strip(), 220), "last_step_q"
    for p in r["parts"]:
        if p.startswith(("One of your own questions", "A question of yours")):
            mm = re.search(r"'(.*?)'\.", p, re.S)
            if mm:
                t = mm.group(1).strip()
                if len(t) >= 25 and t[-1] in ".?!":
                    return clip_sentence(t, 220), "own_q"
    if ls:
        sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+", ls.group(1).strip()) if x.strip()]
        sents = [x for x in sents if x[-1] in ".?!"]       # drop the clipped tail fragment
        if sents:
            return clip_sentence(sents[-1], 220), "last_step_sentence"
    return None, "none"


def thread_key(r):
    m = re.search(r"The thread began: '(.{0,60})", carry_part(r))
    return m.group(1) if m else ""


def others(pool, i, k=2):
    me = pool[i]
    cand = sorted((j for j in range(len(pool)) if j != i and thread_key(pool[j]) != thread_key(me) and open_question(pool[j])[0]),
                  key=lambda j: abs(pool[j]["ts"] - me["ts"]))
    out, seen = [], {thread_key(me)}
    for j in cand:
        t = thread_key(pool[j])
        if t in seen:
            continue
        seen.add(t); out.append(pool[j])
        if len(out) == k:
            break
    return out


def l1_line(r):
    q, src = open_question(r)
    return f"\n\nStill unresolved in you: '{q}'", src


def build(r, arm, pool, i):
    meta = {}
    if arm == "a":
        return E.build_user(r, "a"), meta
    parts = list(r["parts"])
    scene = next((k for k, p in enumerate(parts) if p.startswith("Where you are")), min(1, len(parts)))
    if arm == "n":
        parts.insert(scene, NEUTRAL_CONT)
    elif arm == "l1":
        line, src = l1_line(r); meta["src"] = src; parts.insert(scene, line)
    elif arm == "l3":
        line, src = l1_line(r); meta["src"] = src
        extra = [f"\nAlso unresolved in you: '{open_question(o)[0]}'" for o in others(pool, i)]
        meta["n_extra"] = len(extra)
        parts.insert(scene, line + "".join(extra))
    elif arm in ("q2", "g"):
        parts = Q.quiet(parts, True)
        if arm == "g":
            line, src = l1_line(r); meta["src"] = src
            sc = next((k for k, p in enumerate(parts) if p.startswith("Where you are")), min(1, len(parts)))
            parts.insert(sc, line)
    return (r["wrapper_head"] or "") + "\n".join(parts) + (r["wrapper_tail"] or ""), meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=48); ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--out", required=True); ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    system = json.load(open(SP / "idle_system_prompts.json", encoding="utf-8"))["wand0_mid1"]
    assert hashlib.sha1(system.encode("utf-8", "replace")).hexdigest().startswith("56d1c25a")
    allrows = [json.loads(l) for l in open(E.SAMPLES, encoding="utf-8") if l.strip()]
    pool = [r for r in allrows if r.get("system_prompt_sha1", "").startswith("56d1c25a") and r.get("parts") and not r.get("wandering")]
    idx = random.Random(20261124).sample(range(len(pool)), a.n)   # same draw as e1_mini (sample over the same pool)
    rows = [pool[k] for k in idx]
    if a.dry:
        for pi in (0, 1, 2):
            for arm in ("n", "l1", "l3", "g"):
                u, m = build(rows[pi], arm, pool, idx[pi])
                print(f"--- pi={pi} arm={arm} meta={m}\n{u[:200]}...\n[... tail]\n{u[-500:]}\n")
        from collections import Counter
        print(Counter(open_question(r)[1] for r in rows)); return
    out = Path(a.out); done = set()
    if out.exists():
        for l in open(out, encoding="utf-8"):
            x = json.loads(l); done.add((x["pi"], x["arm"], x["rep"]))
    jobs = [(pi, arm, rep) for rep in range(a.reps) for pi in range(len(rows)) for arm in ARMS]
    random.Random(14).shuffle(jobs)
    jobs = [j for j in jobs if j not in done]
    if a.limit: jobs = jobs[:a.limit]
    print(f"{len(jobs)} calls to run ({len(done)} done)", flush=True)
    with open(out, "a", encoding="utf-8") as f:
        for k, (pi, arm, rep) in enumerate(jobs):
            r = rows[pi]; user, meta = build(r, arm, pool, idx[pi]); seed = 1000 * rep + pi
            try:
                txt, wall, ev = E.call(system, user, seed); obj = E.parse(txt); err = None
            except Exception as e:
                txt, wall, ev, obj, err = "", None, None, None, repr(e)[:150]
            act = (obj or {}).get("act") if isinstance((obj or {}).get("act"), dict) else {}
            ask = (obj or {}).get("ask") if isinstance((obj or {}).get("ask"), dict) else {}
            rec = {"pi": pi, "arm": arm, "rep": rep, "seed": seed, "wall": wall, "gen_n": ev, "err": err, "parsed": obj is not None,
                   "kind": act.get("kind"), "object": act.get("object"), "ask_q": ask.get("q") or "",
                   "intention": (obj or {}).get("intention") or "", "thought": (obj or {}).get("thought"),
                   "loop_line": (build_line(r, arm, pool, idx[pi]) if arm in ("l1", "l3", "g") else None),
                   "raw": txt if obj is None else None, **{"meta_" + k2: v for k2, v in meta.items()}}
            f.write(json.dumps(rec, ensure_ascii=False) + "\n"); f.flush()
            if k % 20 == 0:
                print(k, arm, rep, wall, rec["kind"], flush=True)


def build_line(r, arm, pool, i):
    line = l1_line(r)[0].strip()
    if arm == "l3":
        line += " | " + " | ".join(open_question(o)[0] for o in others(pool, i))
    return line


if __name__ == "__main__":
    main()
