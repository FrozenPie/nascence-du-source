"""K3 scoring of the marked hand-read workbook: the kill line and which confidence rule the hand read agrees with.

    python -m scripts.knowledge_lab.k3_score <marked.xlsx> [--json out.json]

Reads sheet 'links' / 'levels' column B (and 'levels' column C) joined on sample id with the hidden 'key' sheet. Prints
counts only. Kill line (plan knowledge section 3): accepted share of decided links under two in three, or any one starting
rung over 80 percent of weighed claims (the latter is in k2 stats and repeated here from the sampled key).
"""
import argparse
import collections
import json

from . import k2_words

ACCEPT, REJECT = "Accept", "Reject"


def _sheet_rows(wb, name):
    ws = wb[name]
    return {str(r[0]).strip(): r for r in ws.iter_rows(min_row=2, values_only=True) if r[0]}


def score(path):
    from openpyxl import load_workbook
    wb = load_workbook(path, data_only=True)
    key = {str(r[0]): r for r in wb["key"].iter_rows(min_row=2, values_only=True) if r[0]}
    out = {"links": {}, "levels": {}}
    per = collections.defaultdict(collections.Counter)
    tot = collections.Counter()
    for sid, r in _sheet_rows(wb, "links").items():
        m = str(r[1] or "")
        v = "accept" if m.startswith(ACCEPT) else "reject" if m.startswith(REJECT) else "cannot_tell" if m else "unmarked"
        per[key[sid][2]][v] += 1
        tot[v] += 1
    dec = tot["accept"] + tot["reject"]
    out["links"] = {"marked": sum(tot.values()) - tot["unmarked"], "accept": tot["accept"], "reject": tot["reject"],
                    "cannot_tell": tot["cannot_tell"], "unmarked": tot["unmarked"],
                    "accepted_share_of_decided": round(tot["accept"] / dec, 4) if dec else None,
                    "kill_tripped": (tot["accept"] / dec < 2.0 / 3.0) if dec else None,
                    "by_rule": {k: dict(v) for k, v in sorted(per.items())}}
    pop = {r[0]: r[1] for r in wb["population"].iter_rows(min_row=2, values_only=True) if r[0]} if "population" in wb.sheetnames else {}
    if pop:
        num = den = 0.0
        for rule, c in per.items():
            d = c["accept"] + c["reject"]
            if d and rule in pop:
                num += pop[rule] * c["accept"] / d
                den += pop[rule]
        out["links"]["accepted_share_population_weighted"] = round(num / den, 4) if den else None
        out["links"]["kill_tripped_population_weighted"] = (num / den < 2.0 / 3.0) if den else None
    lv = collections.Counter()
    err = {"start": [], "v1": [], "v2": []}
    given = 0
    levper = collections.defaultdict(collections.Counter)
    for sid, r in _sheet_rows(wb, "levels").items():
        m = str(r[1] or "")
        k = key[sid]
        tag = "right" if m.startswith("Right") else "too_high" if m.startswith("Too high") else "too_low" if m.startswith("Too low") \
            else "not_a_claim" if m.startswith("Not a claim") else "cannot_tell" if m else "unmarked"
        lv[tag] += 1
        levper[k[2]][tag] += 1
        mine = str(r[2] or "")
        if mine in k2_words.CONFIDENCE:
            given += 1
            j = k2_words.CONFIDENCE.index(mine)
            for name, col in (("start", 7), ("v1", 8), ("v2", 9)):
                if k[col] is not None:
                    err[name].append(abs(j - int(k[col])))
    out["levels"] = {"counts": dict(lv), "by_rule": {k: dict(v) for k, v in sorted(levper.items())},
                     "own_level_given": given,
                     "mean_abs_gap_to_own_level": {n: (round(sum(e) / len(e), 3) if e else None) for n, e in err.items()},
                     "exact_match_share": {n: (round(sum(1 for x in e if x == 0) / len(e), 3) if e else None) for n, e in err.items()}}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("workbook")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    s = score(a.workbook)
    print(json.dumps(s, indent=1, sort_keys=True))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(s, f, indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
