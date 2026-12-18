"""J-4136 lab (Du down): run J-3122 arm C (percept-carrying prompt, fast mode) on the 90-tick J-3205 control sample
(non-union ticks, seed 3205) to find prompt-marked ticks outside the union. HTTP to judge hubs only; reads shadow logs read-only.
Writes docs/lab/J-4136_data/control_runs.jsonl. Resumes. Usage: run [--budget-min 60] [--workers 3]
"""
import argparse, json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lab_metaphor_union as U
import lab_J3122_percept_ab as P
from lab_J4128_arm_c_extend import fast
OUT = os.path.join(U.ROOT, "docs", "lab", "J-4136_data"); RUNS = os.path.join(OUT, "control_runs.jsonl")

def main(a):
    os.makedirs(OUT, exist_ok=True)
    ctl = [r for r in U._load_jsonl(U.UNION) if r.get("sources") == ["control_sample"]]
    ticks = {}
    for p in (P.SNAP, U.LIVE_SHADOW):
        for r in U._load_jsonl(p):
            if r.get("kind") == "tick": ticks.setdefault(r["ts"], r)
    done = {r["tick_ts"] for r in (U._load_jsonl(RUNS) if os.path.exists(RUNS) else []) if r.get("how") != "unavailable"}
    jobs = [r for r in ctl if r["tick_ts"] not in done]
    print(len(ctl), "control,", len(jobs), "to run", flush=True); t0 = time.time(); sysmsg = U.production_prompt(); n = [0]
    def work(r):
        if time.time() - t0 > a.budget_min * 60: return
        pl = (ticks.get(r["tick_ts"]) or {}).get("percept_lines")
        res = fast(sysmsg, P.user_C(r["passage"], pl)); res.update(arm="C", tick_ts=r["tick_ts"], has_percepts=bool(pl))
        with U._lock:
            open(RUNS, "a", encoding="utf-8").write(json.dumps(res, ensure_ascii=False) + "\n"); n[0] += 1
            if n[0] % 5 == 0: print(n[0], round(time.time() - t0), "s", flush=True)
    with ThreadPoolExecutor(a.workers) as ex: list(ex.map(work, jobs))
    print("done", n[0], round(time.time() - t0), flush=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--budget-min", type=float, default=60); ap.add_argument("--workers", type=int, default=3)
    main(ap.parse_args())
