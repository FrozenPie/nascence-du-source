"""Voice/deliberation bank generation for the hot-lane shakeup: one model per invocation, reuses the 11-18 suite's call_endpoint and frozen fixtures.
Fixtures: the 40 Stage-B deep-bank fixtures (P-0022 idle voice, P-0035 deliberation, P-0038 commitment scan, P-0039 condensed thought) + the 15 other A5 voice fixtures.
Output: docs/lab/moe_bench/voice/results_<tag>.json (suite result schema, run_index 0). Grading happens elsewhere, blind (scripts/voice_packets.py).
"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import du_prompt_benchmark_suite as S
ap = argparse.ArgumentParser(); ap.add_argument("--backend", choices=["ollama", "llama_server"], required=True); ap.add_argument("--base", required=True)
ap.add_argument("--model", required=True); ap.add_argument("--tag", required=True); ap.add_argument("--ctx", type=int, default=8192); ap.add_argument("--num-predict", type=int, default=350)
ap.add_argument("--bank", choices=["base", "bank2", "both"], default="base", help="base = the 55 frozen fixtures; bank2 = scripts/voice_bank_grow.py fixtures (J-5035); both = 155")
a = ap.parse_args()
fx = json.loads(S.FIXTURES_PATH.read_text(encoding="utf-8"))["fixtures"]
sel = [f for f in fx if f["regime"] == "stage_b_deep_bank" or f["archetype"] == "A5_voice_imagination_prose"]
BANK2 = Path(__file__).resolve().parent.parent / "docs" / "lab" / "moe_bench" / "voice" / "bank2_fixtures.json"
if a.bank == "base":
    pass
else:
    b2 = json.loads(BANK2.read_text(encoding="utf-8"))["fixtures"] if BANK2.exists() else sys.exit(f"{BANK2} missing: run scripts/voice_bank_grow.py first")
    sel = b2 if a.bank == "bank2" else sel + b2
out = Path(__file__).resolve().parent.parent / "docs" / "lab" / "moe_bench" / "voice" / f"results_{a.tag}.json"
rows = []
import time, urllib.request
def ls_call(f):
    body = {"model": a.model, "temperature": 0.3, "max_tokens": a.num_predict, "chat_template_kwargs": {"enable_thinking": False},
            "messages": [{"role": "system", "content": f.get("system_prompt") or "You are Du's cognitive station. Follow the prompt instructions carefully."},
                         {"role": "user", "content": f.get("user_prompt") or ""}]}
    if "gpt-oss" in a.model: body["reasoning_effort"] = "low"
    t0 = time.time()
    try:
        d = json.loads(urllib.request.urlopen(urllib.request.Request(a.base + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=300).read().decode())
        m = d["choices"][0]["message"]; c = (m.get("content") or "").strip()
        return {"ok": True, "wall_s": round(time.time() - t0, 2), "content": c, "output_tokens": (d.get("usage") or {}).get("completion_tokens"), "thinking_chars": len(m.get("reasoning_content") or "")}
    except Exception as e:
        return {"ok": False, "error": repr(e)[:140], "wall_s": round(time.time() - t0, 2)}
for i, f in enumerate(sel):
    r = ls_call(f) if a.backend == "llama_server" else S.call_endpoint(base_url=a.base, model=a.model, backend=a.backend, system_prompt=f.get("system_prompt") or "You are Du's cognitive station. Follow the prompt instructions carefully.",
                        user_prompt=f.get("user_prompt") or "", expect_json=f["archetype"] in ("A1_classifiers_routers", "A2_judges_evaluators", "A6_drills_knowledge"),
                        num_ctx=a.ctx, num_predict=a.num_predict, think=False, reasoning_effort="none")
    r.pop("placement", None)
    r.update({"model": a.model, "fixture_id": f["fixture_id"], "prompt_id": f["prompt_id"], "archetype": f["archetype"], "regime": f["regime"], "run_index": 0})
    rows.append(r); print(i + 1, len(sel), f["fixture_id"], r.get("ok"), r.get("wall_s"), flush=True)
    if (i + 1) % 10 == 0 or i + 1 == len(sel): out.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
if a.backend == "ollama": S.unload_ollama_model(a.base, a.model)
