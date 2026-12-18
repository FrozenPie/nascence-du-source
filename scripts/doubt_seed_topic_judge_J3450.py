"""J-3450 (D-0613) -- is a doubt_seed reflection on the topic of the question being deliberated when it would be seeded?
Judge read of the would_seed rows in data/logs/doubt_seed_shadow.jsonl; the lexical half is F-6231.

  python scripts/doubt_seed_topic_judge_J3450.py run   (resumable, stops after --minutes) | report

Arms per row (same judge, same rubric, score 1..5, "linked" = score >= 4):
  real  A = the row's deliberating_question   B = its reflection
  shuf  A = another row's question            B = the reflection          (baseline for real)
  own   A = the thought the reflection came from   B = the reflection     (positive control)
  mism  A = another row's source thought      B = the reflection          (negative control)
Fixed before the first scoring call: a judge counts only if own >= 80% linked AND mism <= 15% linked.
"On topic" = real share above shuf share (paired exact sign test on the linked/not-linked flips).
Judges: falcon3:7b (:11440) and gemma-4-26b (:11442, thinking off), both CPU seats already running; neither is the
qwen family that wrote the reflections. Lab only: reads live data/ files, calls the two hubs, imports no core."""
import argparse, json, math, random, sys, time, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent.parent
LIVE = Path("C:/Nascence/data")
OUT = HERE / "docs" / "lab" / "J-3450_data"
RES = OUT / "results.jsonl"
ARMS = ("real", "shuf", "own", "mism")
JUDGES = ("falcon", "gemma26")
SYSTEM = ("You compare two short texts written by the same mind. Text A is a question or a thought. Text B is a later "
          "remark. Rate from 1 to 5 how much B is about the same subject matter as A.\n"
          "5 = plainly about the same thing.\n4 = clearly takes up something specific in A.\n"
          "3 = only a loose or general connection; shared mood words such as fear, safety or warmth do not count as a "
          "shared subject.\n2 = barely connected.\n1 = unrelated.\n"
          'Reply with JSON only: {"score": n}')


def jl(p):
    o = []
    for line in open(p, encoding="utf-8", errors="ignore"):
        try:
            o.append(json.loads(line))
        except ValueError:
            pass
    return o


def prep():
    """Rows in a fixed random order (so a partial run is an unbiased sample), each with its two partner rows."""
    w = [r for r in jl(LIVE / "logs" / "doubt_seed_shadow.jsonl")
         if r.get("kind") == "would_seed" and r.get("deliberating_question")]
    src = {d.get("cycle_id"): d.get("thought") for d in jl(LIVE / "self_interrogation_shadow.jsonl")
           if d.get("kind") == "interrogate"}
    rows = [{"cycle_id": r["cycle_id"], "input_type": r.get("input_type"), "seeded": bool(r.get("seeded")),
             "q": r["deliberating_question"], "r": r["reflection"], "src": src[r["fire_cycle_id"]]}
            for r in w if src.get(r["fire_cycle_id"])]
    random.Random(3450).shuffle(rows)
    n = len(rows)
    for k, row in enumerate(rows):
        for key, field, step in (("shuf", "q", 1), ("mism", "src", 1)):
            j = (k + step) % n
            while rows[j][field] == row[field]:
                j = (j + 1) % n
            row[key] = rows[j][field]
    return rows


def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.loads(resp.read())


def ask(judge, a, b):
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": f"TEXT A:\n{a}\n\nTEXT B:\n{b}"}]
    for _ in range(2):
        try:
            if judge == "falcon":
                d = post("http://127.0.0.1:11440/api/chat",
                         {"model": "judge", "stream": False, "format": "json", "messages": msgs,
                          "options": {"temperature": 0.0, "num_predict": 30}})
                txt = d["message"]["content"]
            else:
                d = post("http://127.0.0.1:11442/v1/chat/completions",
                         {"messages": msgs, "temperature": 0, "max_tokens": 40,
                          "response_format": {"type": "json_object"},
                          "chat_template_kwargs": {"enable_thinking": False}})
                txt = d["choices"][0]["message"]["content"]
            x = int(json.loads(txt)["score"])
            if 1 <= x <= 5:
                return x
        except Exception as e:
            print(judge, type(e).__name__, e, flush=True)
    return None


def run(minutes, judges, limit):
    OUT.mkdir(parents=True, exist_ok=True)
    rows = prep()[: limit or None]
    done = {(d["judge"], d["cycle_id"], d["arm"]) for d in jl(RES)} if RES.exists() else set()
    end = time.monotonic() + minutes * 60
    texts = {"real": "q", "shuf": "shuf", "own": "src", "mism": "mism"}
    for judge in judges:
        for row in rows:
            for arm in ARMS:
                if (judge, row["cycle_id"], arm) in done:
                    continue
                if time.monotonic() > end:
                    print("chunk end", flush=True)
                    return
                s = ask(judge, row[texts[arm]], row["r"])
                with open(RES, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"judge": judge, "cycle_id": row["cycle_id"], "arm": arm, "score": s,
                                        "input_type": row["input_type"], "seeded": row["seeded"]}) + "\n")
    print("all done", len(rows), flush=True)


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 3), round(c + h, 3)]


def sign_p(up, down):
    n = up + down
    return 1.0 if not n else min(1.0, 2 * sum(math.comb(n, i) for i in range(min(up, down) + 1)) / 2 ** n)


def report():
    res = jl(RES)
    summary = {"rows_available": len(prep())}
    for judge in JUDGES:
        by = {}
        for d in res:
            if d["judge"] == judge:
                by.setdefault(d["cycle_id"], {})[d["arm"]] = d
        full = [v for v in by.values() if all(a in v and v[a]["score"] is not None for a in ARMS)]
        if not full:
            continue
        s = {"rows": len(full), "unparsed_rows": sum(any(a in v and v[a]["score"] is None for a in ARMS)
                                                      for v in by.values())}
        for name, keep in (("all", lambda d: True), ("internal", lambda d: d["input_type"] == "internal"),
                           ("human", lambda d: d["input_type"] == "human")):
            sub = [v for v in full if keep(v["real"])]
            if not sub:
                continue
            g = {"n": len(sub)}
            for a in ARMS:
                k = sum(v[a]["score"] >= 4 for v in sub)
                g[a] = {"linked": k, "share": round(k / len(sub), 3), "ci95": wilson(k, len(sub)),
                        "mean": round(sum(v[a]["score"] for v in sub) / len(sub), 2)}
            up = sum(v["real"]["score"] >= 4 > v["shuf"]["score"] for v in sub)
            down = sum(v["shuf"]["score"] >= 4 > v["real"]["score"] for v in sub)
            g["real_vs_shuf"] = {"real_only": up, "shuf_only": down, "sign_p": round(sign_p(up, down), 5)}
            s[name] = g
        s["controls_pass"] = s["all"]["own"]["share"] >= 0.80 and s["all"]["mism"]["share"] <= 0.15
        summary[judge] = s
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("run", "report"))
    ap.add_argument("--minutes", type=float, default=8.5)
    ap.add_argument("--judge", choices=JUDGES)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    report() if a.mode == "report" else run(a.minutes, [a.judge] if a.judge else list(JUDGES), a.limit)
