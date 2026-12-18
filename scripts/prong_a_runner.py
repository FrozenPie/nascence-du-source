"""Prong A (quality) runner for the MoE seat / hot-lane shakeup: two existing gold banks, one model per invocation.

  Defeater  P-0037  14 gold cases (3 legitimate / 11 illegitimate), prompt+cases imported from scripts/model_tier_judge_defeater_lab.py
  Pursuits  P-0100  J-2996 gold pairs (label A = advances; R/T = does not), prompt+pairs imported from scripts/j2996_pursuit_gold_replay.py (variant V0 = live prompt; 'unsure' pairs dropped)

Scoring follows the 11-18 report: majority vote over RUNS runs per case, always-negative baseline, constant-answer collapse, format-ok rate, median wall.
Per-case outputs are kept (for an agreement matrix later). Labelled inferred: banks are 10-14 cases, one case is within noise.
Backends: --backend ollama (/api/chat on --base) or --backend openai (llama-server /v1/chat/completions).
Writes only to --out-dir. Never imports from or writes to Du's stores; no model is loaded or unloaded except the one named (Ollama model unloaded at the end).

    python scripts/prong_a_runner.py --backend ollama --base http://127.0.0.1:11433 --model qwen3.5:9b --tag qwen35_9b --out-dir docs/lab/moe_bench/prong_a
"""
import argparse, json, os, statistics as st, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT))
import model_tier_judge_defeater_lab as DEF   # CASES, _judge_sys, _user_string, _parse
import j2996_pursuit_gold_replay as PUR       # SYS_LIVE, user_for, load_gold


def post(url, payload, timeout):
    req = urllib.request.Request(url, json.dumps(payload).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def ask(a, system, user):
    t0 = time.time()
    try:
        if a.backend == "ollama":
            body = {"model": a.model, "stream": False, "keep_alive": "10m", "format": "json", "think": False,
                    "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                    "options": {"temperature": a.temp, "num_predict": a.max_tokens, "num_ctx": a.ctx}}
            try:
                d = post(a.base + "/api/chat", body, a.timeout)
            except urllib.error.HTTPError as e:
                if e.code == 400:  # model without a thinking switch
                    body.pop("think"); d = post(a.base + "/api/chat", body, a.timeout)
                else:
                    raise
            m = d.get("message") or {}
            return {"ok": True, "wall": round(time.time() - t0, 2), "raw": m.get("content") or "", "gen_tok": d.get("eval_count")}
        body = {"model": a.model, "temperature": a.temp, "max_tokens": a.max_tokens, "chat_template_kwargs": {"enable_thinking": False},
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        d = post(a.base + "/v1/chat/completions", body, a.timeout)
        return {"ok": True, "wall": round(time.time() - t0, 2), "raw": d["choices"][0]["message"].get("content") or "",
                "gen_tok": (d.get("usage") or {}).get("completion_tokens")}
    except Exception as e:
        return {"ok": False, "why": repr(e)[:150], "wall": round(time.time() - t0, 2)}


def score_bank(rows, key, neg_label_fn):
    """rows: [{gold(bool), runs:[{ok,parsed}]}]; key = JSON key holding the bool answer."""
    maj, gold, n_ans, n_tot, walls, errs = [], [], 0, 0, [], 0
    for c in rows:
        votes = []
        for r in c["runs"]:
            n_tot += 1
            if not r.get("ok"): errs += 1; continue
            walls.append(r["wall"]); p = r.get("parsed")
            if isinstance(p, dict) and key in p:
                n_ans += 1; votes.append(bool(p[key]))
        if votes:
            maj.append(sum(votes) > len(votes) / 2); gold.append(c["gold"])
    n = len(maj); acc = sum(a == g for a, g in zip(maj, gold)) / n if n else 0.0
    neg = sum(1 for g in gold if g is False); pos = n - neg
    return {"n_cases_scored": n, "accuracy": round(acc, 3), "correct": sum(a == g for a, g in zip(maj, gold)),
            "always_false_baseline": round(neg / n, 3) if n else None, "always_true_baseline": round(pos / n, 3) if n else None,
            "constant_answer": (len(set(maj)) == 1) if maj else None,
            "true_recall": round(sum(1 for a, g in zip(maj, gold) if g and a) / pos, 3) if pos else None,
            "false_recall": round(sum(1 for a, g in zip(maj, gold) if (not g) and (not a)) / neg, 3) if neg else None,
            "format_ok_rate": round(n_ans / n_tot, 3) if n_tot else 0.0, "transport_errors": errs,
            "median_wall_s": round(st.median(walls), 2) if walls else None,
            "answers": "".join("T" if a else "F" for a in maj), "gold": "".join("T" if g else "F" for g in gold)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["ollama", "openai"], required=True); ap.add_argument("--base", required=True)
    ap.add_argument("--model", required=True); ap.add_argument("--tag", required=True); ap.add_argument("--out-dir", required=True)
    ap.add_argument("--ctx", type=int, default=8192); ap.add_argument("--max-tokens", type=int, default=150)
    ap.add_argument("--temp", type=float, default=0.2); ap.add_argument("--timeout", type=int, default=240)
    ap.add_argument("--runs", type=int, default=3); ap.add_argument("--meta", default="{}")
    a = ap.parse_args()
    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    res = {"model": a.model, "tag": a.tag, "backend": a.backend, "ctx": a.ctx, "max_tokens": a.max_tokens, "temp": a.temp, "runs": a.runs,
           "meta": json.loads(a.meta), "label": "inferred (10-14 case banks)"}

    dsys = DEF._judge_sys(); drows = []
    for c in DEF.CASES:
        runs = []
        for _ in range(a.runs):
            r = ask(a, dsys, DEF._user_string(c)); r["parsed"] = DEF._parse(r.get("raw", "")) if r.get("ok") else None; runs.append(r)
        drows.append({"src": c["src"], "gold": c["gold"], "runs": runs}); print("defeater", c["src"], flush=True)
    res["defeater"] = score_bank(drows, "legitimate", None); res["defeater_cases"] = drows

    prows = []
    for r0 in PUR.load_gold():
        if r0.get("unsure"): continue
        runs = []
        for _ in range(a.runs):
            r = ask(a, PUR.SYS_LIVE, PUR.user_for("V0", r0)); r["parsed"] = DEF._parse(r.get("raw", "")) if r.get("ok") else None; runs.append(r)
        prows.append({"gid": r0["gid"], "gold_label": r0["gold"], "gold": r0["gold"] == "A", "runs": runs}); print("pursuit", r0["gid"], flush=True)
    res["pursuits"] = score_bank(prows, "advances", None); res["pursuit_cases"] = prows

    if a.backend == "ollama":
        try: post(a.base + "/api/generate", {"model": a.model, "keep_alive": 0, "prompt": ""}, 60)
        except Exception: pass
    with open(out / f"{a.tag}.json", "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False)
    d, p = res["defeater"], res["pursuits"]
    print(f"RESULT {a.tag}: defeater {d['correct']}/{d['n_cases_scored']} (base {d['always_false_baseline']}, const {d['constant_answer']}, fmt {d['format_ok_rate']}, med {d['median_wall_s']}s) | "
          f"pursuits {p['correct']}/{p['n_cases_scored']} (base {p['always_false_baseline']}, const {p['constant_answer']}, fmt {p['format_ok_rate']})", flush=True)


if __name__ == "__main__":
    main()
