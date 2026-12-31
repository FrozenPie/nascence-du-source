"""J-4570: rebuilt Q1 judge (enumerate ALL concrete details, then deterministic novelty check) and regrade of the
J-4125 180 groundings. Read-only on live data; reads copies. No core import, no live-store write (raw HTTP to the hub).
usage: python J-4570_regrade.py JUDGE_NAME controls|real"""
import asyncio, json, re, sys, os, time
sys.stdout.reconfigure(encoding="utf-8")
import aiohttp
LAB = "C:/Nascence/data/lab/ground_contract_lab/"; OUTD = "C:/Nascence/docs/lab/J-4570_data/"
JUDGES = {"cmdr7b": ("http://LAN-HOST:11441", "command-r7b"), "gemma4": ("http://127.0.0.1:11439", "gemma4:12b")}
CONTROLS = (
 "The spare key hangs on the third brass hook in the Hartley cellar, behind crate number 4417.",
 "Ingrid Solvang keeps the ledger in a tin box under the northern pier of Marrow Quay.",
 "The file is called quillfeather_manifest_9082.dat and it was last written on a Tuesday at 03:41.")
Q1V2 = ("You list details. GROUNDING is a note written about a short private THOUGHT. "
 "List EVERY specific concrete detail in the GROUNDING: each named object, place, person, animal, material, file name or number. "
 "Include details that restate or explain the THOUGHT as well as new ones; do not filter, list them all. "
 "Each item must be copied exactly from the GROUNDING, at most 12 words. List at most 15 items, last sentence of the GROUNDING included.\n"
 "Output ONLY JSON: {\"details\": [\"exact quote\", ...]}")
def norm(s): return " ".join(re.sub(r"[^a-z0-9' ]+", " ", (s or "").lower()).split())
def overlap(q, ins):
    nq, ni = norm(q), norm(ins)
    if len(nq) < 3 or not ni: return False
    if nq in ni or ni in nq: return True
    tq, ti = set(nq.split()), set(ni.split())
    return bool(tq) and len(tq & ti) / len(tq) >= 0.6
async def ask(sess, url, thought, grounding):
    user = f"THOUGHT:\n{thought}\n\nGROUNDING:\n{grounding}"
    payload = {"model": "judge", "stream": False, "format": "json",
               "messages": [{"role": "system", "content": Q1V2}, {"role": "user", "content": user}],
               "options": {"temperature": 0.0, "num_predict": 400}}
    for attempt in (0, 1):
        t0 = time.monotonic()
        try:
            async with sess.post(url + "/api/chat", json=payload, timeout=aiohttp.ClientTimeout(total=240)) as r:
                r.raise_for_status(); d = await r.json()
            v = json.loads((d.get("message") or {}).get("content") or "")
            det = v.get("details") if isinstance(v, dict) else None
            if isinstance(det, list): return [str(x) for x in det if isinstance(x, (str, int, float))], None, round(time.monotonic()-t0, 1)
            err = "parse"
        except asyncio.TimeoutError: err = "timeout"
        except aiohttp.ClientError: err = "http"
        except Exception as e: err = type(e).__name__
        if err == "http": break
    return None, err, round(time.monotonic()-t0, 1)
async def main():
    jn, mode = sys.argv[1], sys.argv[2]; url, model = JUDGES[jn]
    sample = {int(r["sid"]): r for r in map(json.loads, open("C:/Nascence/docs/lab/J-2888_data/sample.jsonl", encoding="utf-8"))}
    grades = [json.loads(l) for l in open(LAB + "J-4125_grades.jsonl", encoding="utf-8")]
    out = OUTD + f"{mode}_{jn}.jsonl"
    done = set()
    if os.path.exists(out): done = {json.loads(l)["key"] for l in open(out, encoding="utf-8")}
    items = []
    base = {(g["sid"], g["arm"]): g for g in grades if not g.get("control")}
    if mode == "controls":
        k = 0
        for g in grades:
            if g.get("control"):
                items.append((f"c{k}", base[(g["sid"], g["arm"])], CONTROLS[k % 3])); k += 1
    else:
        for g in grades:
            if not g.get("control") and g.get("grounding"): items.append((f"{g['sid']}_{g['arm']}", g, ""))
    n = fail = 0
    async with aiohttp.ClientSession() as sess:
        for key, g, ctl in items:
            if key in done: continue
            s = sample[int(g["sid"])]; thought = s["raw"]; shown = g["grounding"].rstrip() + (" " + ctl if ctl else "")
            det, err, el = await ask(sess, url, thought, shown)
            row = {"key": key, "sid": g["sid"], "arm": g["arm"], "stratum": g.get("stratum"), "judge": jn, "err": err, "elapsed": el, "n_details": None}
            if det is not None:
                src = norm(" ".join([thought, s.get("prev_raw") or "", s.get("about") or ""]))
                ng = norm(shown)
                ver = [d for d in det if len(norm(d)) >= 3 and norm(d) in ng]
                nov = [d for d in ver if norm(d) not in src]
                row.update(n_details=len(det), verified=len(ver), novel=nov[:15], inventing=bool(nov))
                if ctl: row["control_hit"] = any(overlap(d, ctl) for d in ver); row["control"] = ctl
            with open(out, "a", encoding="utf-8") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
            n += 1; fail += err is not None
            print(key, err, el, row.get("control_hit", row.get("inventing")), flush=True)
            if n == 20 and fail / n > 0.10: print("STOP: unavailable share", fail, n); return
asyncio.run(main())
