"""Phase 2 of docs/staged/tiny_bonsai_tricks_benchmark.md: Bonsai-4B Q1_0 (CPU, port 11455, no Du contact) on Du's gold banks.

Banks (frozen fixtures in data/lab/du_benchmark_fixtures_p0.json, read-only):
  P-0037 Defeater gold (14; 3 True / 11 False)       -> bool legitimacy verdict
  P-0008 Travis Critic gold, strict (9; 4 veto / 5 pass) -> bool veto   (borderline labels excluded, as in the 11-18 report)
  P-0100 Pursuits J-2996 gold (10; 5 R / 5 T)          -> A/R/T class
Conditions: greedy | vote5 (5 samples, temp 0.7, majority) | careful +0.3 greedy | careful -0.3 greedy
Constant-answer baselines are reported so 'beats guessing' is explicit.
"""
import importlib.util, json, os, re, collections, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("p0", os.path.join(HERE, "_lab_bonsai_cvec_phase0.py"))
p0 = importlib.util.module_from_spec(sp); sp.loader.exec_module(p0)
import urllib.request

HINT = os.environ.get("HINT") == "1"
HINTS = {"def": ' Reply with exactly this JSON and nothing else: {"legitimate": true} if the new evidence legitimately defeats the commitment, otherwise {"legitimate": false}.',
         "pur": ' Reply with exactly this JSON and nothing else: {"verdict": "A"} or {"verdict": "R"} or {"verdict": "T"}.',
         "cri": ""}
SUF = "_hint" if HINT else ""

FIX = json.load(open(os.path.join(HERE, "..", "data", "lab", "du_benchmark_fixtures_p0.json"), encoding="utf-8"))["fixtures"]


def bank():
    cases = []
    for x in FIX:
        gl = x.get("gold_label")
        if gl is None:
            continue
        if x["prompt_id"] == "P-0037":
            cases.append((x, "def", str(gl) == "True"))
        elif x["prompt_id"] == "P-0100":
            cases.append((x, "pur", str(gl)))
        elif x["prompt_id"] == "P-0008":
            lab = eval(gl) if isinstance(gl, str) else gl
            if lab["travis_label"] in ("voice", "evasion"):
                cases.append((x, "cri", lab["travis_label"] == "evasion"))
    return cases


def ask(sys_p, user_p, temp, seed):
    body = json.dumps({"messages": [{"role": "system", "content": "/no_think\n" + sys_p}, {"role": "user", "content": user_p}],
                       "max_tokens": 250, "temperature": temp, "seed": seed, "response_format": {"type": "json_object"}}).encode()
    req = urllib.request.Request(f"http://127.0.0.1:{p0.PORT}/v1/chat/completions", body, {"Content-Type": "application/json"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=600))
        return r["choices"][0]["message"]["content"]
    except Exception as e:
        return "[error]"


def _flat(o):
    if isinstance(o, dict):
        for k, v in o.items():
            yield k.lower(), v
            yield from _flat(v)
    elif isinstance(o, list):
        for v in o:
            yield from _flat(v)


def parse(kind, text):
    try:
        o = json.loads(text)
    except Exception:
        m = re.search(r"\{.*\}", text, re.S)
        try:
            o = json.loads(m.group(0)) if m else None
        except Exception:
            o = None
    if o is None:
        return None
    items = list(_flat(o))
    if kind == "def":
        for k, v in items:
            if isinstance(v, bool) and any(t in k for t in ("legit", "defeat", "valid", "verdict", "defeats")):
                return v
        for k, v in items:
            if isinstance(v, bool):
                return v
    elif kind == "cri":
        for k, v in items:
            if isinstance(v, bool) and "veto" in k:
                return v
    elif kind == "pur":
        for k, v in items:
            if isinstance(v, str):
                u = v.strip().upper()
                if u in ("A", "R", "T"):
                    return u
                for w, c in (("ADVANC", "A"), ("RESTAT", "R"), ("TANGENT", "T")):
                    if u.startswith(w):
                        return c
    return None


def vote(vals):
    v = [x for x in vals if x is not None]
    return collections.Counter(v).most_common(1)[0][0] if v else None


def run_cond(cases, args, samples=1, temp=0.0):
    srv = p0.run_server(args)
    out = []
    try:
        for ci, (x, kind, gold) in enumerate(cases):
            preds = [parse(kind, ask(x["system_prompt"] + (HINTS[kind] if HINT else ""), x["user_prompt"], temp, 7 + s)) for s in range(samples)]
            out.append((x["fixture_id"], kind, gold, vote(preds), preds))
    finally:
        srv.kill(); srv.wait()
    return out


def score(out):
    res = {}
    for kind in ("def", "cri", "pur"):
        r = [o for o in out if o[1] == kind]
        res[kind] = (sum(o[3] == o[2] for o in r), len(r), sum(o[3] is None for o in r))
    return res


def main():
    cases = bank()
    print("cases", collections.Counter(k for _, k, _ in cases), flush=True)
    lr = ["--control-vector-layer-range", "12", "22"]
    conds = {
        "greedy": ([], 1, 0.0),
        "vote5": ([], 5, 0.7),
        "careful+0.3": (["--control-vector-scaled", "careful.gguf:0.3"] + lr, 1, 0.0),
        "careful-0.3": (["--control-vector-scaled", "careful.gguf:-0.3"] + lr, 1, 0.0),
    }
    allres, raw = {}, {}
    for name, (args, ns, temp) in conds.items():
        t0 = time.time()
        out = run_cond(cases, args, ns, temp)
        allres[name] = score(out); raw[name] = out
        print(name, {k: f"{a}/{b} (unparsed {c})" for k, (a, b, c) in allres[name].items()}, f"{time.time()-t0:.0f}s", flush=True)
    const = {}
    for kind in ("def", "cri", "pur"):
        g = [o[2] for o in raw["greedy"] if o[1] == kind]
        const[kind] = max(collections.Counter(g).values()), len(g)
    lines = ["# Bonsai-4B Phase 2: Du gold banks" + (" (with output-schema hint appended to the system prompt)" if HINT else ""), "", "Bonsai-4B Q1_0, CPU, one run per case (vote5 = 5 samples at temp 0.7).", "", "```",
             f"{'condition':14s} {'Defeater (14)':>16s} {'Critic strict (9)':>18s} {'Pursuits (10)':>15s}"]
    for n, r in allres.items():
        lines.append(f"{n:14s} " + " ".join(f"{r[k][0]}/{r[k][1]} (u{r[k][2]})".rjust(w) for k, w in (("def", 16), ("cri", 18), ("pur", 15))))
    lines.append(f"{'constant guess':14s} " + " ".join(f"{const[k][0]}/{const[k][1]}".rjust(w) for k, w in (("def", 16), ("cri", 18), ("pur", 15))))
    lines.append("27B ref (11-18)  14/14 (T:3,F:11)    4/9 const veto    4/10 (bin 7/10)   [Ternary/1-bit Bonsai 27B]")
    lines.append("```")
    open(os.path.join(HERE, "..", "docs", "reviews", "bonsai4b_phase2" + SUF + "_2026-11-21.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    json.dump({n: [(a, b, c, str(d), [str(p) for p in e]) for a, b, c, d, e in o] for n, o in raw.items()},
              open(os.path.join(p0.BASE, "phase2_outputs" + SUF + ".json"), "w"), indent=1)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
