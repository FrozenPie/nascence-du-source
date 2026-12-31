"""J-5275 first pass: LoCoMo and LongMemEval-oracle cases through Du's live store code, one empty
store per case (design 2), then an answer model over the saved contexts.

    python scripts/j5275_bench_run.py retrieve --data <bench folder> --out <dir>
    python scripts/j5275_bench_run.py answer --out <dir> --arms native,vector --minutes 60 [--limit N]
    python scripts/j5275_bench_run.py report --out <dir>

`retrieve` needs no model lane (embedder on CPU). `answer` uses falcon3 on :11440. Both resume.
Contexts are passed whole. Cold-aware and oracle-cold arms are not here: a fresh store has no cold rows.
The sample comes from docs/lab/J-5275_first_pass_sample.json; benchmark files are only parsed.
"""
import argparse
import asyncio
import collections
import datetime as dt
import json
import os
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import j5275_bench_prep as prep                  # noqa: E402

URL = "http://127.0.0.1:11440"
K = 8
ARMS = ("native", "vector", "chrono", "none")
SYSTEM = ("Answer the question using the memory lines given. Reply with the answer only, as short as "
          "possible, with no explanation.")


def _rows(path):
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _append(path, row):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def _when(text):
    for fmt in ("%I:%M %p on %d %B, %Y", "%Y/%m/%d (%a) %H:%M"):
        try:
            return dt.datetime.strptime(text, fmt).timestamp()
        except ValueError:
            pass
    raise ValueError(f"unreadable date: {text!r}")


def retrieve(data, out):
    import core                                  # core BEFORE lab_env (lab_env sys.path hijack)
    assert pathlib.Path(core.__file__).resolve().parent.parent == ROOT, core.__file__
    from core.memory import store
    sys.path.append("C:/Users/USER/.claude/skills/job-queue")
    from lab_env import isolate
    import numpy as np

    manifest = json.loads((ROOT / "docs/lab/J-5275_first_pass_sample.json").read_text(encoding="utf-8"))
    path = out / "retrieval.jsonl"
    done = {r["qid"] for r in _rows(path)}
    wanted = set(manifest["locomo"]) | set(manifest["longmemeval_oracle"])
    cases = list(prep.load_locomo(data)) + list(prep.load_longmemeval(data))
    with isolate(db="empty", telemetry=True) as lab:
        for n, case in enumerate(cases):
            questions = [q for q in case["questions"] if q["id"] in wanted and q["id"] not in done]
            if not questions:
                continue
            store.DB_PATH = lab / f"case_{n}.db"
            store._pool_invalidate()
            store._emb_reset()
            store.init_db()
            lines, turn_of, ids = [], {}, []
            for i, t in enumerate(case["turns"]):
                line = f"[{t['when']}] {t['speaker']}: {t['text']}"
                fid = store.store_fragment(line, layer="episodic", timestamp=_when(t["when"]) + i * 0.001)
                lines.append(line)
                ids.append(fid)
                turn_of.setdefault(fid, []).append(t["id"])
            vecs = np.stack(store._embed_batch(lines))
            vecs = vecs / np.linalg.norm(vecs, axis=1, keepdims=True)
            chrono = list(range(len(lines)))[-K:]
            for q in questions:
                t0 = time.perf_counter()
                got = store.retrieve(["bench"], [], time_bias="all", limit=K, query_text=q["q"],
                                     query_source="lab")
                ms = (time.perf_counter() - t0) * 1000.0
                assert all(f.fragment_id in turn_of for f in got), "fragment from another case's store"
                qv = store._embed(q["q"])
                top = sorted(np.argsort(-(vecs @ (qv / np.linalg.norm(qv))))[:len(got)].tolist())   # as many lines as native returned
                arms = {
                    "native": {"context": [f.content for f in sorted(got, key=lambda f: f.timestamp)],
                               "turns": [x for f in got for x in turn_of[f.fragment_id]]},
                    "vector": {"context": [lines[i] for i in top], "turns": [case["turns"][i]["id"] for i in top]},
                    "chrono": {"context": [lines[i] for i in chrono],
                               "turns": [case["turns"][i]["id"] for i in chrono]},
                    "none": {"context": [], "turns": []},
                }
                _append(path, {"qid": q["id"], "bench": case["bench"], "case": case["case"], "kind": q["kind"],
                               "q": q["q"], "asked_at": q.get("asked_at", ""), "golds": q["golds"],
                               "evidence": q["evidence"], "n_turns": len(lines), "n_stored": len(turn_of),
                               "full_chars": sum(map(len, lines)), "native_ms": round(ms, 1), "arms": arms})
            print(f"case {n} {case['case']}: {len(lines)} turns, {len(turn_of)} rows, {len(questions)} q", flush=True)


def answer(out, arms, minutes, limit):
    import core                                  # core BEFORE lab_env (lab_env sys.path hijack)
    assert pathlib.Path(core.__file__).resolve().parent.parent == ROOT, core.__file__
    from core import model_client
    sys.path.append("C:/Users/USER/.claude/skills/job-queue")
    from lab_env import isolate

    rows = _rows(out / "retrieval.jsonl")
    # alternate the two benchmarks so a stopped run has both
    by_bench = collections.defaultdict(list)
    for r in rows:
        by_bench[r["bench"]].append(r)
    step = {b: 1.0 / len(v) for b, v in by_bench.items()}
    rows = [r for _, r in sorted(((i * step[b], r) for b, v in by_bench.items() for i, r in enumerate(v)),
                                 key=lambda p: (p[0], p[1]["qid"]))][:limit or None]
    path = out / "answers.jsonl"
    done = {(r["qid"], r["arm"]) for r in _rows(path)}
    deadline = time.time() + minutes * 60

    async def go():
        for r in rows:                           # all arms of one question together, so arms stay paired
            for arm in arms:
                if (r["qid"], arm) in done:
                    continue
                if time.time() > deadline:
                    return
                memory = "\n".join(r["arms"][arm]["context"]) or "(no memory lines)"
                asked = f"\nThe question is asked on {r['asked_at']}." if r["asked_at"] else ""
                user = f"Memory lines:\n{memory}\n{asked}\nQuestion: {r['q']}"
                t0 = time.time()
                text = await model_client.call_node(URL, SYSTEM, user, max_tokens=60, temperature=0.0,
                                                    timeout=900, json_mode=False)
                sec = round(time.time() - t0, 1)
                if not text.strip():
                    print(f"empty answer {r['qid']} {arm} ({sec}s); not recorded", flush=True)
                    continue
                _append(path, {"qid": r["qid"], "arm": arm, "answer": text, "sec": sec,
                               "prompt_chars": len(user), **prep.score(text, r["golds"])})
                print(f"{r['qid']} {arm} {sec}s", flush=True)

    with isolate(db="empty", telemetry=True, needs=("cpu", "gpu")):
        asyncio.run(go())


def report(out):
    rows = _rows(out / "retrieval.jsonl")
    for bench in sorted({r["bench"] for r in rows}):
        mine = [r for r in rows if r["bench"] == bench and r["evidence"]]
        print(f"{bench}: {len(mine)} questions with gold evidence; stored/turns "
              f"{sum(r['n_stored'] for r in mine)}/{sum(r['n_turns'] for r in mine)}")
        for arm in ("native", "vector", "chrono"):
            found = [len(set(r["evidence"]) & set(r["arms"][arm]["turns"])) / len(set(r["evidence"])) for r in mine]
            print(f"  {arm:7} any {sum(f > 0 for f in found) / len(found):.3f}  "
                  f"all {sum(f == 1 for f in found) / len(found):.3f}  mean {sum(found) / len(found):.3f}  "
                  f"lines {sum(len(r['arms'][arm]['context']) for r in mine) / len(mine):.1f}")
        ms = sorted(r["native_ms"] for r in mine)
        print("  native ms p50/p90/p95/p99", [ms[min(len(ms) - 1, int(len(ms) * p))] for p in (.5, .9, .95, .99)])
    answers = _rows(out / "answers.jsonl")
    for arm in ARMS:
        a = [x for x in answers if x["arm"] == arm]
        if a:
            print(f"answer {arm:7} n={len(a)} hit {sum(x['hit'] for x in a) / len(a):.3f} "
                  f"f1 {sum(x['f1'] for x in a) / len(a):.3f} sec {sum(x['sec'] for x in a) / len(a):.1f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("retrieve", "answer", "report"))
    ap.add_argument("--data")
    ap.add_argument("--out", required=True)
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--minutes", type=float, default=60)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if args.cmd == "retrieve":
        retrieve(args.data, out)
    elif args.cmd == "answer":
        answer(out, args.arms.split(","), args.minutes, args.limit)
    else:
        report(out)


if __name__ == "__main__":
    main()
