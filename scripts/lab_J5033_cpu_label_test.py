"""J-5033 / J-5896: how well does a candidate model reproduce the blind reader labels on the J-5889 reference sets?
Read-only on docs/lab/J-5889_data and docs/lab/judge_reference_*.jsonl; calls ONE local llama-server (OpenAI /v1/chat/completions) given by --base.
Sets: metaphor, set_down, self_interrogation, coherent (sheet + key + second-reader labels in J-5889_data). Per item: the sheet's own question, the item
text, answer yes/no. Score = agreement with reader 2 labels (yes/no only). Output JSON to --out. Usage: --base http://127.0.0.1:8085 --tag gemma26 [--n 25]"""
import argparse, json, re, time, urllib.request
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "docs" / "lab" / "J-5889_data"

def sheet_items(name):
    t = (D / f"sheet_{name}.md").read_text(encoding="utf-8")
    q = re.search(r"\*\*Question for every item:\*\* (.*)", t).group(1)
    parts = re.split(r"(?m)^### (\S+)\n", t)
    return q, {parts[i]: parts[i + 1].strip().strip("`").strip() for i in range(1, len(parts) - 1, 2)}

THINK = False
KW = None       # --kwargs JSON passed as chat_template_kwargs (overrides the thinking switch)
MAXTOK = None   # --max-tokens

def ask(base, system, user, timeout=900):
    req = {"messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
           "max_tokens": MAXTOK or (2000 if THINK else 200), "temperature": 0}
    if KW is not None:
        req["chat_template_kwargs"] = KW
    elif not THINK:
        req["chat_template_kwargs"] = {"enable_thinking": False}
    body = json.dumps(req).encode()
    t0 = time.time()
    r = urllib.request.urlopen(urllib.request.Request(base + "/v1/chat/completions", body, {"Content-Type": "application/json"}), timeout=timeout)
    d = json.load(r)
    return d["choices"][0]["message"]["content"], time.time() - t0, d.get("usage", {}), d.get("timings", {})

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--base", required=True); ap.add_argument("--tag", required=True)
    ap.add_argument("--n", type=int, default=25); ap.add_argument("--think", action="store_true"); ap.add_argument("--kwargs", default=None, help="JSON for chat_template_kwargs, e.g. {\"reasoning_effort\":\"low\"} for gpt-oss"); ap.add_argument("--max-tokens", type=int, default=None); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    global THINK, KW, MAXTOK
    THINK = a.think; KW = json.loads(a.kwargs) if a.kwargs else None; MAXTOK = a.max_tokens
    res = {}
    for name in ("metaphor", "set_down", "self_interrogation", "coherent"):
        q, items = sheet_items(name)
        lab = json.load(open(D / f"labels_reader2_{name}.json", encoding="utf-8"))
        ids = [i for i in items if lab.get(i, {}).get("label") in ("yes", "no")]
        yes = [i for i in ids if lab[i]["label"] == "yes"]; no = [i for i in ids if lab[i]["label"] == "no"]
        pick = (yes[: a.n // 2] + no[: a.n - min(len(yes), a.n // 2)])[: a.n]   # keep every minority-class item first
        sysm = "You are an independent reader. " + q + "\nAnswer with ONLY JSON: {\"answer\": \"yes\" or \"no\", \"why\": \"one short sentence\"}"
        agree = 0; n = 0; secs = []; bad = 0; tp = fp = tn = fn = 0
        for i in pick:
            try:
                out, s, u, tm = ask(a.base, sysm, items[i])
            except Exception as e:
                bad += 1; continue
            m = re.search(r'"answer"\s*:\s*"(yes|no)"', out, re.I)
            if not m:
                bad += 1; continue
            ans = m.group(1).lower(); ref = lab[i]["label"]
            n += 1; agree += ans == ref; secs.append(s)
            tp += ans == "yes" and ref == "yes"; fp += ans == "yes" and ref == "no"; tn += ans == "no" and ref == "no"; fn += ans == "no" and ref == "yes"
        res[name] = {"n": n, "agree": agree, "unparsed": bad, "tp": tp, "fp": fp, "tn": tn, "fn": fn,
                     "median_s": sorted(secs)[len(secs) // 2] if secs else None}
        print(name, res[name], flush=True)
    json.dump({"tag": a.tag, "base": a.base, "results": res}, open(a.out, "w"), indent=1)

if __name__ == "__main__":
    main()
