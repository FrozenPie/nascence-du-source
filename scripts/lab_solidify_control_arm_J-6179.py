"""J-6179 (follow-up to J-5102): SOLIDIFY control arms judged by the current judge1 (gemma-4-26B, ll.BASE_URL).

Three arms per probation, one run, whole text: real window, the J-4365 5-day control, the J-5102 control2
(>=7 d, no same-theme overlap). Same builder as J-5102. Output docs/lab/J-6179_data/results_gemma26b.jsonl (resumable).
Usage: python scripts/lab_solidify_control_arm_J-6179.py [--build-only] [--limit N]
"""
import sys, json, time, asyncio, pathlib, argparse, importlib.util
HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("j5102", HERE / "lab_solidify_control_arm_J-5102.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)
base, ll = m.base, m.base.ll
OUT = base.ROOT / "docs" / "lab" / "J-6179_data"
OUT.mkdir(parents=True, exist_ok=True)
RES = OUT / "results_gemma26b.jsonl"


async def run(limit, build_only):
    assert ll.BASE_URL.endswith(":11442"), ll.BASE_URL
    probs = m.build()
    done = set()
    if RES.exists():
        done = {json.loads(l)["start"] for l in open(RES, encoding="utf-8") if l.strip()}
    todo = [p for p in probs if len(p["real"]) >= 4 and p["start"] not in done]
    todo.sort(key=lambda p: (p["event"] != "solidify", -p["start"]))
    print(f"probations {len(probs)}; with real>=4 {len(todo)+len(done)}; done {len(done)}; todo {len(todo)}", flush=True)
    with open(OUT / "build.jsonl", "w", encoding="utf-8") as f:
        for p in probs:
            f.write(json.dumps({"start": p["start"], "theme_key": m.theme_key(p["theme"]), "n_real": len(p["real"]),
                                "n_control": len(p["control"]), "control_offset_d": p["control_offset_d"],
                                "orig_control_same_theme": p["orig_control_same_theme"],
                                "control2_offset_d": p["control2_offset_d"], "n_control2": len(p["control2"])}) + "\n")
    if build_only:
        return
    for i, p in enumerate(todo[:limit]):
        t0 = time.time()
        row = {k: p[k] for k in ("start", "close", "event", "theme", "keystone", "control_offset_d",
                                 "control2_offset_d", "orig_control_same_theme")}
        bad = False
        for arm in ("real", "control", "control2"):
            th = p[arm]
            if len(th) < 4:
                row[arm] = None
                continue
            v = await ll._ask_integration_judge(ll.BASE_URL, p["held_pole"], p["excluded_pole"], th)
            if v is None:
                bad = True
                break
            row[arm] = {"gemma26b": v}
            row["n_" + arm] = len(th)
        if bad:
            print(f"unjudged, skipped: {p['start']}", flush=True)
            continue
        row["secs"] = round(time.time() - t0, 1)
        with open(RES, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        g = lambda a: (row[a] or {}).get("gemma26b", {}).get("integrated")
        print(f"[{i+1}/{len(todo)}] {p['event']:8s} real={g('real')} control={g('control')} control2={g('control2')} ({row['secs']}s)", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--build-only", action="store_true")
    ap.add_argument("--limit", type=int, default=999)
    a = ap.parse_args()
    asyncio.run(run(a.limit, a.build_only))
