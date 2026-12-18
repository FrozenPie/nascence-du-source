"""J-5898 / D-1400: the prism still runs and logs, but no longer seeds the Frontier (PRISM_SEED_FRONTIER default False).
  python scripts/_test_J5898_prism_retire.py   # exit 0 = ALL OK. Temp-path stores only."""
import asyncio, json, sys, tempfile
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import curiosity_queue as cq, frontier as fr

tmp = Path(tempfile.mkdtemp(prefix="j5898_"))
cq._SHADOW = tmp / "shadow.jsonl"; cq._QUEUE = tmp / "q.jsonl"
fails = 0
def check(l, c):
    global fails
    print(("  ok   " if c else "  FAIL ") + l)
    fails += 0 if c else 1

calls = []
orig = fr.note_question
fr.note_question = lambda q, src: calls.append((q, src)) or True
async def call(urls, sysp, usr, **kw):
    return {"question": "Why does freezing water crack a sealed container?", "field": "physics"}
def run():
    cq._QUEUE.write_text("", encoding="utf-8")
    if cq._SHADOW.exists(): cq._SHADOW.unlink()
    cq.enqueue("gate_dissonance", "Frost split the lid of the water barrel again this mor",
               {"full_text": "Frost split the lid of the water barrel again this morning."})
    n = asyncio.run(cq.transform_and_seed(call, ["x"], limit=4))
    return n, [json.loads(l) for l in cq._SHADOW.read_text(encoding="utf-8").splitlines()]
try:
    check("default is retired (PRISM_SEED_FRONTIER False)", cq.PRISM_SEED_FRONTIER is False)
    n, rows = run()
    check("prism still ran and logged one row", n == 1 and len(rows) == 1)
    check("row is world_facing and seeded False", rows[0]["world_facing"] is True and rows[0]["seeded"] is False)
    check("note_question never called", calls == [])
    cq.PRISM_SEED_FRONTIER = True
    n, rows = run()
    check("rollback: seeds with source prism", calls and calls[0][1] == "prism" and rows[0]["seeded"] is True)
finally:
    fr.note_question = orig
print("ALL OK" if not fails else f"{fails} FAILED")
sys.exit(1 if fails else 0)
