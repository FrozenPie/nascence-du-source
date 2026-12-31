"""Switch `refinery_batches`: over-window refinery clusters read in several calls. Fake models, lab_env empty DB."""
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import numpy as np
from core import refinery as rf, flow_switch, memory_levels as ml
from core.memory import store

sys.path.append("C:/Users/USER/.claude/skills/job-queue")
from lab_env import isolate

fails = 0


def check(ok, what):
    global fails
    fails += 0 if ok else 1
    print(("ok   " if ok else "FAIL ") + what)


VEC = np.array([1.0, 0.0])
store._embed = lambda t: VEC
store._blob_to_vec = lambda b: VEC
store._vec_to_blob = lambda v: b"v"
store._cosine = lambda a, b: 1.0
ml.source_fidelity = lambda insight, texts: 1.0
rf._greedy_clusters = lambda rows: [[(r, VEC) for r in reversed(list(rows))]]
URLS = ["http://127.0.0.1:11441"]
judged = []


async def fake_judge(text, shown, prior, total):
    judged.append((text, list(shown), prior))
    return {"supported": True, "err": None, "elapsed_s": 1.0, "hub": "fake", "why": None}


rf._judge_faithfulness = fake_judge


def run(n, size, switch=True, fail_at=None, partial_len=60, prior=False):
    calls = []
    judged.clear()

    async def call_json(urls, system, user, **kw):
        calls.append((system, user))
        if fail_at == len(calls):
            raise RuntimeError("model down")
        return {"insight": f"reading {len(calls)} " + "x" * partial_len}

    with isolate(db="empty", also=[(rf, ["_SHADOW_LOG", "_HISTORY_LOG", "_FAITH_LOG"]),
                                   (flow_switch, ["_SWITCH_F"])]) as lab:
        flow_switch._SWITCH_F.write_text(json.dumps({"refinery_batches": switch, "lineage": True}))
        flow_switch._reset_cache()
        with store._connect() as conn:
            for i in range(n):
                conn.execute("INSERT INTO memory_fragments (fragment_id, content, layer, relevance, importance, "
                             "timestamp, keywords, embedding, origin, kind) VALUES (?,?,'archive',0.5,0.5,?,'',?,"
                             "'subconscious_synthesis','self')",
                             (f"m{i:04d}", f"note{i:04d}. " + "y" * size + f" end{i:04d}.", 1000.0 + i, b"v"))
            if prior:
                conn.execute("INSERT INTO memory_fragments (fragment_id, content, layer, relevance, importance, "
                             "timestamp, keywords, embedding, origin) VALUES ('held','OLDHELD insight','archive',"
                             "0.5,0.5,1,'',?,'standing_insight')", (b"v",))
            conn.commit()
        stats = asyncio.run(rf.refine(call_json, URLS))
        with store._connect() as conn:
            q = lambda s: conn.execute(s).fetchone()[0]
            cold = q("SELECT COUNT(*) FROM memory_fragments WHERE cold=1")
            links = q("SELECT COUNT(*) FROM memory_links WHERE link_type='distilled_from'")
            insights = q("SELECT COUNT(*) FROM memory_fragments WHERE origin='standing_insight'")
    flow_switch._reset_cache()
    return stats, calls, cold, links, insights


def members_seen(calls):
    return [int(l[8:12]) for _, u in calls for l in u.splitlines() if l.startswith("  - note")]


st, calls, cold, links, ins = run(100, 370)
batches = [c for c in calls if c[1].count("  - note")]
check(len(batches) > 1 and len(calls) == len(batches) + 1, f"several batches and one combine ({len(calls)} calls)")
check(members_seen(calls) == list(range(100)), "every member once, oldest to newest")
check(all(u.count("  - note") == u.count(" end") for _, u in batches), "every member whole")
check((cold, links, ins) == (100, 100, 1), f"all cooled and linked, one insight {(cold, links, ins)}")
check([len(j[1]) for j in judged[:-1]] == [c[1].count("  - note") for c in batches]
      and len(judged[-1][1]) == len(batches), "judge graded each step against what it read")
room = (4096 - 300) * 3
check(all(len(s) + len(u) <= room for s, u in calls), "every writer call inside the window")

st, calls, cold, links, ins = run(600, 370, partial_len=600, prior=True)
combines = [u for _, u in calls if "MY PARTIAL READINGS" in u]
check(len(combines) > 1 and all(len(s) + len(u) <= room for s, u in calls), f"combine recurses ({len(combines)})")
check("OLDHELD" in combines[-1] and sum("OLDHELD" in u for _, u in calls) == 1, "earlier insight in last call only")
check((cold, links, ins) == (600, 600, 1), "recursion: all cooled, held insight evolved")

for at, name in ((1, "first batch"), (3, "later batch")):
    st, calls, cold, links, ins = run(100, 370, fail_at=at)
    check((len(calls), cold, links, ins) == (at, 0, 0, 0), f"{name} fails: nothing written or cooled")
n_calls = len(run(100, 370)[1])
st, calls, cold, links, ins = run(100, 370, fail_at=n_calls)
check((cold, links, ins) == (0, 0, 0), "combine fails: nothing written or cooled")
st, calls, cold, links, ins = run(5, 20000)
check((len(calls), cold, links, ins) == (0, 0, 0, 0), "member too big: no call, nothing cooled")
st, calls, cold, links, ins = run(100, 370, switch=False)
check(len(calls) == 0 and (cold, links) == (0, 0), "switch off: J-5975 never cuts to 8, the cluster stays warm")
st, calls, cold, links, ins = run(5, 100)
check(len(calls) == 1 and cold == 5, "cluster that fits: one call")

print("FAILURES", fails)
sys.exit(1 if fails else 0)
