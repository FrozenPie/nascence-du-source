"""J-6719: offline A/B of sampler settings on the llama-server hot lane. Reads idle_prompt_samples.jsonl only;
no core import, no store is touched. Payload mirrors core/model_client._hot_llama_payload (think off, JSON mode)."""
import argparse, collections, json, random, re, sys, time, urllib.request

SRC = "C:/Nascence/data/idle_prompt_samples.jsonl"
URL = "http://127.0.0.1:11433/v1/chat/completions"
ARMS = {
    "A_live": {},                                                            # server: pp 0, top_k 40, top_p .95
    "B_ollama": {"presence_penalty": 1.5, "top_k": 20, "top_p": 0.95},
    "C_pp_only": {"presence_penalty": 1.5},
}


def call(row, extra, seed, verbose=False):
    p = {"model": "qwen3.5:9b",
         "messages": [{"role": "system", "content": row["system_prompt"]},
                      {"role": "user", "content": row["user_prompt"]}],
         "max_tokens": 256, "temperature": 0.8 if row.get("wandering") else 0.75, "stream": False, "seed": seed,
         "chat_template_kwargs": {"enable_thinking": False}, "response_format": {"type": "json_object"}}
    p.update(extra)
    if verbose:
        p["verbose"] = True
    req = urllib.request.Request(URL, json.dumps(p).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)


def rows_in_order(n):
    rows = [json.loads(l) for l in open(SRC, encoding="utf-8")]
    rows.sort(key=lambda r: r["ts"])
    return rows[-n:]


def run(n, out):
    rows = rows_in_order(n)
    done = set()
    try:
        done = {(d["i"], d["arm"]) for d in map(json.loads, open(out, encoding="utf-8"))}
    except FileNotFoundError:
        pass
    fails = 0
    with open(out, "a", encoding="utf-8") as f:
        for i, row in enumerate(rows):
            for arm, extra in ARMS.items():
                if (i, arm) in done:
                    continue
                try:
                    d = call(row, extra, 1000 + i)
                    fails = 0
                except Exception as e:
                    fails += 1
                    print("fail", i, arm, e, flush=True)
                    if fails >= 3:
                        sys.exit(2)
                    continue
                ch = d["choices"][0]
                f.write(json.dumps({"i": i, "ts": row["ts"], "cycle": row["cycle"], "arm": arm,
                                    "content": ch["message"].get("content") or "", "finish": ch.get("finish_reason"),
                                    "tok": d.get("usage", {}).get("completion_tokens")}, ensure_ascii=False) + "\n")
                f.flush()
            if i % 25 == 0:
                print("at", i, time.strftime("%H:%M:%S"), flush=True)


def parse(text):
    try:
        return json.loads(text, strict=False), True
    except ValueError:
        m = re.search(r'"thought"\s*:\s*"((?:[^"\\]|\\.)*)', text)
        return {"thought": m.group(1) if m else ""}, False


def words(s):
    return re.findall(r"[a-z']+", s.lower().replace("\u2019", "'"))


def score(out):
    by = collections.defaultdict(dict)
    for d in map(json.loads, open(out, encoding="utf-8")):
        by[d["arm"]][d["i"]] = d
    common = sorted(set.intersection(*[set(v) for v in by.values()]))
    per = {}
    for arm in ARMS:
        seen, window, prev = collections.defaultdict(set), [], None
        m = collections.defaultdict(list)
        for i in common:
            d = by[arm][i]
            obj, strict = parse(d["content"])
            th = str(obj.get("thought", "") if isinstance(obj, dict) else "").strip()
            w = words(th)
            m["strict_json"].append(strict)
            m["empty_thought"].append(not w)
            m["cut_at_max"].append(d["finish"] == "length")
            m["tok"].append(d["tok"] or 0)
            if not w:
                continue
            op, day = " ".join(w[:3]), time.strftime("%m-%d", time.localtime(d["ts"]))
            m["opener_reuse_day"].append((i, op in seen[day]))
            m["opener_reuse_last20"].append((i, op in window))
            seen[day].add(op)
            window = (window + [op])[-20:]
            if prev:
                a, b = set(w), prev
                m["adj_jaccard"].append((i, len(a & b) / len(a | b)))
            prev = set(w)
            m["n_words"].append(len(w))
            m["opener"].append(op)
        per[arm] = m
    print("paired prompts", len(common))
    for arm, m in per.items():
        mean = lambda k: sum(x[1] if isinstance(x, tuple) else x for x in m[k]) / max(1, len(m[k]))
        print(arm, " ".join(f"{k}={mean(k):.3f}" for k in ("strict_json", "empty_thought", "cut_at_max",
              "opener_reuse_day", "opener_reuse_last20", "adj_jaccard")),
              f"words={mean('n_words'):.1f} tok={mean('tok'):.1f} distinct_openers={len(set(m['opener']))}/{len(m['opener'])}")
        print("   top openers", collections.Counter(m["opener"]).most_common(5))
    # paired bootstrap over prompt blocks of 10 (outputs are sequential, so not independent one by one)
    rng = random.Random(6719)
    for arm in ("B_ollama", "C_pp_only"):
        for k in ("opener_reuse_day", "opener_reuse_last20", "adj_jaccard"):
            a, b = dict(per["A_live"][k]), dict(per[arm][k])
            ids = sorted(set(a) & set(b))
            blocks = [ids[j:j + 10] for j in range(0, len(ids), 10)]
            diffs = []
            for _ in range(4000):
                s = [x for bl in rng.choices(blocks, k=len(blocks)) for x in bl]
                diffs.append(sum(b[x] - a[x] for x in s) / len(s))
            diffs.sort()
            print(f"{arm} minus A {k}: {sum(b[x]-a[x] for x in ids)/len(ids):+.3f} 95% [{diffs[100]:+.3f}, {diffs[3899]:+.3f}]")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["pilot", "run", "score"])
    ap.add_argument("--n", type=int, default=150)
    ap.add_argument("--out", default="C:/Nascence/docs/lab/J-6719/results.jsonl")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if a.cmd == "pilot":
        row = rows_in_order(1)[0]
        for arm, extra in ARMS.items():
            t = time.time()
            d = call(row, extra, 1, verbose=True)
            gs = (d.get("__verbose") or {}).get("generation_settings") or {}
            gs = gs.get("params", gs)
            print(arm, round(time.time() - t, 1), "s", {k: gs.get(k) for k in ("presence_penalty", "top_k", "top_p")},
                  d["usage"], d["choices"][0]["message"]["content"][:150])
    elif a.cmd == "run":
        run(a.n, a.out)
    else:
        score(a.out)
