"""Speed at Du's real prompt shapes (docs/staged/moe_seat_benchmark.md section 3), one model per invocation.

Shapes (target input tokens): 560 (judge/defeater), 1900 (idle thought), 4000 (condensed thought max). Real prose slices of docs/ROADMAP.md fill the prompt,
a different slice each repetition so a prefix cache cannot help. Output cap 128 tokens, temperature 0. rep0 is cold-ish (right after load), later reps warm.
Reports per shape: prompt tokens actually counted by the server, prefill tok/s, decode tok/s, time-to-first-token proxy (load + prompt eval), total wall.
Backends: --backend ollama (/api/chat; durations from the reply), --backend openai (llama-server /v1/chat/completions; `timings` block from the reply).
"""
import argparse, json, statistics as st, time, urllib.request
from pathlib import Path

TEXT = (Path(__file__).resolve().parent.parent / "docs" / "ROADMAP.md").read_text(encoding="utf-8", errors="replace")
SHAPES = [560, 1900, 4000]


def slice_for(tokens, rep):
    n = int(tokens * 3.7); start = (rep * 7919 * 13) % max(1, len(TEXT) - n - 1)
    return TEXT[start:start + n]


def post(url, payload, timeout):
    req = urllib.request.Request(url, json.dumps(payload).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def one(a, tokens, rep):
    user = "Read this excerpt, then answer in two sentences what it is mostly about.\n\n" + slice_for(tokens, rep)
    msgs = [{"role": "system", "content": "You are a concise assistant."}, {"role": "user", "content": user}]
    t0 = time.time()
    try:
        if a.backend == "ollama":
            body = {"model": a.model, "stream": False, "keep_alive": "5m", "think": False, "messages": msgs,
                    "options": {"temperature": 0, "num_predict": 128, "num_ctx": a.ctx}}
            try:
                d = post(a.base + "/api/chat", body, a.timeout)
            except urllib.error.HTTPError as e:
                if e.code == 400: body.pop("think"); d = post(a.base + "/api/chat", body, a.timeout)
                else: raise
            wall = time.time() - t0
            pe, pd = d.get("prompt_eval_count") or 0, (d.get("prompt_eval_duration") or 1) / 1e9
            ge, gd = d.get("eval_count") or 0, (d.get("eval_duration") or 1) / 1e9
            return {"prompt_tokens": pe, "prefill_tps": round(pe / pd, 1), "decode_tps": round(ge / gd, 1) if ge else None, "gen_tokens": ge,
                    "ttft_s": round((d.get("load_duration") or 0) / 1e9 + pd, 2), "wall_s": round(wall, 2)}
        body = {"model": a.model, "temperature": 0, "max_tokens": 128, "messages": msgs, "chat_template_kwargs": {"enable_thinking": False}}
        d = post(a.base + "/v1/chat/completions", body, a.timeout); wall = time.time() - t0; tm = d.get("timings") or {}
        return {"prompt_tokens": tm.get("prompt_n"), "prefill_tps": round(tm.get("prompt_per_second") or 0, 1),
                "decode_tps": round(tm.get("predicted_per_second") or 0, 1), "gen_tokens": tm.get("predicted_n"),
                "ttft_s": round((tm.get("prompt_ms") or 0) / 1000, 2), "wall_s": round(wall, 2)}
    except Exception as e:
        return {"error": repr(e)[:150], "wall_s": round(time.time() - t0, 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["ollama", "openai"], required=True); ap.add_argument("--base", required=True)
    ap.add_argument("--model", required=True); ap.add_argument("--out", required=True); ap.add_argument("--ctx", type=int, default=8192)
    ap.add_argument("--reps", type=int, default=4); ap.add_argument("--timeout", type=int, default=600); ap.add_argument("--meta", default="{}")
    a = ap.parse_args()
    res = {"model": a.model, "backend": a.backend, "ctx": a.ctx, "meta": json.loads(a.meta), "shapes": {}}
    for tok in SHAPES:
        rows = [one(a, tok, r) for r in range(a.reps)]
        warm = [r for r in rows[1:] if "error" not in r]
        res["shapes"][str(tok)] = {"rows": rows,
            "warm_median": {k: round(st.median([r[k] for r in warm if r.get(k) is not None]), 2) for k in ("prefill_tps", "decode_tps", "ttft_s", "wall_s") if any(r.get(k) is not None for r in warm)} if warm else None,
            "errors": sum(1 for r in rows if "error" in r)}
        print(a.model, tok, res["shapes"][str(tok)]["warm_median"], flush=True)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    if a.backend == "ollama":
        try: post(a.base + "/api/generate", {"model": a.model, "keep_alive": 0, "prompt": ""}, 60)
        except Exception: pass


if __name__ == "__main__":
    main()
