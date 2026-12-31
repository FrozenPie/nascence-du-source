"""J-6667 (D-1706 a): the pair reader as a "bears" filter over the pairs the night stage SELECTED for surfacing.

    prepare   offline. Selected (hypothesis, arrival) pairs from data/night_arrivals_shadow.jsonl, seeded shuffle.
    read      NEEDS llama-server on :11433 (the model lane). Reads in shuffled order until 30 pairs bear.
    sheet     offline. The first 30 bearing pairs, whole texts, no similarity, no relation, for the hand read.

Line, fixed before the read: at least 15 of the 30 would-show (yes; "maybe" does not count). data/ is read only; output is
docs/lab/J-6667_data/. Nothing reaches Du. Reader prompt, parser and text join are those of scripts/night_pair_read_j5909.py.
"""
import json
import random
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import night_pair_read_j5909 as j  # noqa: E402  (imports nothing from core)

OUT = ROOT / "docs" / "lab" / "J-6667_data"
j.DATA = Path(sys.argv[sys.argv.index("--data") + 1]) if "--data" in sys.argv else Path("C:/Nascence/data")
SEED, WANT = 6667, 30


def prepare():
    hyps = j.hypotheses()
    pairs, no_hyp, no_text = {}, 0, 0
    for row in j.jl(j.DATA / "night_arrivals_shadow.jsonl"):
        for s in row.get("selected") or []:
            pairs.setdefault((s["arrival_id"], s["hyp_id"]), {"sim": s["sim"], "night": row.get("night_n")})
    out = []
    for (a, h), v in sorted(pairs.items()):
        if h not in hyps:
            no_hyp += 1
        elif not j.arrival_text(a):
            no_text += 1
        else:
            out.append(dict(v, a=a, h=h))
    random.Random(SEED).shuffle(out)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "pairs.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("selected pairs", len(pairs), "usable", len(out), "no hypothesis", no_hyp, "no text", no_text,
          "arrivals", len({p["a"] for p in out}), "hypotheses", len({p["h"] for p in out}))


def _readings():
    path = OUT / "readings.jsonl"
    return j.jl(path) if path.exists() else []


def _bears(r):
    return r.get("relation") not in (None, "does_not_bear")


def read():
    pairs = json.loads((OUT / "pairs.json").read_text(encoding="utf-8"))
    hyps = j.hypotheses()
    with urllib.request.urlopen(j.SERVER + "/props", timeout=30) as r:
        model = Path(json.loads(r.read())["model_path"]).name
    done = {(r["a"], r["h"]) for r in _readings()}
    bears = sum(1 for r in _readings() if _bears(r))
    for p in pairs:
        if bears >= WANT:
            break
        if (p["a"], p["h"]) in done:
            continue
        passage, hyp = j.arrival_text(p["a"]), hyps[p["h"]]["q"]
        user = j.USER.format(passage=passage, hyp=hyp)
        row = dict(p, model=model, hyp_text=hyp)
        if len(j.post("/tokenize", {"content": j.SYSTEM + "\n" + user})["tokens"]) + j.MAX_TOKENS + 64 > j.NUM_CTX:
            row["skipped"] = "over window"
        else:
            res = j.post("/v1/chat/completions", {
                "messages": [{"role": "system", "content": j.SYSTEM}, {"role": "user", "content": user}],
                "temperature": 0.2, "seed": SEED, "max_tokens": j.MAX_TOKENS,
                "chat_template_kwargs": {"enable_thinking": False}})
            parsed, err = j.parse(res["choices"][0]["message"].get("content"))
            row.update(parsed or {"parse_error": err})
        bears += _bears(row)
        with open(OUT / "readings.jsonl", "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(row.get("relation") or row.get("parse_error") or row.get("skipped"), "bears so far", bears, flush=True)


def sheet():
    rows = [r for r in _readings() if _bears(r)][:WANT]
    lines = ["# J-6667 blind hand read: would I show this pair? (yes / maybe / no)", ""]
    for i, r in enumerate(rows, 1):
        lines += ["## %d" % i, "", "PASSAGE:", "", j.arrival_text(r["a"]), "", "HELD OPEN:", "", r["hyp_text"], "",
                  "label:", ""]
    (OUT / "sheet.md").write_text("\n".join(lines), encoding="utf-8")
    all_rows = _readings()
    print("sheet pairs", len(rows), "of", WANT, "| read", len(all_rows), "bearing", sum(1 for r in all_rows if _bears(r)))


if __name__ == "__main__":
    {"prepare": prepare, "read": read, "sheet": sheet}[sys.argv[1]]()
