"""J-4606 step 1: Du's REAL recall (core.memory.store.retrieve) on an isolated COPY of nascence.db, same six seeds as
answer_key.json. Lab only. Run from the worktree: run_real_recall.py <volumes folder (read-only)> <out dir>.
import core BEFORE lab_env; isolate() redirects store.DB_PATH to a copy, nothing live is written."""
import json, os, sys, time, hashlib
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
WT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, WT)
import core  # noqa: E402
from core.memory import store  # noqa: E402
assert os.path.abspath(core.__file__).startswith(WT), core.__file__
sys.path.insert(1, "C:/Users/USER/.claude/skills/job-queue")
from lab_env import isolate  # noqa: E402
sys.path.insert(2, os.path.dirname(os.path.abspath(__file__)))
import routes as R  # noqa: E402

VOL, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
KEY = json.load(open(os.path.join(HERE, "answer_key.json"), encoding="utf-8"))
LIVE = "C:/Nascence/data/memory/nascence.db"
live_before = (os.path.getsize(LIVE), os.path.getmtime(LIVE))

world = {}
with open(os.path.join(VOL, "world.jsondu"), encoding="utf-8") as f:
    for line in f:
        if line.startswith("{"):
            r = json.loads(line)
            if r.get("id") in {c["hyp"] for c in KEY["cases"]}:
                world[r["id"]] = r


def seed_text(c):
    """A query text a caller could really hand retrieve. Hypothesis: its own text. Observation: the observation
    rendered as a plain sentence (this names the object, so it is NOT word-free; stated in the report)."""
    if c["hyp_text"] != "(observation seed)":
        return c["hyp_text"]
    b = world[c["hyp"]]["body"]
    feats = ", ".join("%s %s" % (k.replace("_", " "), v) for k, v in (b.get("features") or {}).items())
    return "I %s at the %s: %s" % (b.get("action", "look"), c["object"].replace("obj:garden_", "").replace("_", " "), feats)


lab = R.Lab(VOL)
res = {"cases": []}
t0 = time.time()
with isolate(db="copy") as lab_dir:
    assert str(store.DB_PATH) != LIVE.replace("/", "\\") and "_lab" in str(store.DB_PATH), store.DB_PATH
    store._embed("warmup")
    res["db_copy"] = str(store.DB_PATH)
    for c in KEY["cases"]:
        q = seed_text(c)
        key = set(k.split(":", 1)[1] for k in c["key"])
        row = {"word": c["word"], "query": q, "n_key": len(key)}
        for limit in (8, 50):
            t1 = time.time()
            got = store.retrieve([], [], time_bias="all", limit=limit, query_text=q)
            ids = [g.fragment_id for g in got]
            row["retrieve_%d" % limit] = {"n": len(ids), "hits": len([i for i in ids if i in key]), "ids": ids,
                                          "layers": [g.layer for g in got], "ms": round((time.time() - t1) * 1000),
                                          "text": {g.fragment_id: g.content[:260] for g in got}}
        res["cases"].append(row)
res["elapsed_s"] = round(time.time() - t0)
live_after = (os.path.getsize(LIVE), os.path.getmtime(LIVE))
res["live_db_size_mtime_before"] = live_before
res["live_db_size_mtime_after"] = live_after
os.makedirs(OUT, exist_ok=True)
json.dump(res, open(os.path.join(OUT, "real_recall.json"), "w", encoding="utf-8"), indent=1)
for r in res["cases"]:
    print(r["word"], "key", r["n_key"], "| q:", r["query"][:50], "| r8 hits", r["retrieve_8"]["hits"], "/", r["retrieve_8"]["n"], "| r50 hits", r["retrieve_50"]["hits"], "/", r["retrieve_50"]["n"], r["retrieve_50"]["ms"], "ms")
print("live db before/after", live_before, live_after)
