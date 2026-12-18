"""J-5718 (J-5196 part b): granite tiebreak with core.tension_ledger._STRICT_SYSTEM on the split rows (falcon true,
mixtral false) of docs/lab/J-5054_data/replay_strict_gold.jsonl. Granite = Ramses :11437, one call at a time. Offline lab.
Usage: python docs/lab/J-5718_granite_tiebreak.py --run | --analyze"""
import asyncio, json, re, sys, time
from pathlib import Path
ROOT = Path(r"C:\Nascence"); sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
import core  # before lab_env
from core import judge_panel as jp, tension_ledger as tl
sys.path.insert(0, r"C:\Users\USER\.claude\skills\job-queue")
import lab_env
D = ROOT / "docs/lab/J-5718_data"; D.mkdir(exist_ok=True)
SRC = ROOT / "docs/lab/J-5054_data/replay_strict_gold.jsonl"
OUT = D / "granite_tiebreak.jsonl"
URL = "http://LAN-HOST:11437"
INFRA = ("timeout", "http", "exception")
WORDS = [re.compile(r"\b%s\b" % w, re.I) for w in ("thyme", "rain", "mottainai")]

def rows():
    return [json.loads(l) for l in open(SRC, encoding="utf-8") if l.strip()]

def split_rows():
    return [r for r in rows() if r["seats"]["falcon"]["v"] is True and r["seats"]["mixtral"]["v"] is False]

async def ask(session, user):
    res = None
    for back in (0, 20, 60):
        if back: await asyncio.sleep(back)
        v, why, err, secs = await jp._ask(session, URL, tl._STRICT_SYSTEM, user, "resolves", timeout=300)
        res = {"v": v, "why": why, "err": err, "secs": secs}
        if err not in INFRA: break
    return res

async def main():
    import aiohttp
    todo = split_rows()
    done = {json.loads(l)["id"] for l in open(OUT, encoding="utf-8")} if OUT.exists() else set()
    t0 = time.time()
    async with aiohttp.ClientSession() as s:
        for k, r in enumerate(todo, 1):
            if r["id"] in done: continue
            user = f"TENSION: {r['label']}\n\nTHOUGHT: {r['thought']}\n\nDoes the thought resolve the tension?"
            x = await ask(s, user)
            x["span"] = tl._evidence_span_check(r["thought"], x["why"]) if x["v"] is True else None
            row = {"id": r["id"], "gold": r["gold"], "unsure": r.get("unsure"), "label": r["label"],
                   "thought": r["thought"], "granite": x}
            with open(OUT, "a", encoding="utf-8") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
            if k % 5 == 0: print(k, len(todo), int(time.time() - t0), "s", flush=True)

def hits(t): return sum(1 for w in WORDS if w.search(t))

def analyze():
    g = [json.loads(l) for l in open(OUT, encoding="utf-8")]
    allr = rows(); byid = {r["id"]: r for r in allr}
    print("split rows", len(split_rows()), "granite rows", len(g), "infra/None", sum(1 for x in g if x["granite"]["v"] is None))
    tot = {k: sum(1 for r in allr if r["gold"] == k) for k in "RSU"}
    stot = {k: sum(1 for x in g if x["gold"] == k) for k in "RSU"}
    print("gold totals (all 120)", tot, "gold on split rows", stot)
    def conf(x): return x["granite"]["v"] is True and x["granite"]["span"] is None
    for title, sub in (("split rows, all", g), ("split rows, sure-labelled", [x for x in g if not x["unsure"]])):
        for gname, guard in (("granite alone", lambda x: False), ("granite + guard 2+ words", lambda x: hits(x["thought"]) >= 2)):
            k = [x for x in sub if conf(x) and not guard(x)]
            n = {c: sum(1 for x in k if x["gold"] == c) for c in "RSU"}
            c = len(k) or 1
            print("%-26s %-24s confirmed %2d R %2d S %2d U %2d | false-res R/conf %3.0f%% (R+U %3.0f%%) | S kept %d/%d of S on split rows"
                  % (title, gname, len(k), n["R"], n["S"], n["U"], 100*n["R"]/c, 100*(n["R"]+n["U"])/c, n["S"], sum(1 for x in sub if x["gold"] == "S")))
    # whole-set panel: both-true rows (confirmed on span) + granite-confirmed splits, against all 120
    both = [r for r in allr if r["seats"]["falcon"]["v"] is True and r["seats"]["mixtral"]["v"] is True
            and (r["seats"]["falcon"]["span"] is None or r["seats"]["mixtral"]["span"] is None)]
    for gname, guard in (("panel+granite", lambda t: False), ("panel+granite+guard", lambda t: hits(t) >= 2)):
        k = [r for r in both if not guard(r["thought"])] + [byid[x["id"]] for x in g if conf(x) and not guard(x["thought"])]
        n = {c: sum(1 for r in k if r["gold"] == c) for c in "RSU"}
        c = len(k) or 1
        print("ALL 120 %-22s confirmed %2d R %2d S %2d U %2d | false-res R/conf %3.0f%% | S kept %d/%d" % (gname, len(k), n["R"], n["S"], n["U"], 100*n["R"]/c, n["S"], tot["S"]))

if __name__ == "__main__":
    if "--analyze" in sys.argv: analyze(); sys.exit()
    jp._LOG = D / "jp_scratch.jsonl"; jp._DATA = D
    with lab_env.isolate(db="empty", needs=("ramses",)) as _lab:
        asyncio.run(main())
