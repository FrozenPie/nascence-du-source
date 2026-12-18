"""deed_reading T0: agreement between Travis's labels and the Claude second reading (J-5434).

Reads T0_candidate_sheet.xlsx READ-ONLY (column G travis_label) and
T0_claude_second_reading.jsonl. Writes nothing into either. Prints agreement per label and
writes the disagreeing rows to T0_agreement_disagreements.tsv. Disagreements are listed,
not resolved. No model is called.

    python docs/lab/deed_reading/t0_agreement.py
"""
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.join(HERE, "T0_candidate_sheet.xlsx")
CLAUDE = os.path.join(HERE, "T0_claude_second_reading.jsonl")
OUT = os.path.join(HERE, "T0_agreement_disagreements.tsv")


def load_claude():
    rows = {}
    with open(CLAUDE, encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            if "_header" in d:
                continue
            rows[d["row_id"]] = d
    return rows


def load_travis():
    import openpyxl
    wb = openpyxl.load_workbook(SHEET, read_only=True, data_only=True)
    ws = wb["label"]
    it = ws.iter_rows(values_only=True)
    head = [str(c).strip() if c is not None else "" for c in next(it)]
    i_id = head.index("row_id")
    i_lab = head.index("travis_label")
    out = {}
    for row in it:
        if row[i_id] and row[i_lab]:
            out[str(row[i_id]).strip()] = str(row[i_lab]).strip().upper()
    wb.close()
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    claude = load_claude()
    travis = load_travis()
    both = [r for r in travis if r in claude]
    if not both:
        print("Travis has labelled 0 rows; nothing to compare yet.")
        return 0
    agree = sum(1 for r in both if travis[r] == claude[r]["label"])
    print("rows labelled by both: %d   same label: %d (%.1f%%)" % (len(both), agree, 100.0 * agree / len(both)))
    # chance-corrected agreement (Cohen's kappa)
    ct = collections.Counter(travis[r] for r in both)
    cc = collections.Counter(claude[r]["label"] for r in both)
    n = float(len(both))
    pe = sum(ct[k] * cc[k] for k in ct) / (n * n)
    po = agree / n
    print("Cohen's kappa: %.3f" % ((po - pe) / (1 - pe) if pe < 1 else 1.0))
    print()
    print("per Travis label: rows | Claude gave the same | what Claude gave instead")
    for lab, cnt in ct.most_common():
        same = sum(1 for r in both if travis[r] == lab and claude[r]["label"] == lab)
        other = collections.Counter(claude[r]["label"] for r in both if travis[r] == lab and claude[r]["label"] != lab)
        print("  %-13s %4d | %4d (%.0f%%) | %s" % (lab, cnt, same, 100.0 * same / cnt, dict(other.most_common())))
    tw = sum(1 for r in both if travis[r] == "WILL")
    cw = sum(1 for r in both if claude[r]["label"] == "WILL")
    bw = sum(1 for r in both if travis[r] == "WILL" and claude[r]["label"] == "WILL")
    print()
    print("WILL vs the rest: Travis %d, Claude %d, both %d" % (tw, cw, bw))
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("row_id\ttravis_label\tclaude_label\tclaude_deed\tclaude_note\n")
        for r in sorted(both):
            if travis[r] != claude[r]["label"]:
                c = claude[r]
                f.write("\t".join([r, travis[r], c["label"], c["deed"], c["note"]]) + "\n")
    print("disagreements listed (not resolved): %s" % OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
