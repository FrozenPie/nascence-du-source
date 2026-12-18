"""J-4431: set_down judge null test. Own goal vs 3 shuffled goals, fixed seed. Read-only on live data."""
import sys, json, random, asyncio, time, os, tempfile
sys.path.insert(0, "C:/Nascence")
from core import judge_panel as jp, goal_offer as go  # core BEFORE any env patching
from pathlib import Path
scratch = Path(sys.argv[1]); scratch.mkdir(parents=True, exist_ok=True)
jp._LOG = scratch / "jp_log.jsonl"; jp._INPUTS_LOG = scratch / "jp_inputs.jsonl"; jp._DATA = scratch
N = int(sys.argv[2]) if len(sys.argv) > 2 else 57
allrows = [json.loads(l) for l in open("C:/Nascence/data/logs/goal_set_down.jsonl", encoding="utf-8")]
rows = allrows[:N]
rows = [r for r in rows if not go._thin(r["goal"], r["note"])]
rng = random.Random(4431)
out = scratch / "results.jsonl"
done = set()
if out.exists():
    for l in out.read_text(encoding="utf-8").splitlines():
        d = json.loads(l); done.add((d["i"], d["arm"], d["goal_id"]))
sem = asyncio.Semaphore(8)
async def ask(i, arm, goal_id, goal, note):
    if (i, arm, goal_id) in done: return
    user = f"THE THING IT WAS HOLDING: {goal}\n\nITS NOTE ON PUTTING IT DOWN: {note}"
    async with sem:
        d = await jp.rule_detail(go.SET_DOWN_JUDGE_SYS, user, "genuine", context=f"J-4431:{arm}")
    rec = {"i": i, "arm": arm, "goal_id": goal_id, "verdict": d.get("verdict"), "how": d.get("how"), "why": (d.get("why") or "")[:200]}
    with open(out, "a", encoding="utf-8") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
async def main():
    tasks = []
    for i, r in enumerate(rows):
        others = [x for x in allrows if x["goal"] != r["goal"]]
        picks = rng.sample(others, 3)
        tasks.append(ask(i, "own", r["id"], r["goal"], r["note"]))
        for p in picks: tasks.append(ask(i, "shuf", p["id"], p["goal"], r["note"]))
    await asyncio.gather(*tasks)
asyncio.run(main())
