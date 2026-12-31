"""K3 hand-read pack: 60 proposed evidence links and 60 starting levels, sampled across rules, as a workbook to mark.

    python -m scripts.knowledge_lab.k3_pack --data C:/Nascence/data --out <file.xlsx>

The workbook holds his text (claims and memories), so it is for the founder to read and is not a report. Sheet "links"
and sheet "levels" have the marking columns first and no rule names; sheet "key" maps each sample id to its rule, ids and
the readings, and is what k3_score reads. Sampling is seeded and deterministic for a given set of claims.
"""
import argparse
import os
import random
import sys

from . import k2_run, k2_words, rules
from .stores import Stores

SEED = 5956
N = 60
LINK_CHOICES = ["Accept: the memory bears on the claim", "Reject: it does not", "Cannot tell"]
LEVEL_CHOICES = ["Right", "Too high", "Too low", "Not a claim, no level", "Cannot tell"]
MY_LEVEL = list(k2_words.CONFIDENCE) + [k2_words.UNWEIGHED]


def spread(groups, n, seed=SEED):
    """Take n items round-robin across groups (dict name -> list), each group shuffled with the seed."""
    rnd = random.Random(seed)
    names = sorted(groups)
    pools = {g: list(groups[g]) for g in names}
    for g in names:
        rnd.shuffle(pools[g])
    order = list(names)
    rnd.shuffle(order)
    out = []
    while len(out) < n and any(pools.values()):
        for g in order:
            if pools[g] and len(out) < n:
                out.append((g, pools[g].pop()))
    return out


def sample_links(props, n=N, seed=SEED):
    groups = {}
    for key, ps in sorted(props.items()):
        if key[0] == rules.EVIDENCE and key[2] == "memfrag":
            groups.setdefault(sorted(r["name"] for r, _ in ps)[0], []).append(key)
    return spread(groups, n, seed)


def sample_levels(res, n=N, seed=SEED):
    groups = {}
    for cid, r in sorted(res["claims"].items()):
        groups.setdefault(r["start"]["rater"].split(":", 1)[1], []).append(cid)
    return spread(groups, n, seed + 1)


def memory_text(st, fid):
    row = st.db().execute("select content, origin, timestamp from memory_fragments where fragment_id=?", (fid,)).fetchone()
    return row or ("", "", None)


def _words(r):
    return k2_words.conf_words(r["rung"] or 0, r["state"])


def build_rows(st, res, props, n=N, seed=SEED):
    by_id = res["by_id"]
    links, levels = [], []
    for i, (rule, key) in enumerate(sample_links(props, n, seed), 1):
        c = by_id[key[1]]
        text, origin, ts = memory_text(st, key[3])
        ps = props[key]
        links.append({"sample": "L%02d" % i, "claim_kind": c["kind"], "claim_text": c["text"], "memory_origin": origin or "",
                      "memory_text": text or "", "rule": rule, "all_rules": ",".join(sorted(r["name"] for r, _ in ps)),
                      "class": min((r["cls"] for r, _ in ps), key="ABC".index), "claim": key[1], "memory": key[3]})
    for i, (rule, cid) in enumerate(sample_levels(res, n, seed), 1):
        c, r = by_id[cid], res["claims"][cid]
        src = ", ".join("%s=%s" % (k, v) for k, v in sorted(c["source"].items()) if not isinstance(v, (dict, list)))
        levels.append({"sample": "V%02d" % i, "claim_kind": c["kind"], "claim_text": c["text"] or str(c["extra"].get("question") or ""),
                       "source": src, "start_words": _words(r["start"]), "now_v1": _words(r["v1"]), "now_v2": _words(r["v2"]),
                       "rule": rule, "claim": cid, "start_rung": r["start"]["rung"], "v1_rung": r["v1"]["rung"], "v2_rung": r["v2"]["rung"],
                       "class": r["start"].get("class"), "form": r["start"].get("form")})
    return links, levels


def population(props):
    pop = {}
    for key, ps in props.items():
        if key[0] == rules.EVIDENCE and key[2] == "memfrag":
            n = sorted(r["name"] for r, _ in ps)[0]
            pop[n] = pop.get(n, 0) + 1
    return pop


def write_xlsx(path, links, levels, pop=None):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = Workbook()
    ws = wb.active
    ws.title = "read me"
    for line in ("Knowledge K3 hand read (job J-5956, plan knowledge). 60 links, then 60 starting levels.",
                 "Sheet 'links': does the memory bear on the claim, as evidence for or against it? Mark column B.",
                 "Sheet 'levels': is the starting level shown a fair first reading of how sure he should be of the claim, given where it came from?",
                 "Mark column B, and if you like give the level you would have set in column C. 'Now' columns show what two rules read today.",
                 "Rule names and ids are on sheet 'key'; they are hidden here so the read is blind. Save the file and tell Claude the path.",
                 "The kill line (plan knowledge section 3): fewer than two in three links accepted, or more than 80 percent of claims on one starting rung."):
        ws.append([line])
    ws.column_dimensions["A"].width = 140

    def sheet(title, header, rows, cols, choice_cols):
        s = wb.create_sheet(title)
        s.append(header)
        for c in s[1]:
            c.font = Font(bold=True)
        for r in rows:
            s.append([r.get(k, "") for k in cols])
        for j, w in enumerate([10, 38, 38] + [60] * (len(header) - 3), 1):
            s.column_dimensions[chr(64 + j)].width = w
        for row in s.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        for col, choices in choice_cols:
            dv = DataValidation(type="list", formula1='"%s"' % ",".join(x.replace(",", ";") for x in choices), allow_blank=True)
            s.add_data_validation(dv)
            dv.add("%s2:%s%d" % (col, col, len(rows) + 1))
        s.freeze_panes = "B2"
        return s

    sheet("links", ["sample", "Mark: does it bear on the claim?", "Note", "Claim", "Memory", "claim kind", "memory kind"], links,
          ["sample", None, None, "claim_text", "memory_text", "claim_kind", "memory_origin"], [("B", LINK_CHOICES)])
    sheet("levels", ["sample", "Mark: is the start level fair?", "My level (optional)", "Claim", "Source", "Start level", "Now (count rule)", "Now (independence rule)", "claim kind"], levels,
          ["sample", None, None, "claim_text", "source", "start_words", "now_v1", "now_v2", "claim_kind"], [("B", LEVEL_CHOICES), ("C", MY_LEVEL)])
    k = wb.create_sheet("key")
    k.append(["sample", "sheet", "rule", "all rules", "class", "claim id", "memory id", "start rung", "v1 rung", "v2 rung", "source class", "form"])
    for r in links:
        k.append([r["sample"], "links", r["rule"], r["all_rules"], r["class"], r["claim"], r["memory"], None, None, None, None, None])
    for r in levels:
        k.append([r["sample"], "levels", r["rule"], "", "", r["claim"], "", r["start_rung"], r["v1_rung"], r["v2_rung"], r["class"], r["form"]])
    k.sheet_state = "hidden"
    p = wb.create_sheet("population")
    p.append(["rule", "links proposed (first rule)"])
    for name, n in sorted((pop or {}).items()):
        p.append([name, n])
    p.sheet_state = "hidden"
    wb.save(path)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=SEED)
    a = ap.parse_args(argv)
    data, out = os.path.abspath(a.data), os.path.abspath(a.out)
    if os.path.commonpath([data, out]) == data:
        sys.exit("refused: %s is under the data folder" % out)
    claims, props, frags, _ = k2_run.collect(data)
    res = k2_run.compute(claims, props, frags)
    st = Stores(data)
    try:
        links, levels = build_rows(st, res, props, seed=a.seed)
    finally:
        st.close()
    write_xlsx(out, links, levels, population(props))
    print("wrote", out, len(links), "links", len(levels), "levels")


if __name__ == "__main__":
    main()
