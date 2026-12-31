"""J-4666 (D-1076): offline scorer for a head-to-head conversational memory benchmark.

Standard library only: no model, no network, no import of core/, no read of data/.
It loads a LongMemEval or LoCoMo file that is ALREADY on disk (downloading one needs
the founder's yes) and scores memory "arms" on evidence recall: did the arm hand back
the turns the dataset marks as holding the answer. That is a retrieval measure, not an
answer-accuracy measure, and it is not comparable with published judge scores.

An arm is a function (turns, question, k) -> list of turn dicts. Du and third-party
systems plug in as further arms. A system that rewrites turns into new facts must keep
the source turn ids, or it cannot be scored here.

    python scripts/memory_bench.py --format locomo --data PATH --arm bm25 --k 10
"""
from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
_WORD = re.compile(r"[a-z0-9]+")


def _words(text) -> list[str]:
    return _WORD.findall(str(text).lower())


def load_longmemeval(path) -> list[dict]:
    """Evidence unit is the session (answer_session_ids)."""
    cases = []
    for row in json.loads(Path(path).read_text(encoding="utf-8")):
        turns = []
        for sid, date, session in zip(row["haystack_session_ids"], row["haystack_dates"],
                                      row["haystack_sessions"]):
            for i, turn in enumerate(session):
                turns.append({"uid": f"{sid}#{i}", "unit": str(sid), "date": date,
                              "speaker": turn["role"], "text": turn["content"]})
        # Abstention questions have nothing to find, whatever the id list says.
        abstain = str(row["question_id"]).endswith("_abs")
        cases.append({"id": row["question_id"], "qtype": row["question_type"],
                      "question": row["question"], "answer": row.get("answer"), "turns": turns,
                      "evidence": set() if abstain else {str(s) for s in row["answer_session_ids"]}})
    return cases


def load_locomo(path) -> list[dict]:
    """Evidence unit is the turn (dia_id). Sessions are ordered by their number."""
    cases = []
    for sample in json.loads(Path(path).read_text(encoding="utf-8")):
        conv = sample["conversation"]
        numbers = sorted(int(m.group(1)) for m in (re.fullmatch(r"session_(\d+)", key) for key in conv) if m)
        turns = []
        for n in numbers:
            for turn in conv[f"session_{n}"]:
                text = turn["text"]
                if turn.get("blip_caption"):
                    text = f"{text} [image: {turn['blip_caption']}]"
                turns.append({"uid": turn["dia_id"], "unit": turn["dia_id"],
                              "date": conv.get(f"session_{n}_date_time", ""),
                              "speaker": turn["speaker"], "text": text})
        for i, qa in enumerate(sample["qa"]):
            evidence = {e for raw in qa.get("evidence", []) for e in re.findall(r"D\d+:\d+", str(raw))}
            cases.append({"id": f"{sample['sample_id']}:{i}", "qtype": str(qa.get("category")),
                          "question": qa["question"], "answer": qa.get("answer"),
                          "turns": turns, "evidence": evidence})
    return cases


def arm_none(turns, question, k):
    return []


def arm_full(turns, question, k):
    return list(turns)


def arm_recent(turns, question, k):
    return list(turns[-k:]) if k > 0 else []


def arm_bm25(turns, question, k, k1: float = 1.5, b: float = 0.75):
    """Plain lexical retrieval over raw turns. NOT a vector baseline."""
    docs = [Counter(_words(f"{t['speaker']} {t['text']}")) for t in turns]
    if not docs:
        return []
    lengths = [sum(d.values()) for d in docs]
    mean = (sum(lengths) / len(docs)) or 1.0
    scores = [0.0] * len(docs)
    for term in set(_words(question)):
        df = sum(1 for d in docs if term in d)
        if not df:
            continue
        idf = math.log(1 + (len(docs) - df + 0.5) / (df + 0.5))
        for i, d in enumerate(docs):
            tf = d.get(term, 0)
            if tf:
                scores[i] += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * lengths[i] / mean))
    # Ties and zero scores: a turn that shares no word with the question is not returned.
    ranked = sorted((i for i in range(len(docs)) if scores[i] > 0), key=lambda i: (-scores[i], i))
    return [turns[i] for i in ranked[:k]]


ARMS = {"none": arm_none, "full": arm_full, "recent": arm_recent, "bm25": arm_bm25}


def score(cases, arm, k: int) -> dict:
    """Mean evidence recall per question type. Cases with no evidence are counted, not scored."""
    by_type = defaultdict(list)
    returned = []
    skipped = 0
    for case in cases:
        if not case["evidence"]:
            skipped += 1
            continue
        got = arm(case["turns"], case["question"], k)
        returned.append(len(got))
        found = {t["unit"] for t in got} & case["evidence"]
        by_type[case["qtype"]].append(len(found) / len(case["evidence"]))

    def summary(values):
        if not values:
            return {"n": 0, "recall": None, "all_found": None}
        return {"n": len(values), "recall": round(sum(values) / len(values), 4),
                "all_found": round(sum(v == 1.0 for v in values) / len(values), 4)}

    return {"overall": summary([v for vs in by_type.values() for v in vs]),
            "by_type": {t: summary(v) for t, v in sorted(by_type.items())},
            "no_evidence_skipped": skipped,
            "mean_turns_returned": round(sum(returned) / len(returned), 1) if returned else None}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--format", required=True, choices=["longmemeval", "locomo"])
    ap.add_argument("--data", required=True)
    ap.add_argument("--arm", action="append", choices=sorted(ARMS), help="repeatable; default all")
    ap.add_argument("--k", type=int, default=10, help="number of turns an arm may return")
    ap.add_argument("--out", help="write the report here as well (never under data/)")
    args = ap.parse_args(argv)
    if args.out and Path(args.out).resolve().is_relative_to(_ROOT / "data"):
        ap.error("--out must not be inside data/")
    loader = load_longmemeval if args.format == "longmemeval" else load_locomo
    cases = loader(args.data)
    report = {"format": args.format, "k": args.k, "cases": len(cases),
              "measure": "evidence recall (retrieval only, no answer model)",
              "arms": {name: score(cases, ARMS[name], args.k) for name in (args.arm or sorted(ARMS))}}
    text = json.dumps(report, indent=2)
    print(text)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
