"""Score a blind reviewer's reply against a pack key (J-4875 curiosity labels, J-4584 wisdom support).

    python docs/lab/J-4875_J-4584_score_blind.py J-4875 reply.txt
    python docs/lab/J-4875_J-4584_score_blind.py J-4584 reply.txt

Reply lines look like "Q03: good" or "W04: supported | because ...". Reads only the key next to the pack; never touches data/.
Results are MODEL- or HUMAN-labelled depending on who replied: record provenance when you file the finding.
"""
import json, re, sys
from pathlib import Path
from collections import Counter

LAB = Path(__file__).resolve().parent
CFG = {"J-4875": ("J-4875_blind_pack", "first_label"), "J-4584": ("J-4584_blind_pack", None)}


def parse(path):
    got = {}
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^[\s>*_`\-]*#?([QqWw]\d+)\**\s*[:=\-]\s*\**\s*([A-Za-z]+)", line)
        if m:
            got[m.group(1).upper()] = m.group(2).lower()
    return got


def kappa(a, b):
    n = len(a)
    cats = sorted(set(a) | set(b))
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def main():
    job, reply = sys.argv[1], sys.argv[2]
    folder, field = CFG[job]
    key = json.load(open(LAB / folder / "_KEY_do_not_open_before_labelling.json"))
    got = parse(reply)
    missing = [k["id"] for k in key if k["id"] not in got]
    print(f"{job}: parsed {len(got)} of {len(key)} items; missing {missing}")
    if job == "J-4875":
        a = [k[field] for k in key if k["id"] in got]
        b = [got[k["id"]] for k in key if k["id"] in got]
        print(f"agreement with first labeller {sum(x == y for x, y in zip(a, b))}/{len(a)}  kappa {kappa(a, b):.2f}")
        print("confusion (first -> second):", dict(Counter(zip(a, b))))
        order = {"good": 2, "borderline": 1, "bad": 0}
        off = sum(abs(order[x] - order.get(y, 1)) == 2 for x, y in zip(a, b))
        print(f"two-step disagreements (good<->bad): {off}")
    else:
        for grp in ("tiebreak-overruled", "agreed-true", "agreed-false"):
            ids = [k for k in key if k["group"] == grp and k["id"] in got]
            print(f"{grp}: " + ", ".join(f"{k['id']}={got[k['id']]}" for k in ids))
        tb = [got[k["id"]] for k in key if k["group"] == "tiebreak-overruled" and k["id"] in got]
        print(f"tiebreak-overruled rated supported: {sum(x == 'supported' for x in tb)} of {len(tb)} (the tiebreak said true on all)")
        ctl = [(k["group"], got[k["id"]]) for k in key if k["group"] != "tiebreak-overruled" and k["id"] in got]
        ok = sum((g == "agreed-true") == (r == "supported") and r != "borderline" for g, r in ctl)
        print(f"control sanity (reviewer matches both-judges-agreed verdict): {ok} of {len(ctl)}")


main()
