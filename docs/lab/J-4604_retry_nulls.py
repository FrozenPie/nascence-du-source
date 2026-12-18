"""J-4604: re-judge only the condensed-thought twin rows whose verdicts were all-null (J-4581 timeouts). Reuses
scripts/judge_condensed_thought.py judge_one unchanged; appends to the same verdict log. Concurrency 1, 6-null breaker."""
import sys, json, asyncio, collections
sys.path.insert(0, "C:/Nascence"); sys.path.insert(0, "C:/Nascence/scripts")
import judge_condensed_thought as J
from core import shadow_log
rows = [json.loads(l) for l in open(J.VERDICTS, encoding="utf-8") if l.strip()]
st = collections.defaultdict(list)
for r in rows: st[r["row_id"]].append(r)
full = {k for k, v in st.items() if any(all(x.get(q) is not None for q in J._KEYS) for x in v)}
todo = [k for k in st if k not in full and not str(k).startswith("ctl_")]
shadow = {r["row_id"]: r for r in J._read(J.SHADOW) if r.get("row_id")}
its = [{"row_id": k, "control": None, "expect": None, "seed": shadow[k].get("seed", ""),
        "words": shadow[k]["twin"].get("words", "")} for k in todo if k in shadow and "twin" in shadow[k]]
its += [{"row_id": f"ctl_{n}_J4604_{i}", "control": n, "expect": e, "seed": s, "words": w}
        for i, (n, s, w, e) in enumerate(J.CONTROLS)]
print("todo", len(its), flush=True)
async def main():
    dead = 0
    for it in its:
        r = await J.judge_one(it)
        shadow_log.append(J.VERDICTS, r)
        print(json.dumps({k: r.get(k) for k in ("row_id", "control", *J._KEYS)}, ensure_ascii=False), flush=True)
        dead = dead + 1 if all(r.get(k) is None for k in J._KEYS) else 0
        if dead >= 6: print("breaker: 6 null in a row, stop"); return
asyncio.run(main())
