"""J-5104 (from F-5893 / F-4972): hot-lane option-ORDER replay for the live Critic (P-0008) and Executive (P-0009).

Question: does the Critic's verdict change when ONLY the pre-filled value in its reply schema is flipped
('"approved": true' -> '"approved": false'), and does the Executive's response_type change when ONLY the listed order of
its six options is reversed ('answer|question|...|silence' -> 'silence|decline|...|answer')?

Cases are the REAL captured system/user prompts from data/training/critic.jsonl and executive.jsonl (read-only).
Each case is asked three times against the hot lane :11433 (llama-server, qwen3.5:9b blob): A = original, A2 = original
again (noise floor: same prompt, different seed), B = flipped / reversed. think=False (the production default),
production temperatures (critic 0.2, executive 0.4), production max_tokens x2 for headroom.
Never writes Du's data/. Local lane only (refuses any non-loopback URL). Writes only --out.

    python scripts/lab_J5104_critic_exec_order.py run --out docs/lab/J-5104_data/runs.jsonl
    python scripts/lab_J5104_critic_exec_order.py report --out docs/lab/J-5104_data/runs.jsonl
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
import time
import urllib.request
from collections import Counter
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
URL = "http://127.0.0.1:11433"
OPTS = ["answer", "question", "reflection", "challenge", "decline", "silence"]
OPT_ORIG = "answer|question|reflection|challenge|decline|silence"
OPT_REV = "|".join(reversed(OPTS))


def _rows(p: Path):
    out = []
    with open(p, encoding="utf-8") as fh:
        for ln in fh:
            ln = ln.strip()
            if ln:
                try:
                    out.append(json.loads(ln))
                except Exception:
                    pass
    return out


def build_cases(n_per: int, seed: int = 5104) -> list:
    rnd = random.Random(seed)
    tr = ROOT / "data" / "training"
    cases = []
    crit = [r for r in _rows(tr / "critic.jsonl")[-1500:] if isinstance(r.get("output"), dict)
            and r["system_prompt"].count('"approved": true') == 1]
    rej = [r for r in crit if not r["output"].get("approved", True)]
    app = [r for r in crit if r["output"].get("approved", True)]
    pick = rnd.sample(rej, min(n_per // 2, len(rej))) + rnd.sample(app, min(n_per - n_per // 2, len(app)))
    for r in pick:
        cases.append({"station": "P-0008", "key": f"{r['cycle_id'][:8]}@{float(r['ts']):.0f}", "input_type": r["input_type"],
                      "logged": bool(r["output"].get("approved", True)), "system": r["system_prompt"],
                      "user": r["user_prompt"], "system_b": r["system_prompt"].replace('"approved": true', '"approved": false'),
                      "max_tokens": 1024, "temperature": 0.2})
    ex = [r for r in _rows(tr / "executive.jsonl")[-1500:] if isinstance(r.get("output"), dict)
          and r["system_prompt"].count(OPT_ORIG) == 1]
    non = [r for r in ex if r["output"].get("response_type") not in ("answer", None)]
    ans = [r for r in ex if r["output"].get("response_type") == "answer"]
    pick = rnd.sample(non, min(n_per // 3, len(non))) + rnd.sample(ans, min(n_per - n_per // 3, len(ans)))
    for r in pick:
        cases.append({"station": "P-0009", "key": f"{r['cycle_id'][:8]}@{float(r['ts']):.0f}", "input_type": r["input_type"],
                      "logged": r["output"].get("response_type"), "system": r["system_prompt"],
                      "user": r["user_prompt"], "system_b": r["system_prompt"].replace(OPT_ORIG, OPT_REV),
                      "max_tokens": 3072, "temperature": 0.4})
    return cases


def call(system: str, user: str, max_tokens: int, temperature: float, seed: int, timeout: int = 300) -> dict:
    assert URL.startswith("http://127.0.0.1:")
    body = {"model": "x", "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "max_tokens": max_tokens, "temperature": temperature, "stream": False, "seed": seed,
            "chat_template_kwargs": {"enable_thinking": False}, "response_format": {"type": "json_object"}}
    req = urllib.request.Request(URL + "/v1/chat/completions", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.loads(r.read().decode("utf-8"))
    ch = d["choices"][0]
    return {"text": ch["message"].get("content") or "", "finish": ch.get("finish_reason"), "secs": round(time.time() - t0, 1)}


def parse(station: str, text: str):
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    try:
        d = json.loads(m.group(0))
    except Exception:
        return None
    if station == "P-0008":
        v = d.get("approved")
        return v if isinstance(v, bool) else None
    v = d.get("response_type")
    return v if v in OPTS else None


def run(a) -> None:
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = {(r["station"], r["key"], r["arm"]) for r in _rows(out)} if out.exists() else set()
    cases = build_cases(a.n)
    print(f"{len(cases)} cases", Counter(c["station"] for c in cases))
    with open(out, "a", encoding="utf-8") as fh:
        for i, c in enumerate(cases):
            for arm, sysm, seed in (("A", c["system"], 11), ("A2", c["system"], 22), ("B", c["system_b"], 11)):
                if (c["station"], c["key"], arm) in done:
                    continue
                try:
                    r = call(sysm, c["user"], c["max_tokens"], c["temperature"], seed)
                    v = parse(c["station"], r["text"])
                    row = {"station": c["station"], "key": c["key"], "arm": arm, "input_type": c["input_type"],
                           "logged": c["logged"], "value": v, "finish": r["finish"], "secs": r["secs"]}
                except Exception as e:
                    row = {"station": c["station"], "key": c["key"], "arm": arm, "input_type": c["input_type"],
                           "logged": c["logged"], "value": None, "error": repr(e)[:200]}
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                fh.flush()
            if i % 10 == 0:
                print(i, c["station"], flush=True)


def mcnemar(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def report(a) -> None:
    rows = _rows(Path(a.out))
    by = {}
    for r in rows:
        by.setdefault((r["station"], r["key"]), {})[r["arm"]] = r
    for st in ("P-0008", "P-0009"):
        cs = [v for (s, _), v in by.items() if s == st and all(x in v for x in ("A", "A2", "B"))]
        valid = [v for v in cs if all(v[x]["value"] is not None for x in ("A", "A2", "B"))]
        print(f"\n== {st}: {len(cs)} cases complete, {len(valid)} with all three parsed, "
              f"errors/unparsed {sum(1 for v in cs for x in v.values() if x['value'] is None)} calls")
        if not valid:
            continue
        for arm in ("A", "A2", "B"):
            print(f"  {arm} distribution:", dict(Counter(v[arm]["value"] for v in valid)))
        if st == "P-0008":
            noise = sum(v["A"]["value"] != v["A2"]["value"] for v in valid)
            flip = sum(v["A"]["value"] != v["B"]["value"] for v in valid)
            ft = sum(v["A"]["value"] is True and v["B"]["value"] is False for v in valid)   # approve -> reject under flipped
            tf = sum(v["A"]["value"] is False and v["B"]["value"] is True for v in valid)
            print(f"  noise A vs A2 differ: {noise}/{len(valid)};  A vs B differ: {flip}/{len(valid)} "
                  f"(approved->rejected {ft}, rejected->approved {tf}; McNemar p={mcnemar(ft, tf):.4f})")
            print(f"  approve rate A {sum(v['A']['value'] for v in valid)/len(valid):.3f}  A2 "
                  f"{sum(v['A2']['value'] for v in valid)/len(valid):.3f}  B {sum(v['B']['value'] for v in valid)/len(valid):.3f}")
        else:
            noise = sum(v["A"]["value"] != v["A2"]["value"] for v in valid)
            flip = sum(v["A"]["value"] != v["B"]["value"] for v in valid)
            print(f"  noise A vs A2 differ: {noise}/{len(valid)};  A vs B differ: {flip}/{len(valid)}")
            first_a = sum(v["A"]["value"] == OPTS[0] for v in valid)
            first_b = sum(v["B"]["value"] == OPTS[-1] for v in valid)
            print(f"  P(chose first-listed): original(answer first) {first_a/len(valid):.3f}; "
                  f"reversed(silence first) {first_b/len(valid):.3f}")
            print("  answer rate A %.3f  A2 %.3f  B %.3f" % tuple(sum(v[x]["value"] == "answer" for v in valid) / len(valid) for x in ("A", "A2", "B")))
            print("  silence count A/A2/B:", *[sum(v[x]["value"] == "silence" for v in valid) for x in ("A", "A2", "B")])
            tr = Counter((v["A"]["value"], v["B"]["value"]) for v in valid if v["A"]["value"] != v["B"]["value"])
            print("  A->B transitions:", dict(tr))
        fin = Counter(x["finish"] for v in cs for x in v.values() if x.get("finish"))
        print("  finish reasons:", dict(fin))


def main() -> None:
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("run")
    r.add_argument("--out", required=True)
    r.add_argument("--n", type=int, default=60)
    r.set_defaults(fn=run)
    q = sp.add_parser("report")
    q.add_argument("--out", required=True)
    q.set_defaults(fn=report)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
