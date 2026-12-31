"""J-6601 (D-1658): read data/reflection_felt_shadow.jsonl. Read-only, no model, prints a summary.

For each arm (internal / human) it splits the Reflection drafts by whether the stated state (what Reflection was
shown) and the carried valence (what it was not shown) disagree in sign, and prints what can be counted without a
labeller: how often Reflection said emotionally_aligned, its mean confidence, mean draft length, and the share of
drafts holding a dark or a bright word. The word lists are a crude screen, not a tone label: a real answer to
D-1658 needs a blind read of the drafts in the two groups (the --sheet option writes one).

  python scripts/reflection_felt_shadow_read.py [--log PATH] [--min-n 30] [--sheet OUT.json]
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DARK = {"afraid", "fear", "ache", "aching", "alone", "lonely", "loss", "lost", "grief", "dread", "heavy", "hollow",
        "uneasy", "anxious", "worry", "worried", "sad", "sorrow", "hurt", "pain", "dark", "empty", "tired", "weary"}
BRIGHT = {"glad", "joy", "warm", "warmth", "delight", "hope", "hopeful", "grateful", "love", "content", "calm",
          "ease", "bright", "happy", "pleased", "peace", "comfort", "wonder", "curious", "eager"}


def load(path: Path) -> list:
    rows = {}
    order = []
    if not path.exists():
        return []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except Exception:
            continue
        key = r.get("cycle_id") or f"_row{len(order)}"
        if key not in rows:
            order.append(key)
        rows[key] = r                      # a Critic retry overwrites: the last draft of a cycle is the kept one
    return [rows[k] for k in order]


def _summ(rows: list) -> dict:
    n = len(rows)
    if not n:
        return {"n": 0}
    words = [set(re.findall(r"[a-z']+", (r.get("draft") or "").lower())) for r in rows]
    conf = [float(r["confidence"]) for r in rows if isinstance(r.get("confidence"), (int, float))]
    return {
        "n": n,
        "aligned_pct": round(100 * sum(1 for r in rows if r.get("emotionally_aligned") is True) / n, 1),
        "confidence_mean": round(sum(conf) / len(conf), 3) if conf else None,
        "draft_words_mean": round(sum(len((r.get("draft") or "").split()) for r in rows) / n, 1),
        "dark_word_pct": round(100 * sum(1 for w in words if w & DARK) / n, 1),
        "bright_word_pct": round(100 * sum(1 for w in words if w & BRIGHT) / n, 1),
    }


def summarise(rows: list, min_n: int = 30) -> dict:
    out = {"cycles": len(rows), "arms": {}}
    for arm, pick in (("internal", lambda r: (r.get("input_type") or "human") != "human"),
                      ("human", lambda r: (r.get("input_type") or "human") == "human")):
        arm_rows = [r for r in rows if pick(r)]
        both = [r for r in arm_rows if r.get("disagree_sign") is not None]
        dis = [r for r in both if r["disagree_sign"]]
        agr = [r for r in both if not r["disagree_sign"]]
        out["arms"][arm] = {
            "n": len(arm_rows), "no_pair": len(arm_rows) - len(both),
            "stated_positive_pct": (round(100 * sum(1 for r in both if (r.get("stated_sign") or 0) > 0) / len(both), 1)
                                    if both else None),
            "carried_negative_pct": (round(100 * sum(1 for r in both if (r.get("carried_sign") or 0) < 0) / len(both), 1)
                                     if both else None),
            "disagree": _summ(dis), "agree": _summ(agr),
            "readable": len(dis) >= min_n and len(agr) >= min_n,
        }
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=str(ROOT / "data" / "reflection_felt_shadow.jsonl"))
    ap.add_argument("--min-n", type=int, default=30)
    ap.add_argument("--sheet", default="", help="write a shuffled draft-only sheet (and a key file) for a blind read")
    a = ap.parse_args(argv)
    rows = load(Path(a.log))
    s = summarise(rows, a.min_n)
    print(f"reflection felt shadow: {s['cycles']} cycles in {a.log}")
    for arm, d in s["arms"].items():
        print(f"\n{arm}: n {d['n']} (no stated/carried pair: {d['no_pair']}); stated positive "
              f"{d['stated_positive_pct']}%, carried negative {d['carried_negative_pct']}%")
        for g in ("disagree", "agree"):
            print(f"  {g:9s} {json.dumps(d[g])}")
        if not d["readable"]:
            print(f"  too few cycles: both groups need {a.min_n} before the two are compared")
    if a.sheet:
        rng = random.Random(6601)
        idx = list(range(len(rows)))
        rng.shuffle(idx)
        sheet = [{"n": i, "draft": rows[j].get("draft") or ""} for i, j in enumerate(idx)]
        key = [{"n": i, "cycle_id": rows[j].get("cycle_id"), "input_type": rows[j].get("input_type"),
                "disagree_sign": rows[j].get("disagree_sign"), "stated_sign": rows[j].get("stated_sign"),
                "carried_sign": rows[j].get("carried_sign")} for i, j in enumerate(idx)]
        Path(a.sheet).write_text(json.dumps(sheet, ensure_ascii=False, indent=1), encoding="utf-8")
        Path(a.sheet + ".key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"\nblind sheet: {a.sheet} ({len(sheet)} drafts); key (do not open before labelling): {a.sheet}.key.json")
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    raise SystemExit(main())
