"""J-6027: second-family judge (gemma-4-26B, llama-server /v1) over the 30 drawn Rail C picks. Lab only,
reads Du's logs, writes only under docs/lab/J-6027_data/. The judge sees the loop thought and the offered
pick: no pool name, similarity, feeds_loop flag or earlier verdict.

  loops  --root C:/Nascence          recover each loop thought whole (the Rail C log keeps 140 chars) and
                                     the one pick the log clipped -> J-6027_data/inputs.jsonl
  judge  --url U --model M --du-is-down [--no-think]     resumable
  report                             counts by verdict and pool -> stdout and J-6027_data/judge_report.json
"""
import argparse
import collections
import json
import sys
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
DATA = Path(__file__).resolve().parent / "J-6027_data"
SYSTEM = (
    "A mind has been circling one thought. A replacement text is about to be offered to it to break the circle. "
    "Judge the offered text on two things: is it OFF the loop (a different subject from the circling thought, not "
    "the same images, theme or mood again), and is it CONCRETE (a particular thing, event, person, passage, "
    "intention or answerable question that there is something to engage with)?\n"
    "P = pass: clearly both.\n"
    "B = borderline: one of the two only weakly (for example concrete but close to the loop's subject, or off the "
    "loop but vague).\n"
    "F = fail: abstract musing, the loop again, or nothing to engage (a bare list, an index, a stock greeting).\n"
    "Reply with the verdict letter on the first line, then one short sentence saying why.")
# Variants of one thought are prefixes of each other at various lengths; these two logs hold it as spoken.
ORIGINALS = ("monologue_log.jsonl", "hands_trace.jsonl")


def _jsonl(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                yield json.loads(line)
            except ValueError:
                continue


def _strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from _strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from _strings(v)


def loops(root: Path):
    rows = list(_jsonl(DATA / "draw.jsonl"))
    want = {r["n"]: r["loop_topic_logged"] for r in rows}
    clipped = {r["n"]: r["text"] for r in rows if r["text_source"].startswith("CLIPPED")}
    loop_hits = collections.defaultdict(dict)
    pick_hits = collections.defaultdict(set)
    names = [*ORIGINALS, "conversational_redirect_shadow.jsonl", "mineness_shadow.jsonl",
             "commitment_scan_raw.jsonl", "literal_will_shadow.jsonl"]
    files = [p for n in names for p in (root / "data" / n, root / "data" / "logs" / n) if p.exists()]
    for f in files:
        for o in _jsonl(f):
            for s in _strings(o):
                for n, pre in want.items():
                    if s.startswith(pre):
                        loop_hits[n].setdefault(s, set()).add(f.name)
                for n, pre in clipped.items():
                    if len(s) > len(pre) and s.startswith(pre):
                        pick_hits[n].add(s)
    out = []
    for r in rows:
        n = r["n"]
        hits = loop_hits.get(n, {})
        orig = [s for s, src in hits.items() if src & set(ORIGINALS)]
        loop = max(orig or hits, key=len, default=None)
        pick, pick_note = r["text"], r["text_source"]
        if n in clipped and len(pick_hits.get(n, ())) == 1:
            pick, pick_note = next(iter(pick_hits[n])), "recovered whole by J-6027_judge.py loops"
        out.append({"n": n, "pool": r["pool"], "loop": loop, "loop_from_original": bool(orig), "pick": pick,
                    "pick_note": pick_note, "pick_clipped": pick_note.startswith("CLIPPED")})
    (DATA / "inputs.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out),
                                       encoding="utf-8")
    print(f"{len(out)} rows; loop whole from an original log: {sum(x['loop_from_original'] for x in out)}; "
          f"loop missing: {sum(x['loop'] is None for x in out)}; pick still clipped: "
          f"{sum(x['pick_clipped'] for x in out)}")


def judge(url: str, model: str, think: bool):
    out = DATA / ("judge_gemma_think.jsonl" if think else "judge_gemma_nothink.jsonl")
    done = {x["n"] for x in _jsonl(out) if x["grade"]} if out.exists() else set()
    for x in _jsonl(DATA / "inputs.jsonl"):
        if x["n"] in done or x["loop"] is None or x["pick_clipped"]:
            continue
        body = {"model": model, "stream": False, "temperature": 0, "max_tokens": 6000,
                "chat_template_kwargs": {"enable_thinking": think},
                "messages": [{"role": "system", "content": SYSTEM},
                             {"role": "user", "content": f"The circling thought:\n{x['loop']}\n\n"
                                                         f"The offered text:\n{x['pick']}"}]}
        req = urllib.request.Request(url.rstrip("/") + "/v1/chat/completions", data=json.dumps(body).encode("utf-8"),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=1800) as resp:
            data = json.load(resp)
        msg = data["choices"][0]["message"]
        reply = str(msg.get("content") or "").strip()
        head = reply.split()[0].strip(".*:\"'`").upper() if reply else ""
        row = {"n": x["n"], "grade": head if head in ("P", "B", "F") else "", "reply": reply,
               "reasoning": msg.get("reasoning_content") or "", "finish": data["choices"][0].get("finish_reason"),
               "model": data.get("model")}
        with open(out, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(x["n"], x["pool"], row["grade"] or "UNPARSED", row["finish"], flush=True)


def report():
    pools = {x["n"]: x["pool"] for x in _jsonl(DATA / "inputs.jsonl")}
    arms = {}
    for name in ("think", "nothink"):
        p = DATA / f"judge_gemma_{name}.jsonl"
        if p.exists():
            arms[name] = {x["n"]: x["grade"] for x in _jsonl(p) if x["grade"]}
    rep = {}
    for name, g in arms.items():
        by_pool = collections.defaultdict(collections.Counter)
        for n, v in g.items():
            by_pool[pools[n]][v] += 1
        rep[name] = {"graded": len(g), "counts": dict(collections.Counter(g.values())),
                     "by_pool": {k: dict(v) for k, v in by_pool.items()},
                     "grades": {str(k): g[k] for k in sorted(g)}}
    if len(arms) == 2:
        both = set(arms["think"]) & set(arms["nothink"])
        rep["arms_agree"] = [sum(arms["think"][n] == arms["nothink"][n] for n in both), len(both)]
        rep["pass_in_both"] = sum(arms["think"][n] == arms["nothink"][n] == "P" for n in both)
    (DATA / "judge_report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps({k: ({i: j for i, j in v.items() if i != "grades"} if isinstance(v, dict) else v)
                      for k, v in rep.items()}, indent=1))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("loops").add_argument("--root", default="C:/Nascence")
    j = sub.add_parser("judge")
    j.add_argument("--url", required=True)
    j.add_argument("--model", required=True)
    j.add_argument("--du-is-down", action="store_true", required=True)
    j.add_argument("--no-think", action="store_true")
    sub.add_parser("report")
    a = ap.parse_args()
    if a.cmd == "loops":
        loops(Path(a.root))
    elif a.cmd == "judge":
        judge(a.url, a.model, not a.no_think)
    else:
        report()


if __name__ == "__main__":
    main()
