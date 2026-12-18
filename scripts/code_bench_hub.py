"""Run the code_bench.py bank against a Du hub (nascence_cpu_server.py or Ollama style /api/chat, no /v1).

Separate wrapper so code_bench.py stays untouched: it imports the task list T, extract_code and run_task from it.
The request body mirrors what core/model_client.py sends to these hubs (think false, stream false, options with
temperature / num_predict / num_ctx, keep_alive), so the numbers describe the path Du actually uses. One request at
a time. A transport error or timeout is kept as a row with transport=True; it is counted apart from a wrong answer.

The hub reports eval_count == num_predict when generation hit the cap, so that is used as the "length" marker.
Reasoning models (deepseek-r1) put <think>...</think> inside `content`: it is stripped before code extraction and
its size is reported as reasoning_chars. An unterminated <think> block (cut by the cap) counts as all reasoning.

    python scripts/code_bench_hub.py --base-url http://LAN-HOST:11437 --out docs/lab/moe_bench/ramses/granite.json
"""
import argparse, json, os, re, sys, time, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import code_bench as cb  # noqa: E402

SYS = "You are a careful programmer. Reply with one fenced code block containing the complete solution, then at most two sentences."


def get_json(url, timeout=15):
    return json.load(urllib.request.urlopen(url, timeout=timeout))


def split_think(text):
    """-> (visible_text, reasoning_chars)"""
    reasoning = 0
    m = re.search(r"<think>(.*?)</think>", text, re.S)
    while m:
        reasoning += len(m.group(1))
        text = text[:m.start()] + text[m.end():]
        m = re.search(r"<think>(.*?)</think>", text, re.S)
    if "<think>" in text:                      # unterminated: cut off mid-thought
        i = text.index("<think>")
        reasoning += len(text) - i
        text = text[:i]
    if "</think>" in text:                     # template put the opening tag in the prompt
        i = text.index("</think>")
        reasoning += i
        text = text[i + len("</think>"):]
    return text, reasoning


def call(base, model, prompt, max_tokens, timeout, ctx):
    body = {"model": model, "stream": False, "think": False, "keep_alive": "2h",
            "messages": [{"role": "system", "content": SYS}, {"role": "user", "content": prompt}],
            "options": {"temperature": 0.0, "num_predict": max_tokens, "num_ctx": ctx}}
    req = urllib.request.Request(base.rstrip("/") + "/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        j = json.load(r)
    return j, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--max-tokens", type=int, default=2048); ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--ctx", type=int, default=4096, help="num_ctx sent (hubs fix it at launch and ignore it)")
    ap.add_argument("--only", default=""); ap.add_argument("--meta", default="{}")
    a = ap.parse_args()
    model = get_json(a.base_url.rstrip("/") + "/api/tags")["models"][0]["name"]
    print("hub", a.base_url, "model", model, flush=True)
    rows = []
    for tid, lang, prompt, tests in cb.T:
        if a.only and a.only not in tid:
            continue
        try:
            j, wall = call(a.base_url, model, prompt, a.max_tokens, a.timeout, a.ctx)
        except Exception as e:  # transport: connection, HTTP status, timeout
            rows.append({"id": tid, "pass": False, "transport": True, "error": repr(e)[:300]})
            print(tid, "TRANSPORT-FAIL", repr(e)[:120], flush=True)
            continue
        raw = (j.get("message") or {}).get("content") or ""
        visible, reasoning = split_think(raw)
        n_out = j.get("eval_count")
        ok, detail = cb.run_task(tid, lang, cb.extract_code(visible), tests)
        rows.append({"id": tid, "pass": ok, "transport": False, "wall_s": round(wall, 2),
                     "prompt_tokens": j.get("prompt_eval_count"), "completion_tokens": n_out,
                     "finish": "length" if (n_out is not None and n_out >= a.max_tokens) else "stop",
                     "reasoning_chars": reasoning, "reply_chars": len(visible),
                     "detail": "" if ok else detail, "code": cb.extract_code(visible)[:3000], "reply_head": visible[:300]})
        print(tid, "PASS" if ok else "FAIL", round(wall, 1), n_out, flush=True)
    p = sum(r["pass"] for r in rows); tf = sum(1 for r in rows if r.get("transport"))
    res = {"meta": json.loads(a.meta), "hub": a.base_url, "model": model, "max_tokens": a.max_tokens, "timeout_s": a.timeout,
           "passed": p, "n": len(rows), "transport_failures": tf,
           "label": "inferred (screening, 15-task bank, one run, temp 0)", "rows": rows}
    json.dump(res, open(a.out, "w"), indent=1)
    print(f"{p}/{len(rows)} passed, {tf} transport failures", flush=True)


if __name__ == "__main__":
    main()
