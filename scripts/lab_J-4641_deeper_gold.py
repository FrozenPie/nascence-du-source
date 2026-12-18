"""J-4641: deeper gold-bank repeats for hermes3:8b and falcon3:7b on P-0037 Defeater (14) and P-0008 Critic (11).
Same prompts / settings as scripts/du_prompt_benchmark_suite.py (temp 0.3, num_ctx 8192, think False, JSON format).
Du must be down. Sequential calls, checkpoint every call to JSONL (resumable). Never changes a live seat."""
import json, sys, os, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import du_prompt_benchmark_suite as S

BASE = os.environ.get("J4641_BASE", "http://127.0.0.1:11433")
MODELS = os.environ.get("J4641_MODELS", "hermes3:8b,falcon3:7b").split(",")
REPEATS = int(os.environ.get("J4641_REPEATS", "8"))
OUT = Path(os.environ.get("J4641_OUT", "docs/lab/J-4641_data/J-4641_results.jsonl"))
MAXS = float(os.environ.get("J4641_MAX_SECONDS", "3000"))

active = S.check_du_running()
if active:
    raise SystemExit(f"BLOCKED: Du active: {active[0][:100]}")
fx = json.loads(S.FIXTURES_PATH.read_text(encoding="utf-8"))["fixtures"]
sel = [f for f in fx if f["regime"] in ("gold_bank_defeater", "gold_bank_travis_critic")]
OUT.parent.mkdir(parents=True, exist_ok=True)
done = set()
if OUT.exists():
    for line in OUT.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r.get("ok"):
            done.add((r["model"], r["fixture_id"], r["run_index"]))
t0 = time.time()
n = 0
for model in MODELS:
    for ri in range(REPEATS):
        for f in sel:
            if (model, f["fixture_id"], ri) in done:
                continue
            if time.time() - t0 > MAXS:
                print("TIME BUDGET HIT", flush=True); sys.exit(3)
            res = S.call_endpoint(BASE, model, "ollama", f["system_prompt"], f["user_prompt"],
                                  expect_json=True, num_ctx=8192, think=False, reasoning_effort="none", timeout=120)
            res.update({"model": model, "fixture_id": f["fixture_id"], "prompt_id": f["prompt_id"],
                        "gold_label": f["gold_label"], "run_index": ri})
            res.pop("placement", None)
            with OUT.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(res) + "\n")
            n += 1
            if n % 25 == 0:
                print(f"{n} calls, {time.time()-t0:.0f}s, last wall {res.get('wall_s')}", flush=True)
    S.unload_ollama_model(BASE, model)
print("DONE", n, "calls", round(time.time() - t0), "s", flush=True)
