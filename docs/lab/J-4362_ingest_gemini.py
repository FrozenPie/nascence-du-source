"""J-4362: ingest a Gemini reply for one of the five packs and read it against the first labeller.

    python docs/lab/J-4362_ingest_gemini.py <J-3400|J-3717|J-4111|J-4129|J-4149> <reply.txt>

Parses lines of the form "ID: LABEL" (tolerates markdown bullets/bold). Writes a *_gemini* label file under docs/lab/
with provenance "model-labelled (gemini)" and prints agreement/kappa vs the first labeller. Never touches data/.
These are model labels, NOT founder labels (D-0838); record any result via findings_log with that provenance.
"""
import csv, json, re, sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
PROV = "model-labelled (gemini); not founder labels; D-0838 extension (J-4362)"


def parse(path):
    got = {}
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^[\s>*_`\-]*#?([A-Za-z]*\d+)\**\s*[:=\-]\s*\**\s*([A-Za-z0-9?]+)", line)
        if m:
            got[m.group(1).upper()] = m.group(2).strip("*_`")
    return got


def kappa(a, b):
    n = len(a)
    if not n:
        return float("nan")
    cats = sorted(set(a) | set(b))
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def cmp(name, a, b):
    n = len(a)
    print(f"{name}: n={n} agreement={sum(x == y for x, y in zip(a, b))}/{n} kappa={kappa(a, b):.2f}")


def main():
    job, reply = sys.argv[1], sys.argv[2]
    got = parse(reply)
    print(f"parsed {len(got)} lines")
    if job == "J-3400":
        out = LAB / "J-3205_data" / "labels_gemini.csv"
        rows = [(k, v[0].upper()) for k, v in sorted(got.items()) if v[0].upper() in "FAL"]
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["id", "label"]); w.writerows(rows)
        print(f"wrote {out} ({len(rows)} rows). Score with:\n  python scripts/lab_metaphor_union.py score --labels {out} --out docs/lab/J-3205_data/score_gemini.json")
        ref = LAB / "J-3205_data" / "labels_claude_subagent_blind.csv"
        if ref.exists():
            c = {r["id"]: r["label"] for r in csv.DictReader(open(ref, encoding="utf-8"))}
            ids = [k for k, _ in rows if k in c]
            cmp("vs Claude blind subagent", [dict(rows)[i] for i in ids], [c[i] for i in ids])
    elif job == "J-3717":
        labs = {k: {"label": v[0].upper(), "unsure": v.endswith("?")} for k, v in got.items() if v[0].upper() in "ART"}
        out = LAB / "J-2996_data" / "gold_labels_3.json"
        json.dump({"labeller": PROV, "labels": labs}, open(out, "w", encoding="utf-8"), indent=1)
        print(f"wrote {out} ({len(labs)} labels). Re-run:\n  python scripts/j2996_pursuit_gold_report.py --labels gold_labels_3.json\n"
              "  python scripts/j2996_pursuit_gold_report.py --drop-contested gold_labels_3.json")
        for ref_name in ("gold_labels.json", "gold_labels_2.json"):
            ref = json.load(open(LAB / "J-2996_data" / ref_name, encoding="utf-8"))["labels"]
            ids = [i for i in labs if i in ref]
            cmp(f"3-class vs {ref_name}", [labs[i]["label"] for i in ids], [ref[i]["label"] for i in ids])
            cmp(f"A-vs-rest vs {ref_name}", ["A" if labs[i]["label"] == "A" else "x" for i in ids], ["A" if ref[i]["label"] == "A" else "x" for i in ids])
    elif job == "J-4111":
        mp = json.load(open(LAB / "J-4362_gemini_packs" / "_maps.json", encoding="utf-8"))["J-4111"]
        items = {str(i["n"]): i["label"] for i in json.load(open(LAB / "J-3465_control60.json", encoding="utf-8"))["items"]}
        lab = {str(mp[k]): v.lower() for k, v in got.items() if k in mp and v.lower() in ("good", "borderline", "bad")}
        out = LAB / "J-4111_gemini_labels.json"
        json.dump({"provenance": PROV, "labels": lab}, open(out, "w", encoding="utf-8"), indent=1)
        ids = sorted(lab, key=int)
        print(f"wrote {out} ({len(lab)} labels)")
        cmp("3-class vs J-3465 labels", [lab[i] for i in ids], [items[i] for i in ids])
        g = lambda x: "good" if x == "good" else "rest"
        cmp("good-vs-rest vs J-3465 labels", [g(lab[i]) for i in ids], [g(items[i]) for i in ids])
    elif job == "J-4129":
        mp = json.load(open(LAB / "J-4362_gemini_packs" / "_maps.json", encoding="utf-8"))["J-4129"]
        lab = {mp[k]: v.lower() for k, v in got.items() if k in mp and v.lower() in ("yes", "no", "calm")}
        out = LAB / "J-3024_labels_gemini.json"
        json.dump({"provenance": PROV, "labels": lab}, open(out, "w", encoding="utf-8"), indent=1)
        ref = json.load(open(LAB / "J-3024_labels.json", encoding="utf-8"))
        ids = [i for i in lab if i in ref]
        print(f"wrote {out} ({len(lab)} labels)")
        cmp("3-class vs J-3024 labels", [lab[i] for i in ids], [ref[i] for i in ids])
        y = lambda x: "yes" if x == "yes" else "not"
        cmp("yes-vs-not vs J-3024 labels", [y(lab[i]) for i in ids], [y(ref[i]) for i in ids])
        print("yes arcs (gemini):", sorted(i for i in lab if lab[i] == "yes"))
    elif job == "J-4149":
        key = {r["n"]: r for r in json.load(open(LAB / "J-4107_hand_labels.json", encoding="utf-8"))}
        sc = {int(k): int(v) for k, v in got.items() if k.isdigit() and v.isdigit() and 1 <= int(v) <= 5}
        out = LAB / "J-4107_hand_labels_gemini.json"
        json.dump({"provenance": PROV, "scores": sc}, open(out, "w", encoding="utf-8"), indent=1)
        print(f"wrote {out} ({len(sc)} scores)")
        for kind in ("real", "ctrl"):
            ns = [n for n in sc if n in key and key[n]["kind"] == kind]
            hi = sum(sc[n] >= 4 for n in ns)
            hi0 = sum(key[n]["score"] >= 4 for n in ns)
            print(f"{kind}: gemini score>=4 {hi}/{len(ns)}; first rater {hi0}/{len(ns)}")
        ns = [n for n in sc if n in key]
        print(f"exact agreement {sum(sc[n] == key[n]['score'] for n in ns)}/{len(ns)}; within 1: {sum(abs(sc[n] - key[n]['score']) <= 1 for n in ns)}/{len(ns)}")
    else:
        sys.exit("unknown job")


if __name__ == "__main__":
    main()
