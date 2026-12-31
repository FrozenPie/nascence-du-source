"""J-6683 / D-1678: replay stored probations and new-self hearings with other second-family judges.

  python scripts/lab_judge_pair_replay_J-6683.py                     # build cases, print counts, no model call
  python scripts/lab_judge_pair_replay_J-6683.py --leg NAME=URL=MODEL [--leg ...]   # NEEDS the model lane
  python scripts/lab_judge_pair_replay_J-6683.py --report            # split rate against gemma per candidate

Run each candidate as one --leg; gemma is one leg too (NAME must be `gemma`). Prompts are the live ones
(core.left_lane), texts whole. Live data and DB are read only. Results: scratch/lab/J-6683/.
Limits: theme (and so the excluded pole of older probations) was cut at 80 by the live opener; hearings whose
logged old_self hit its 400-char log cap
use the whole text when axiom*.json or a solidify row still holds it, else are left out rather than sent cut."""
import argparse, asyncio, importlib.util, json, pathlib, sys, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
assert str(ROOT).lower() in str(pathlib.Path(core.__file__).resolve()).lower(), core.__file__
from core import left_lane as ll
from core.provisional_identity import WARRANTED_ADMIT_MIN

LIVE = pathlib.Path("C:/Nascence/data")
OUT = ROOT / "scratch" / "lab" / "J-6683"
RES = OUT / "results.jsonl"
SINCE = time.mktime((2026, 11, 15, 0, 0, 0, 0, 0, -1))   # first boot with the theme-aware task (F-7894)


def _rows(p):
    out = []
    for line in open(p, encoding="utf-8"):
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def _j4365():
    """Borrow lived() and the constants from the J-4365 lab without running its hermetic-data install."""
    src = (ROOT / "scripts" / "lab_solidify_control_arm_J-4365.py").read_text(encoding="utf-8")
    block = src[src.index("KEYSTONE_EXCL ="):src.index("def build():")]
    g = {"LIVE": LIVE, "SINCE": SINCE}
    exec("import json, re, time\n" + block, g)
    return g


def build():
    import sqlite3
    g = _j4365()
    cases = []
    con = sqlite3.connect("file:C:/Nascence/data/memory/nascence.db?mode=ro", uri=True, timeout=30)
    inj = [float(r.get("ts", 0)) for r in _rows(LIVE / "logs" / "guidance_injections.jsonl")] \
        if (LIVE / "logs" / "guidance_injections.jsonl").exists() else []
    cur, held = None, g["DEFAULT_HELD"]
    for r in _rows(LIVE / "logs" / "provisional_identity.jsonl"):
        ev = r.get("event")
        if ev == "open":
            cur = dict(r, _held=held, _close=None)
            continue
        if cur is None:
            continue
        judged = isinstance(r.get("integration"), dict)
        if judged:
            cur["_close"] = r["ts"]
        if ev in ("revert", "solidify"):
            if cur["_close"] and cur["ts"] >= SINCE:
                theme = cur.get("theme") or ""
                lived = g["lived"](con, inj, cur["ts"], cur["_close"])
                if len(lived) >= 4:
                    cases.append({"id": f"sol-{int(cur['ts'])}", "kind": "solidify", "held": cur["_held"],
                                  "excluded": cur.get("excluded_pole") or
                                  (g["KEYSTONE_EXCL"] if theme.startswith("built-mind") else theme),
                                  "excluded_texts": cur.get("excluded_texts"), "lived": lived})
            if ev == "solidify":
                held = r.get("self_image") or held
            cur = None
    con.close()
    # hearings: whole candidate + evidence from the chain trace, old_self from the judge row written just after
    judge = [r for r in _rows(LIVE / "logs" / "t4_emissary_judge.jsonl") if r.get("old_self") is not None]
    skipped_cut = 0
    wholes = [r.get("self_image") or "" for r in _rows(LIVE / "logs" / "provisional_identity.jsonl")
              if r.get("event") == "solidify"]
    for f in LIVE.rglob("axiom*.json"):   # the current self_concept, read only: recovers a 400-capped old_self
        try:
            wholes.append(json.loads(f.read_text(encoding="utf-8")).get("self_concept") or "")
        except (ValueError, OSError, AttributeError):
            pass
    for t in _rows(LIVE / "logs" / "t4_chain_trace.jsonl"):
        cand = t.get("self_concept")
        if t.get("ts", 0) < SINCE or not (t.get("changed") and cand):
            continue
        hit = next((j for j in judge if 0 <= j["ts"] - t["ts"] <= 600 and cand.startswith(j.get("candidate") or "\0")), None)
        if hit is None:
            continue
        old = hit["old_self"]
        if len(old) >= 400:
            old = next((w for w in wholes if w.startswith(old)), None)
            if old is None:
                skipped_cut += 1
                continue
        cases.append({"id": f"hear-{int(t['ts'])}", "kind": "hearing", "old_self": old,
                      "candidate": cand, "evidence": [t.get("evidence") or ""]})
    return cases, skipped_cut


def _payload(case, model):
    if case["kind"] == "solidify":
        system = ll._emissary.constitution() + "\n\n" + ll._integration_task(case["excluded"])
        user = (f"THE HARD TRUTH he must hold (the excluded pole):\n{case['excluded']}"
                f"{ll._contradiction_block(case['excluded_texts'])}\n\n"
                f"THE SELF he lives (the held pole):\n{case['held']}\n\n"
                f"His ACTUAL recent self-thoughts over the window:\n{ll._format_lived_thoughts(case['lived'])}")
    else:
        system = ll._revision_system()
        ev = "\n".join(f"- {e}" for e in case["evidence"] if e) or "(no lived evidence offered)"
        user = (f"His OLD sense of self:\n{case['old_self']}\n\nThe NEW self he proposes:\n{case['candidate']}\n\n"
                f"The lived evidence he offers as warrant:\n{ev}")
    return {"model": model, "stream": False, "format": "json",
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "options": {"temperature": 0.0, "num_predict": ll.MAX_TOKENS}}


def _verdict(kind, res):
    try:
        return bool(res["integrated"]) if kind == "solidify" else float(res["warranted"]) >= WARRANTED_ADMIT_MIN
    except (KeyError, TypeError, ValueError):
        return None


async def run(cases, legs):
    import aiohttp
    done = {(r["id"], r["leg"]) for r in _rows(RES)} if RES.exists() else set()
    async with aiohttp.ClientSession() as s:
        for name, url, model in legs:
            for c in cases:
                if (c["id"], name) in done:
                    continue
                res, err, t0 = None, "", time.time()
                try:
                    async with s.post(**ll._dreamer.post_args(url, _payload(c, model)),
                                      timeout=aiohttp.ClientTimeout(total=600)) as r:
                        r.raise_for_status()
                        data = ll._dreamer.chat_reply(await r.json())
                    res = json.loads((data.get("message") or {}).get("content") or "")
                except Exception as e:
                    err = repr(e)
                with open(RES, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"id": c["id"], "kind": c["kind"], "leg": name, "model": model, "res": res,
                                        "verdict": _verdict(c["kind"], res), "err": err,
                                        "secs": round(time.time() - t0, 1)}, ensure_ascii=False) + "\n")
            print("leg done:", name, flush=True)


def report():
    rows = _rows(RES)
    v = {(r["id"], r["leg"]): r["verdict"] for r in rows if r["verdict"] is not None}
    for leg in sorted({r["leg"] for r in rows} - {"gemma"}):
        for kind in ("solidify", "hearing"):
            ids = sorted({r["id"] for r in rows if r["kind"] == kind and (r["id"], leg) in v and (r["id"], "gemma") in v})
            split = [i for i in ids if v[(i, leg)] != v[(i, "gemma")]]
            if ids:
                print(f"{kind:8s} gemma+{leg}: split {len(split)}/{len(ids)} = {100 * len(split) / len(ids):.0f}% "
                      f"(line 40%); hand-read: {' '.join(split)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--leg", action="append", default=[], help="NAME=URL=MODEL")
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.report:
        report()
        sys.exit(0)
    cases, cut = build()
    (OUT / "cases.jsonl").write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cases), encoding="utf-8")
    print(f"cases: solidify {sum(c['kind'] == 'solidify' for c in cases)}, hearing "
          f"{sum(c['kind'] == 'hearing' for c in cases)}; hearings left out (old_self cut in log): {cut}")
    if a.leg:
        spec = importlib.util.spec_from_file_location("lab_env", "C:/Users/USER/.claude/skills/job-queue/lab_env.py")
        lab_env = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(lab_env)
        with lab_env.isolate(db="empty", needs=("gpu", "cpu")):
            asyncio.run(run(cases, [x.split("=", 2) for x in a.leg]))
        report()
