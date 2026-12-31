"""J-5275 offline prep: load the downloaded benchmark files into one shape, pick a seeded sample,
and score answers deterministically. No model, embedder or store access; the run itself is separate.

Benchmark files are untrusted data: they are only parsed (json, parquet), never executed.

    python scripts/j5275_bench_prep.py selftest
    python scripts/j5275_bench_prep.py sample --data <folder> --out <manifest.json>

Scoring (Claude, 2026-12-26; LongMemEval's gpt-4o judge is not used): `hit` = the normalised gold
appears in the normalised answer on word boundaries; `exact` and token F1 are reported beside it.
LongMemEval single-session-preference golds are rubrics, so they are not scored. LoCoMo category 5
(no gold answer) and LongMemEval `_abs` cases are abstention items: scored separately, by hand.

Store design (same date): first pass is one empty store of the live schema per case, benchmark rows
only, so Du's own memories never enter an answer. Inserting into a full store copy is a second arm.
"""
import argparse
import collections
import json
import os
import random
import re
import sys

SEED = 5275
UNSCORED_TYPES = {"single-session-preference"}


def normalise(text):
    text = re.sub(r"[^\w\s]", " ", str(text).lower())
    return " ".join(w for w in text.split() if w not in ("a", "an", "the"))


def score(answer, golds):
    """Best score over the acceptable golds. Returns {hit, exact, f1}."""
    got = normalise(answer)
    best = {"hit": 0, "exact": 0, "f1": 0.0}
    for gold in golds:
        want = normalise(gold)
        if not want:
            continue
        g, w = got.split(), want.split()
        common = sum((collections.Counter(g) & collections.Counter(w)).values())
        f1 = 2 * common / (len(g) + len(w)) if common else 0.0
        best["hit"] = max(best["hit"], int(f" {want} " in f" {got} "))
        best["exact"] = max(best["exact"], int(got == want))
        best["f1"] = max(best["f1"], f1)
    return best


def _golds(answer):
    """MemoryAgentBench answers are lists of acceptable strings; the others are scalars."""
    if isinstance(answer, (list, tuple)):
        return [str(a) for a in answer]
    return [str(answer)]


def load_locomo(folder):
    with open(os.path.join(folder, "locomo10.json"), encoding="utf-8") as f:
        data = json.load(f)
    for sample in data:
        conv = sample["conversation"]
        numbers = sorted(int(k[8:]) for k, v in conv.items()
                         if re.fullmatch(r"session_\d+", k) and isinstance(v, list))
        turns = [{"id": t["dia_id"], "speaker": t["speaker"], "text": t["text"],
                  "when": conv.get(f"session_{n}_date_time", "")}
                 for n in numbers for t in conv[f"session_{n}"]]
        questions = [{"id": f"{sample['sample_id']}#{i}", "q": q["question"],
                      "golds": _golds(q["answer"]) if "answer" in q else [],
                      "kind": f"cat{q['category']}", "evidence": q.get("evidence", [])}
                     for i, q in enumerate(sample["qa"])]
        yield {"bench": "locomo", "case": sample["sample_id"], "turns": turns, "questions": questions}


def load_longmemeval(folder):
    with open(os.path.join(folder, "longmemeval_oracle.json"), encoding="utf-8") as f:
        data = json.load(f)
    for item in data:
        turns, evidence = [], []
        for sid, when, session in zip(item["haystack_session_ids"], item["haystack_dates"],
                                      item["haystack_sessions"]):
            for i, t in enumerate(session):
                turn_id = f"{sid}:{i}"
                turns.append({"id": turn_id, "speaker": t["role"], "text": t["content"], "when": when})
                if t.get("has_answer"):
                    evidence.append(turn_id)
        qid = item["question_id"]
        kind = "abstention" if qid.endswith("_abs") else item["question_type"]
        golds = [] if kind == "abstention" or kind in UNSCORED_TYPES else _golds(item["answer"])
        yield {"bench": "longmemeval_oracle", "case": qid, "turns": turns,
               "questions": [{"id": qid, "q": item["question"], "golds": golds, "kind": kind,
                              "evidence": evidence, "asked_at": item["question_date"]}]}


def load_mab(folder, filename):
    import pyarrow.parquet as pq
    for row in pq.read_table(os.path.join(folder, filename)).to_pylist():
        source = row["metadata"]["source"]
        questions = [{"id": f"{source}#{i}", "q": q, "golds": _golds(a), "kind": source, "evidence": []}
                     for i, (q, a) in enumerate(zip(row["questions"], row["answers"]))]
        # The context is kept whole; chunking is the ingestion step's choice.
        yield {"bench": "mab", "case": source, "context": row["context"], "questions": questions}


def sample(folder, n_locomo=200, n_lme=100):
    """Seeded first-pass sample: LoCoMo and LongMemEval spread over their question kinds."""
    rng = random.Random(SEED)

    def spread(items, n):
        by_kind = collections.defaultdict(list)
        for kind, qid in items:
            by_kind[kind].append(qid)
        for ids in by_kind.values():
            rng.shuffle(ids)
        picked = []
        while len(picked) < n and any(by_kind.values()):
            for kind in sorted(by_kind):
                if by_kind[kind] and len(picked) < n:
                    picked.append(by_kind[kind].pop())
        return sorted(picked)

    def scored(cases):
        return [(q["kind"], q["id"]) for c in cases for q in c["questions"] if q["golds"]]

    mab = list(load_mab(folder, "Conflict_Resolution.parquet"))
    small = [c for c in mab if c["case"].endswith(("_6k", "_32k"))]
    return {"seed": SEED,
            "locomo": spread(scored(load_locomo(folder)), n_locomo),
            "longmemeval_oracle": spread(scored(load_longmemeval(folder)), n_lme),
            "mab_conflict_resolution": [c["case"] for c in small],
            "note": "Conflict_Resolution 6k and 32k rows first; larger rows and Test_Time_Learning later."}


def selftest():
    assert score("It was in Belgium.", ["Belgium"]) == {"hit": 1, "exact": 0, "f1": 0.4}
    assert score("The Belgium", ["belgium"])["exact"] == 1
    assert score("It costs 143 dollars", ["43"])["hit"] == 0
    assert score("nothing", ["Belgium", ""]) == {"hit": 0, "exact": 0, "f1": 0.0}
    print("selftest ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("selftest", "sample"))
    ap.add_argument("--data")
    ap.add_argument("--out")
    args = ap.parse_args()
    if args.cmd == "selftest":
        selftest()
        return
    if not args.data or not args.out:
        sys.exit("sample needs --data and --out")
    manifest = sample(args.data)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)
    print({k: len(v) for k, v in manifest.items() if isinstance(v, list)})


if __name__ == "__main__":
    main()
