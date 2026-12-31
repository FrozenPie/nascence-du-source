"""J-6318 test 2 grader (spec: docs/reviews/memory_recall_changes_behaviour_J-6292_2026-12-18.md). No model calls.

Two steps over an answers file, one row per item and arm: {"id": item id, "arm": A|S|R|P|O, "answer": text}.

  sheet  --key K --answers F --out DIR [--seed N]
         Code token match first. Writes DIR/reading_sheet.jsonl (every miss and a 10% sample of hits, shuffled,
         no arm and no item id) and DIR/blind_map.json (blind id -> item, arm, code result). The reader is not
         the answering seat, fills "verdict" with correct / wrong / abstain, and is labelled fallible.
  report --out DIR
         Applies the reader's verdicts and prints accuracy per arm and the pass marks fixed by D-1585.

A code hit is every gold detail present. Anything less is a miss, and the reader decides what it was.
The files hold Travis's words: DIR belongs under data/lab/ (ignored by git).
"""
import argparse
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from autobio_recall_probe import stem, stems, words  # noqa: E402

ARMS = ("A", "S", "R", "P", "O")
VERDICTS = ("correct", "wrong", "abstain")


def code_match(details: list[dict], answer: str) -> dict:
    pool = stems(answer or "")
    hit = []
    for d in details:
        parts = [stem(w) for w in words(d["value"])]
        if parts and all(p in pool for p in parts):
            hit.append(d["value"])
    return {"hit": bool(details) and len(hit) == len(details), "details_hit": len(hit), "details": len(details)}


def make_sheet(items: list[dict], answers: list[dict], seed: int) -> tuple[list[dict], dict]:
    by_id = {i["id"]: i for i in items}
    seen = {(a["id"], a["arm"]) for a in answers}
    want = {(i, arm) for i in by_id for arm in ARMS}
    if len(seen) != len(answers) or seen != want:
        raise ValueError(f"answers must hold one row per item and arm: {len(want - seen)} missing, "
                         f"{len(seen - want)} unknown, {len(answers) - len(seen)} repeated")
    rng = random.Random(seed)
    rows = [dict(a) for a in sorted(answers, key=lambda a: (a["id"], a["arm"]))]
    rng.shuffle(rows)
    blind, hits = {}, []
    for n, a in enumerate(rows):
        bid = f"b{n:04d}"
        m = code_match(by_id[a["id"]]["details"], a["answer"])
        blind[bid] = {"id": a["id"], "arm": a["arm"], **m}
        if m["hit"]:
            hits.append(bid)
    sampled = set(rng.sample(hits, math.ceil(len(hits) / 10)))
    sheet = []
    for n, a in enumerate(rows):
        bid = f"b{n:04d}"
        if blind[bid]["hit"] and bid not in sampled:
            continue
        it = by_id[a["id"]]
        sheet.append({"blind_id": bid, "question": it["question"], "date": it["date"],
                      "details": [d["value"] for d in it["details"]], "answer": a["answer"], "verdict": None})
    return sheet, blind


def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact McNemar on the discordant counts."""
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, k) for k in range(min(b, c) + 1)) / 2 ** n)


def _gap(v: dict, ids: list[str], x: str, y: str) -> dict:
    b = sum(v[i, x] == "correct" and v[i, y] != "correct" for i in ids)
    c = sum(v[i, y] == "correct" and v[i, x] != "correct" for i in ids)
    return {"points": 100 * (b - c) / len(ids) if ids else 0.0, "p": mcnemar_exact(b, c), "n": len(ids)}


def report(sheet: list[dict], blind: dict) -> dict:
    read = {r["blind_id"]: r["verdict"] for r in sheet}
    bad = [k for k, v in read.items() if v not in VERDICTS]
    if bad:
        raise ValueError(f"{len(bad)} sheet rows have no verdict in {VERDICTS}, first {bad[0]}")
    v = {(m["id"], m["arm"]): read.get(k, "correct") for k, m in blind.items()}
    ids = sorted({i for i, _ in v})
    arms = {a: {w: sum(v[i, a] == w for i in ids) for w in VERDICTS} for a in ARMS}
    share = {a: arms[a]["correct"] / len(ids) for a in ARMS}
    leaked = [i for i in ids if v[i, "R"] == "correct"]
    clean = [i for i in ids if i not in set(leaked)]
    a_s, a_p = _gap(v, ids, "A", "S"), _gap(v, ids, "A", "P")
    sampled_hits = [k for k in read if blind[k]["hit"]]
    return {
        "items": len(ids), "arms": arms,
        "void": share["O"] < 0.80,
        "pass": {"O_at_least_80": share["O"] >= 0.80, "R_at_most_10": share["R"] <= 0.10,
                 "A_minus_S": a_s["points"] >= 20 and a_s["p"] < 0.01,
                 "A_minus_P": a_p["points"] >= 10 and a_p["p"] < 0.05},
        "A_minus_S": a_s, "A_minus_P": a_p,
        "without_leaked": {"A_minus_S": _gap(v, clean, "A", "S"), "A_minus_P": _gap(v, clean, "A", "P")},
        "leaked_ids": leaked,
        # the other 90% of hits are taken on the code match, so overturns here say how far to trust them
        "sampled_hits": len(sampled_hits),
        "sampled_hits_overturned": sum(read[k] != "correct" for k in sampled_hits),
    }


def _load(p: Path) -> list[dict]:
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("step", choices=("sheet", "report"))
    ap.add_argument("--key")
    ap.add_argument("--answers")
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=6318)
    args = ap.parse_args()
    out = Path(args.out)
    if args.step == "report":
        blind = json.loads((out / "blind_map.json").read_text(encoding="utf-8"))
        print(json.dumps(report(_load(out / "reading_sheet.jsonl"), blind), indent=1))
        return
    if not args.key or not args.answers:
        ap.error("sheet needs --key and --answers")
    out.mkdir(parents=True, exist_ok=True)
    if (out / "reading_sheet.jsonl").exists():
        ap.error("reading_sheet.jsonl already there: it may hold verdicts, pick another --out")
    sheet, blind = make_sheet(_load(Path(args.key)), _load(Path(args.answers)), args.seed)
    (out / "reading_sheet.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in sheet), encoding="utf-8")
    (out / "blind_map.json").write_text(json.dumps(blind, indent=1), encoding="utf-8")
    print(f"{len(blind)} answers, {len(sheet)} to read -> {out / 'reading_sheet.jsonl'}")


if __name__ == "__main__":
    main()
