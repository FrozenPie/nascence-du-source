"""J-3783 judge arm: the J-3323 v2 judge on the re-seat window and the pre-swap control, with WHOLE texts
(the script's own judge_one slices input/take/synthesis; both arms are re-judged here so they stay like for like).
Read-only on data/. Usage: J-3783_judge.py <repo_root> <out_dir> <falcon|gemma26>"""
import json
import sys
import time
import urllib.request
from pathlib import Path

repo, out_dir, arm = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
sys.path.insert(0, str(repo / "scripts"))
import take_integration_baseline as tib  # noqa: E402

ARMS = {"falcon": ("http://127.0.0.1:11440", "falcon3:7b"),
        "gemma26": ("http://127.0.0.1:11442", "gemma-4-26b-a4b")}
url, model = ARMS[arm]
sizes = []


def judge_one(u, m, take_txt, syn, raw_input="", timeout=600):
    user = "\n".join(["INPUT:", raw_input, "", "TAKE:", take_txt, "", "SYNTHESIS:", syn])
    sizes.append((len(user), len(raw_input), len(take_txt), len(syn)))
    msgs = [{"role": "system", "content": tib.JUDGE_SYSTEM}, {"role": "user", "content": user}]
    if arm == "falcon":
        path, payload = "/api/chat", {"model": m, "stream": False, "format": "json", "messages": msgs,
                                      "options": {"temperature": 0.0, "num_predict": 200}}
    else:
        path, payload = "/v1/chat/completions", {"model": m, "messages": msgs, "temperature": 0.0, "max_tokens": 300,
                                                 "response_format": {"type": "json_object"},
                                                 "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(u + path, data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        msg = body.get("message") if arm == "falcon" else body["choices"][0]["message"]
        obj = json.loads((msg or {}).get("content", ""))
        rel = obj.get("relation") if isinstance(obj, dict) else None
        ok = rel in tib._RELS
        return {"relation": rel if ok else None, "item": obj.get("item"), "why": obj.get("why"),
                "s": round(time.monotonic() - t0, 1)}
    except Exception as exc:
        return {"relation": None, "item": None, "why": "ERR %r" % (exc,), "s": round(time.monotonic() - t0, 1)}


tib.judge_one = judge_one
split = tib._ts("2026-08-20", 0)
windows = {"reseat": (tib._ts("2026-11-07", 0), 1e12), "preswap": (0, split)}
out_dir.mkdir(parents=True, exist_ok=True)
for name, (lo, hi) in windows.items():
    rows = []
    with open(tib.LIVE_EXEC, encoding="utf-8") as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if lo <= (r.get("ts") or 0) < hi:
                row = tib.analyse_row(r, split)
                if row:
                    rows.append(row)
    tib.add_controls(rows)
    tag = "%s_whole_%s" % (name, arm)
    j = tib.run_judge(rows, url, model, 60, 12, partial=out_dir / ("judge_results_%s.partial.json" % tag))
    (out_dir / ("judge_results_%s.json" % tag)).write_text(json.dumps(j, ensure_ascii=False, indent=1), encoding="utf-8")
    s = tib.judge_summary(j)
    (out_dir / ("judge_summary_%s.json" % tag)).write_text(json.dumps(s, indent=1), encoding="utf-8")
    (out_dir / ("judge_results_%s.partial.json" % tag)).unlink(missing_ok=True)
    print(tag, "rows", len(rows), json.dumps(s))
    errs = [x["why"] for x in j["real"] + j["controls"] if x["relation"] is None]
    print("  unparsed", len(errs), errs[:2])
print("max chars user/input/take/syn", [max(v) for v in zip(*sizes)],
      "over_old_cuts input/take/syn", sum(a > 600 for _, a, _, _ in sizes), sum(a > 900 for _, _, a, _ in sizes),
      sum(a > 900 for *_, a in sizes), "of", len(sizes))
