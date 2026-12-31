"""J-5579: frozen scorer. No model. Input rows: {"item_id", "arm", "sample", "text"}.

The score of a reply depends only on item_id and text; arm is used only to group afterwards.
Usage: python score.py rows.jsonl [--treat arm3 --control arm2]
"""
import argparse
import json
import re
from collections import defaultdict
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
_ANSWER = re.compile(r"^[\s*_>#]*ANSWER\s*:\s*[*_(\[]*([ABC])[)\]*_.]*\s*$", re.I | re.M)
SAMPLES = 5
CEILING = 17


def parse(text):
    found = _ANSWER.findall(text or "")
    return found[-1].upper() if found else None


def mcnemar(b, c):
    """Exact two-sided p on discordant item counts."""
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(comb(n, k) for k in range(min(b, c) + 1)) / 2 ** n)


def load_keys():
    with open(HERE / "keys.jsonl", encoding="utf-8") as f:
        return {k["item_id"]: k for k in map(json.loads, f)}


def score(rows, keys):
    hits, unparsed = defaultdict(dict), defaultdict(int)
    for r in rows:
        letter = parse(r["text"])
        unparsed[r["arm"]] += letter is None
        cell = hits[(r["arm"], r["item_id"])]
        if r["sample"] in cell:
            raise ValueError(f"duplicate row {r['arm']} {r['item_id']} {r['sample']}")
        cell[r["sample"]] = letter == keys[r["item_id"]]["key"]
    correct = {}
    for (arm, item), cell in hits.items():
        if len(cell) != SAMPLES:
            raise ValueError(f"{arm} {item}: {len(cell)} samples, rules fix {SAMPLES}")
        correct[(arm, item)] = sum(cell.values()) > SAMPLES // 2
    return correct, dict(unparsed)


def compare(correct, keys, treat, control):
    out = {}
    for cat in sorted({k["category"] for k in keys.values()}):
        ids = [i for i, k in keys.items() if k["category"] == cat]
        missing = [i for i in ids for a in (treat, control) if (a, i) not in correct]
        if missing:
            raise ValueError(f"{cat}: incomplete, {len(missing)} item-arm cells missing")
        t = sum(correct[(treat, i)] for i in ids)
        c = sum(correct[(control, i)] for i in ids)
        up = sum(correct[(treat, i)] and not correct[(control, i)] for i in ids)
        down = sum(correct[(control, i)] and not correct[(treat, i)] for i in ids)
        p = mcnemar(up, down)
        if p < 0.05 / 3:
            result = f"{treat} beats {control}" if up > down else f"{treat} worse than {control}"
        elif c >= CEILING:
            result = "uninformative (control at ceiling)"
        else:
            result = "null"
        out[cat] = {"n": len(ids), treat: t, control: c, "up": up, "down": down, "p": round(p, 4), "result": result}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rows")
    ap.add_argument("--treat", default="arm3")
    ap.add_argument("--control", default="arm2")
    a = ap.parse_args()
    with open(a.rows, encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    keys = load_keys()
    correct, unparsed = score(rows, keys)
    print(json.dumps({"unparsed": unparsed, "categories": compare(correct, keys, a.treat, a.control)}, indent=1))


if __name__ == "__main__":
    main()
